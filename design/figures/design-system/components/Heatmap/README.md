# Heatmap
Matrices for ML: attention, confusion, similarity, embedding distance.

**Provide:** row and column labels (`mono-label` for tokens), values mapped to the 5-step ramp, and a legend.

- Cells `ramp-1`…`ramp-5` at `radius-sm` with 4px gaps. The ramp gets lighter-to-darker in light mode and darker-to-lighter in dark, so "more" always means more contrast with the canvas.
- Point at the interesting block with a `signal` outline (2.5px) and a two-line `signal-ink` label beside it, never on it.
- Don't print numbers in cells unless the reader needs them; if you do, keep them out of `ramp-4`/`ramp-5` cells or use `surface-canvas` text in light mode.
