---
repo: smithy-nupp
---

# Tasks

## Implementation

- [x] `rw-11a1b213-t03-compatibility-guard` Build the smithy.compat pin, format, surface, and boundary guards
  - CompilerPin.check accepts the exact pinned commit and reports both commits on a mismatch.
  - ImportBoundaryCheck accepts the default rules over the repository and flags forbidden edges and internal imports in its fixtures.
