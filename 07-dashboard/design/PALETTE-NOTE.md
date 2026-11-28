# Palette decision

The portfolio palette carries over from Case 2 so the three cases read as
one body of work: ink `#15242E`, rust `#C0442B`, teal `#1E6F68`, gold
`#B8860B`, paper `#F6F7F4`.

Running it through the colourblind validator as a **chart series** palette
turned up one problem: teal `#1E6F68` has a chroma of 0.076, below the
floor, so as a bar or line colour it reads grey rather than teal. Colour
separation itself was fine, so this is a saturation problem, not a
confusion problem.

Two changes, neither of which abandons the palette:

1. **Chart series use a brightened teal, `#00897B`.** With rust and gold
   that set passes every check: lightness band, chroma floor, colourblind
   separation (worst adjacent pair 11.3 ΔE under deuteranopia, against a
   floor of 8), normal-vision separation (20.1 ΔE) and contrast against
   the surface. The original `#1E6F68` is kept for text, eyebrows and the
   positive semantic, where chroma does not matter.

2. **The four mechanics are not given four categorical hues.** They are
   ordered by effectiveness, so they take a sequential rust ramp with a
   direct value label on every bar. An ordered quantity encoded as
   competing hues is harder to read and implies a distinction that is not
   there. Categorical hues are reserved for the four product categories,
   which genuinely have no order.

Any slot past the third is an ink tint, used with direct labels, never a
fourth competing hue.
