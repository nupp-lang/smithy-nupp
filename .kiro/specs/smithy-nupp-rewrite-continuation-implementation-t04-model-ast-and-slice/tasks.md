---
repo: smithy-nupp
---

# Tasks

## Implementation

- [x] `rw-11a1b213-t04-model-ast-and-slice` Add the AST reader, closure checks, and the canonical slice model
  - Every .json file under services/slice/model loads with the prelude, and repeated loads are equal.
  - Closure computation terminates on recursive mixins and names ambiguous and missing services.
