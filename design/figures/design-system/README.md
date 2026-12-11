Anthus Figures is the diagram system for anth.us. It covers software, AI/ML, information theory, and privacy & security in the site's own faces (Jersey 25, Geist) and palette (cool near-white and plum ink with the Anthus pink and blue). It is calm by default and uses colour and contrast only to point at the idea that matters. It is a fork of Machines on Machines Figures: the token names, components and rules are the same, only the fonts and colours differ.

## Principles

- **Contrast is a budget.** Most of a figure sits at medium contrast: `ink` text, `stroke` lines, `surface-region` fills. Only the one thing the reader must take away gets `ink-strong`, `signal`, or `stroke-em`.
- **No stark extremes.** No pure white or pure black anywhere. The strongest ink is `ink-strong` (#1b1426 by day, #f3eef8 by night).
- **Stand off the page.** Every figure sits in a `surface-frame` band that differs from the site page (`page`); the inner `surface-canvas` matches the page. Never draw a figure straight on the page.
- **Group with fills, not rules.** Containers, lanes and trust zones are flat `surface-region` fills nested one step at a time. Thin rules appear only as chart gridlines and sequence lifelines.
- **Colour means something.** Neutral is the default; a hue appears only when its category matters, and means the same thing in every figure.
- **Label directly**, and **one idea per figure**.

## Colour roles

Each category comes as a trio: the base (strokes, dots, small marks), `-tint` (fills) and `-ink` (text in that colour on canvas or region). Text on any `-tint` is `ink` or `ink-strong`.

| Role | Tokens | Means |
| --- | --- | --- |
| Signal | `signal`, `signal-tint`, `signal-ink` | The point of the figure: pink marks on the logo-tile pink highlight. |
| Machine | `machine`, `machine-tint`, `machine-ink` | Machine-made: data, systems, automated steps, messages in flight, the input X. |
| Human | `human`, `human-tint`, `human-ink` | People: editors, approvals, choices, controls a person enforces. |
| Model | `model`, `model-tint`, `model-ink` | Learned components: models, embeddings, agents, scorers, the prediction Y. |
| Alert | `alert`, `alert-tint`, `alert-ink` | Sensitive or adversarial: PII, secrets, attacks, failures. A security finding is a heavy alert edge. |
| Ramp | `ramp-1` … `ramp-5` | Sequential magnitude in the machine hue. |

Surfaces: `page` (reference only) → `surface-frame` → `surface-canvas` (= page) → `surface-region` → `surface-region-strong`. Text: `ink-strong`, `ink`, `ink-muted`; `ink-faint` is decorative only. Every text token holds at least 4.5:1 on the grounds its note names, in both themes; `stroke` and every category base hold at least 3:1 on `surface-canvas`.

## Light and dark

- Build every figure from tokens so both themes come free: `data-theme="light"` or `"dark"` on the figure root.
- **Make both** for anything on the web; **light only** for print, PDFs and fixed-background slides.
- Light mode is dark text on light grounds, dark mode light text on dark grounds. Never invert a region: the focal mark is a tinted highlight, never a dark tile with light text.

## Typography

- `figure-title` and `panel-title` in Jersey 25, `ink-strong`. Jersey 25 is a pixel face: keep it to titles at 20px and up; never for labels.
- `label` (Geist 14px, 600) for nodes, edges and axes; `label-small` (12px) for ticks, legends and edge notes; Geist 800 for the key node label.
- `value` (Geist 22px, 800) for the annotated number.
- `mono-label` / `mono-chip` (Geist Mono) for identifiers, endpoints, field names and bits.
- `math-var` (Newsreader italic) for H(X), I(X;Y), p(y|x), always with a plain-language label.
- `caption` goes below the frame in `ink-muted`, max 68ch, and says what to notice.
- The figure renderer embeds Jersey 25 and Geist from `fonts/` (SIL OFL); the `figure-*` styles in "Figure canvas" are the sizes on the 960px canvas.

## Layout

- Figure: `surface-frame` with `space-8` padding and a `radius-lg` corner; the panel inside uses `radius-xl` and `space-6`.
- Nodes use `radius-md` and `space-3` padding, `space-12` between ranks, `space-3`–`space-4` between siblings.
- Lines: `stroke-base` (1.5px) by default, `stroke-em` (2.5px) for the signal path, `stroke-hair` for gridlines only.
- To push context back while one path is highlighted, apply `opacity-recede` instead of adding colour.

## Which pattern for which explanation

- **Systems and software:** Architecture (C4), Sequence, Steps for pipelines.
- **AI/ML:** Node shapes (hexagon = model), Heatmap, Chart, Steps for training and eval loops.
- **Information theory:** Information (entropy as area, mutual information as overlap).
- **Privacy and security:** DataFlow and Region (trust zones as fills, alert for sensitive data and the finding).

## Using it

- Papyrus reads this folder as the site's figure design system (`figures.json` maps the figure roles to these tokens) and keeps this brand book and the component guidelines as its guide: `papyrus figures design show --guide`.
- In a page, load `tokens.css` and `components/bundle.css`; use the `.dg-*` classes or `var(--token)`, never hex values.

## Don't

- No gradients, drop shadows, glows or 3D; no rainbow palettes (five hues at most, usually one or two).
- No outline-only containers, coloured left-border cards or divider rules.
- Never let colour be the only difference: pair it with dash, weight, a word or a mark.
