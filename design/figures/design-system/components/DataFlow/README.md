# DataFlow
Privacy and security data-flow diagrams: where data goes, across which trust zones, and where it leaks.

**Provide:** sources, processors, stores, trust zones, and the finding.

- Trust zones are Region fills (alert tint for PII and secrets zones). Data classes: alert edges for sensitive data, machine for ordinary data.
- Controls that protect (redaction, encryption, auth) are human nodes when a person owns them, machine nodes when automated.
- The finding — the leak, bypass or attack path — is the one heavy edge: `dg-edge-em dg-edge-alert`, with an `alert-ink` label. Use `signal` only if the figure's point is not a threat.
