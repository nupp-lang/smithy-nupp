---
repo: smithy-nupp
---

# Tasks

## Implementation

- [ ] `rw-ab5afae2-g2-t05b-runtime-schemas-values` Build smithy.schema schemas, registry, extensions, and values
  - The same ShapeId yields the same schema instance, including through recursive references, and member indexes are stable across runs.
  - Concurrent extension lookups publish one value, and @sensitive members are redacted.
  - A generated record and the equivalent Document serialize through the same ShapeSerializer calls, and two clients never share a TypeRegistry.
