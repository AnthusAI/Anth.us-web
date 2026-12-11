# Region
A group, boundary or trust zone drawn as a flat fill. This system does not use outline boxes or divider rules to group things.

**Provide:** a label (top-left, `label` or `dg-t-strong`) and the children.

- First level `.dg-region` (`surface-region`) on `surface-canvas`; nested level `.dg-region-strong`; nodes inside are `.dg-node-outline` so they read against the fill.
- Trust zones that hold sensitive data, and untrusted or attacker zones, use `.dg-fill-alert-tint` with an `alert-ink` label.
- Radius `radius-lg` for outer regions, 12px for nested; inset by `space-4`.
- Don't nest more than three levels; split the figure instead.
