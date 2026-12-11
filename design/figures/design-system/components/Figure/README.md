# Figure
The shell every diagram ships in: a `surface-frame` band, a `surface-canvas` panel, an optional `figure-title`, and a `caption` below the band.

**Provide:** the diagram (SVG) inside `.dg-panel`, a title only when the figure stands alone, and a caption that says what to notice.

- Wrap in `.dg-figure`; put the SVG in `.dg-panel`; caption in `p.caption.dg-caption` outside the panel.
- Title in `ink-strong`; caption in `ink-muted`, max 68ch, one or two sentences.
- Inside a Papyrus article the article supplies the caption: drop the title, keep the frame.
- Do: export at 2× PNG plus SVG. Don't: put the caption inside the panel, or add a border to the frame.
