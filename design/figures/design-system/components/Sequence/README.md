# Sequence
Sequence diagrams: participants on top, lifelines down, messages across.

**Provide:** participants (left to right in call order) and messages in time order.

- Participants as small nodes (role colours as in Node); lifelines in `stroke-subtle` — the one place a thin rule is right.
- Activations: `surface-region-strong` bars (12px) or a role tint.
- Messages in `mono-label`; returns point left; async messages dashed; the failing or interesting message `dg-edge-em`.
