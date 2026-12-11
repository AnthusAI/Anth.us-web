# Edge
An arrow between nodes. Weight says importance, dash says time, hue says what flows.

**Provide:** endpoints, direction, optional label (`label-small` or `mono-label` for endpoints/messages).

- Default `.dg-edge` (`stroke`, 1.5px) with the `dg-head` marker. Async, event or eventual: add `.dg-edge-async`.
- The path the figure is about: `.dg-edge-em` (`signal`, 2.5px, larger head). One per figure, two at most.
- Content hue only when it carries meaning: machine = data, alert = sensitive data or attack paths, model = gradients and learning signals, human = approvals.
- Route orthogonally in architecture views, curve gently in conceptual ones; never cross a label.
- Markers live in the same SVG and are id-scoped per theme when both themes render on one page.
