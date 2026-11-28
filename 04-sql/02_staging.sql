-- Stage 3: staging layer. Every rule flags, nothing is silently dropped.
-- Row count is preserved from raw to staging; exclusions happen at mart level
-- via the flags defined here.

CREATE OR REPLACE TABLE stg_stores AS
WITH deduped AS (
    SELECT
        STORE_ID                                   AS store_id,
        ANY_VALUE(STORE_NAME)                      AS store_name,
        ANY_VALUE(ADDRESS_CITY_NAME)               AS city,
        ANY_VALUE(ADDRESS_STATE_PROV_CODE)         AS state,
        ANY_VALUE(MSA_CODE)                        AS msa_code,
        ANY_VALUE(PARKING_SPACE_QTY)               AS parking_spaces,
        ANY_VALUE(SALES_AREA_SIZE_NUM)             AS sales_area_sqft,
        ANY_VALUE(AVG_WEEKLY_BASKETS)              AS avg_weekly_baskets,
        COUNT(DISTINCT SEG_VALUE_NAME)             AS n_tier_labels,
        ANY_VALUE(SEG_VALUE_NAME)                  AS a_tier_label
    FROM raw_stores
    GROUP BY STORE_ID
)
SELECT
    * EXCLUDE (n_tier_labels, a_tier_label),
    -- R2: a store carrying more than one tier label has no determinate tier.
    -- We do not pick one. Tier-level analysis excludes these stores.
    CASE WHEN n_tier_labels = 1 THEN a_tier_label END AS tier,
    (n_tier_labels > 1)                               AS tier_undetermined
FROM deduped;

CREATE OR REPLACE TABLE stg_products AS
SELECT
    UPC           AS upc,
    DESCRIPTION   AS description,
    MANUFACTURER  AS manufacturer,
    CATEGORY      AS category,
    SUB_CATEGORY  AS sub_category,
    PRODUCT_SIZE  AS product_size,
    -- R3: products never observed in transactions are retained but marked
    (UPC NOT IN (SELECT DISTINCT UPC FROM raw_tx)) AS never_transacted
FROM raw_products;

CREATE OR REPLACE TABLE stg_tx AS
WITH base AS (
    SELECT
        CAST(WEEK_END_DATE AS DATE) AS week_end_date,
        STORE_NUM                   AS store_id,
        UPC                         AS upc,
        UNITS                       AS units,
        VISITS                      AS visits,
        HHS                         AS households,
        SPEND                       AS spend,
        PRICE                       AS price,
        BASE_PRICE                  AS base_price,
        FEATURE                     AS feature,
        DISPLAY                     AS display,
        TPR_ONLY                    AS tpr_only
    FROM raw_tx
),
filled AS (
    SELECT
        *,
        -- R6: base price filled from the nearest non-null value in the same
        -- store-product series, backwards then forwards. Rows in a series with
        -- no base price at all stay null.
        COALESCE(
            base_price,
            LAST_VALUE(base_price IGNORE NULLS) OVER (
                PARTITION BY store_id, upc ORDER BY week_end_date
                ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW),
            FIRST_VALUE(base_price IGNORE NULLS) OVER (
                PARTITION BY store_id, upc ORDER BY week_end_date
                ROWS BETWEEN CURRENT ROW AND UNBOUNDED FOLLOWING)
        ) AS base_price_filled
    FROM base
),
flagged AS (
    SELECT
        *,
        -- R11: the three flags are mutually exclusive in this data; five states
        CASE
            WHEN feature = 1 AND display = 1 THEN 'feature+display'
            WHEN feature = 1                 THEN 'feature only'
            WHEN display = 1                 THEN 'display only'
            WHEN tpr_only = 1                THEN 'TPR only'
            ELSE 'none'
        END                                           AS promo_state,
        (feature = 1 OR display = 1 OR tpr_only = 1)  AS promoted,
        -- R5: spend of zero coincides exactly with a missing or zero price.
        -- Units remain usable; price, discount and revenue do not.
        (spend = 0 OR price IS NULL OR price = 0)     AS price_invalid,
        -- R7: shelf price above the reference price. Not corrupt: the base
        -- price is sticky and drifts. Discount is floored at zero.
        (price > base_price_filled)                   AS price_above_base,
        (price > base_price_filled * 1.10)            AS price_above_base_10pc,
        -- R9: more baskets than units is impossible. Flagged, retained,
        -- excluded from units-per-visit work only.
        (visits > units)                              AS visits_exceed_units,
        -- R10
        (units = 0)                                   AS zero_units,
        (base_price_filled IS NULL)                   AS base_price_unrecoverable
    FROM filled
)
SELECT
    *,
    -- R7 continued
    CASE WHEN price_invalid OR base_price_filled IS NULL THEN NULL
         ELSE GREATEST(0, 1 - price / base_price_filled) END AS discount_depth,
    -- R8: an independent reference price, the median shelf price across the
    -- series' own un-promoted weeks. Used to test whether conclusions survive
    -- when BASE_PRICE is not trusted.
    MEDIAN(CASE WHEN NOT promoted AND NOT price_invalid THEN price END)
        OVER (PARTITION BY store_id, upc)                    AS ref_price_derived
FROM flagged;

CREATE OR REPLACE TABLE stg_tx_final AS
SELECT
    *,
    CASE WHEN ref_price_derived IS NULL OR price_invalid THEN NULL
         ELSE GREATEST(0, 1 - price / ref_price_derived) END AS discount_depth_derived,
    -- R12: rows usable for modelling
    (NOT price_invalid AND NOT zero_units AND base_price_filled IS NOT NULL) AS model_eligible
FROM stg_tx;
