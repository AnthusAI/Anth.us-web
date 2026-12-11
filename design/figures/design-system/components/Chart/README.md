# Chart
Line and scatter charts in the figure style: one coloured series, everything else neutral.

**Provide:** the series, the one to highlight, axis ranges.

- Gridlines `stroke-subtle` horizontal only; baseline axis `stroke`; ticks in `label-small`.
- The featured series in a category hue (or `signal` when it is the finding) with 4px dots; comparisons in `stroke`.
- Label series directly at their ends. Hypothetical or internal points: ghost ring.
- For anything beyond simple line/bar/scatter, follow the charting skill and bind its palette to these tokens.
