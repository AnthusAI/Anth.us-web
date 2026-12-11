# Node
A box for a thing: service, actor, store, model, secret. Neutral first; colour only when the category matters to the argument.

**Provide:** a label (`label`, 1–3 words), optional chip line (`mono-chip`: tech, protocol, cardinality), and a role.

- Default: `.dg-node` (`surface-region` fill, no stroke). External or boundary-crossing: `.dg-node-outline`.
- Category: `.dg-node-human|machine|alert|model` — tint fill, base stroke, text in `ink-strong`. Threat or the one thing: `.dg-node-signal`.
- Shapes: cylinder = data store, hexagon = model/encoder, pill = state or verdict, rounded rect = everything else.
- Ghost (`.dg-node-ghost`, `ink-faint` dashed) for planned, optional or out-of-scope things; its label in `ink-muted`.
- Don't: use more than two category hues in one figure unless the legend is the point; never fill a node with a dark colour and white text in light mode.
