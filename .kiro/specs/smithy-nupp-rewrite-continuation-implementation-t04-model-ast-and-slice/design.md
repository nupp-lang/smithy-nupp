# Design: Smithy Nupp bounded slice implementation plan: Add the AST reader, closure checks, and the canonical slice model

## References

- Architecture: `architecture/target-architecture/architecture.json` (`037ea923c88880dab99480abe45e6864677cbc5909f625326e5e0aa8deaad57f`)
- Design: `design/design-models/design.json` (`826695f925f257864adcf0c42726afa6f2f2f607d1f0ab119afa0b9887714ab6`)
- Design: `design/design-compatibility/design.json` (`f99ec948f7a8e82f433a32b8e73751000f4c2ce67977901eaa7cd2ca0a42f020`)

## Validation lanes

- None

## Planned commit sequence

- 4. Add the AST reader, closure checks, and the canonical slice model: `t04-model-ast-and-slice`

## Task details

### T1. t04-model-ast-and-slice

Add the AST reader, closure checks, and the canonical slice model

- Repository: `smithy-nupp`
- Designs: `design-models`, `design-compatibility`

#### Instructions

- Create services/slice/model/slice.json as the canonical example.slice#Slice JSON AST: one restJson1 operation with a label, a query parameter, a header, a JSON body member, and the SigV4 auth trait (the U-slice default); packages/smithy-model/tests/fixtures/valid/slice.json stays a byte-identical copy.
- Move JSON AST reading out of loader.nupp into AstReader.read and express ModelLoader.load as internPass then resolvePass, keeping Model, ModelSource, LoadOptions, InputDigest, and ModelProvenance where t02 defined them; do not create provenance.nupp or options.nupp.
- Add the design-models cases to the existing smithy-model test files and add closuretest.nupp, so both designs' cases run in one suite.

#### Rollback

- Revert this task's commit; the loader returns to the t02 reader and the slice model is removed.
- Re-run sh scripts/bootstrap.sh --verify and the previous task's commands to confirm the tree is back at the prior green state.

#### Files

- `services/slice/model/slice.json` (create): The bounded slice service model (U-slice default) as a Smithy 2.0 JSON AST, the only input the generator reads for example.slice.
- `packages/smithy-model/src/smithy/model/ast.nupp` (create): Read one declared AST file into a bounded document tree.
- `packages/smithy-model/src/smithy/model/loader.nupp` (modify): Implement the two-pass loader with mixins, apply statements, metadata, and enum member lists.
- `packages/smithy-model/src/smithy/model/prelude.nupp` (modify): Provide the Smithy prelude shapes with one identity per Model.
- `packages/smithy-model/src/smithy/model/closure.nupp` (modify): Select one service and compute its closure of operations, resources, and error shapes.
- `packages/smithy-model/src/smithy/model/init.nupp` (modify): Declare module smithy.model and export the only public types of the model loader.
- `packages/smithy-model/tests/shapeidtest.nupp` (modify): Test absolute shape ID validation.
- `packages/smithy-model/tests/loadertest.nupp` (modify): Test loading the slice model, the prelude, and a model with recursion, mixins, apply, and enum members.
- `packages/smithy-model/tests/malformedtest.nupp` (modify): Test every rejected input path.
- `packages/smithy-model/tests/closuretest.nupp` (create): Test service selection and closure termination.
- `packages/smithy-model/tests/fixtures/recursive-mixin.json` (create): Smithy 2.0 JSON AST fixture with a recursive structure, a mixin, an apply statement, enum and intEnum members, and metadata.
- `packages/smithy-model/bench/load.bench.nupp` (modify): Benchmark loader time and allocation per shape.

#### Tests

- `packages/smithy-model/tests/shapeidtest.nupp::parsesAbsoluteIds`
- `packages/smithy-model/tests/shapeidtest.nupp::rejectsInvalidIds`
- `packages/smithy-model/tests/loadertest.nupp::loadsSliceAndPrelude`
- `packages/smithy-model/tests/loadertest.nupp::loadsRecursionMixinsApplyEnums`
- `packages/smithy-model/tests/loadertest.nupp::loadIsDeterministic`
- `packages/smithy-model/tests/malformedtest.nupp::rejectsMalformedInputs`
- `packages/smithy-model/tests/malformedtest.nupp::boundsOversizedAndDeepInputs`
- `packages/smithy-model/tests/malformedtest.nupp::omitsSensitiveValuesFromErrors`
- `packages/smithy-model/tests/closuretest.nupp::closureTerminatesOnRecursion`
- `packages/smithy-model/tests/closuretest.nupp::ambiguousAndMissingService`

#### Commands

- `["sh", "scripts/pkg.sh", "smithy-model", "check"]`
- `["sh", "scripts/pkg.sh", "smithy-model", "test"]`
