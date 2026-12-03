---
repo: smithy-nupp
---

# Tasks

## Implementation

- [ ] `rw-11a1b213-t05-runtime-schemas-values` Build smithy.schema schemas, registry, extensions, and values
  - The same ShapeId yields the same schema instance, including through recursive references, and member indexes are stable across runs.
  - Concurrent extension lookups publish one value, and @sensitive members are redacted.
