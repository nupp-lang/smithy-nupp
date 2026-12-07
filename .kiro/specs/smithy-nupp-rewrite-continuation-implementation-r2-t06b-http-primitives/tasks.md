---
repo: smithy-nupp
---

# Tasks

## Implementation

- [ ] `rw-ab5afae2-g2-t06b-http-primitives` Build smithy.http messages, bodies, checksums, and the in-memory transport
  - A StreamBody is single use and every body closes exactly once.
  - InMemoryTransport returns its script in order and tracks live responses.
