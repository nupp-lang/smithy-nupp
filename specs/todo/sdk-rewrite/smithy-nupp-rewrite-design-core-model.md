# Smithy Nupp rewrite: core model design

The model library in `smithy.model`: the one loader, shapes and traits, nodes, validation events and the structural checks, and knowledge indexes. It answers AR1.1 of `smithy-nupp-rewrite-architecture`.

## Requirements
### Requirement M1: One loader
1. `ModelAssembler` SHALL be the only reader of Smithy models in the SDK, with one source shape whose first kind is the Smithy 2.0 JSON AST, and the generator and the dynamic client SHALL read models only through it (AR1.1).
2. The assembler SHALL bound each load by `LoadLimits` and SHALL report every refusal as a `ValidationEvent`, never as a raised error (AR1.1).
### Requirement M2: Model library parts
1. `smithy.model` SHALL export `Node` for trait, metadata and document values, and a shape's traits SHALL stay readable as `Node` values for traits the SDK does not know (AR1.1).
2. `smithy.model` SHALL export `KnowledgeIndex` with a per-model cache and `OperationIndex`, as Smithy's `Model.getKnowledge` and `OperationIndex` (AR1.1).
### Requirement M3: Model validation oracle
1. The assembler's structural checks SHALL pass the JSON AST cases of Smithy's model validation files at `smithy-lang/smithy@981f95a2cae567752b70749c1f04502c076a7a63`, compared on event ID, severity and shape ID, with each case the model package's test skips named with its reason (AR1.1).

## Scope
This design owns the `model-ingestion` area of the architecture's `## Major component contracts` and the `Model library` row of `## Components`: `smithy.model` at level 0, which imports no other rewrite package. It places the eight parts of the model library that the guide's `SMITHY_JAVA.md` "Smithy Model Library" names:

| Part | Where it sits | State |
| --- | --- | --- |
| 1. Assembler | `ModelAssembler` in `assembler.nupp`, with `ModelSource`, `LoadOptions` and `LoadLimits` | Landed |
| 2. Shapes and traits | `ShapeId`, `Shape`, `Member`, `ShapeKind`, `TraitMap` in `shapeid.nupp` and `shape.nupp`; a trait is kept as its decoded value, which `Node.from` reads | Landed |
| 3. Nodes | `Node` and `NodeType` in `node.nupp` | Stub |
| 4. Events and validators | `ValidationEvent`, `Severity`, `SourceLocation`, `Validator` in `validation.nupp` | Landed |
| 5. Structural checks and result | The assembler's checks in `assembler.nupp`, `resolve.nupp` and `closure.nupp`, and `ValidatedResult` | Landed |
| 6. Knowledge indexes | `KnowledgeIndex`, `knowledge` and `OperationIndex` in `knowledgeindex.nupp` | Stub |
| 7. Shapes to schemas | The converter in `smithy.schema`, which `smithy-nupp-rewrite-design-core-schema` designs | Not here |
| 8. Later parts | No IDL parser, no selectors, no metadata validators and no value validators | Out of scope |

Out of scope: the IDL parser, selectors, `ValidatorFactory` and value validation, which Smithy runs before the generator sees a model; a model's IDL file is converted with `smithy ast` first.

Not designed here: the shape-to-schema converter, which `smithy-nupp-rewrite-design-core-schema` designs.

## Files
Package: `smithy.model` at `packages/smithy-model/`. The landed files keep their code; the stubs below add parts 3 and 6.

| Path | Holds | Lands with |
| --- | --- | --- |
| `packages/smithy-model/src/smithy/model/node.nupp` | stub | spec |
| `packages/smithy-model/src/smithy/model/knowledgeindex.nupp` | stub | spec |
| `scripts/depcheck/rules/smithy-model.txt` | build | spec |
| `packages/smithy-model/tests/errorfiles/smithy/manifest.json` | oracle | `smithy-nupp-rewrite-core-model-validation-files` |

- `packages/smithy-model/src/smithy/model/init.nupp` exports `Node`, `NodeType`, `KnowledgeIndex`, `knowledge` and `OperationIndex` beside the landed exports, and `packages/smithy-model/surface.json` records them.
- `scripts/depcheck/rules/smithy-model.txt` lists the imports `## Levels` gives `smithy.model`: none.

## Symbols and signatures
The stubs give every signature; this section says what they can't.

- `Node` (`node.nupp`): one immutable value of the six `NodeType` kinds, after Smithy's `Node` and its `ObjectNode`, `ArrayNode`, `StringNode`, `NumberNode`, `BooleanNode` and `NullNode`. Nupp has one record with a kind field, as Smithy's `Node.getType`, instead of six classes, and the held value is private, so it is read only through the accessors. `Node.from` takes the decoded JSON value the assembler keeps for a trait, metadata entry or document, and fails with the RFC 6901 pointer of the first value that is no JSON value; the JSON null is the `serde.json.NULL` sentinel `TraitMap` already uses. A decoded Lua table keeps no key order, so an object node lists its members sorted by name; Smithy's `ObjectNode` keeps insertion order, which a decoded value has lost. An empty table is an array when `serde.json.isarray` says so and an object otherwise. Accessors of the wrong kind return nil or an empty list and never raise.
- `KnowledgeIndex` and `knowledge` (`knowledgeindex.nupp`): `KnowledgeIndex` is an empty marker, as Smithy's `public interface KnowledgeIndex {}`. Smithy's `Model.getKnowledge(Class, Function)` keys the cache by class; Nupp has no class token, so `knowledge` keys it by an index name and the model, and each index kind uses its own name. The cache is weak on the model, so it adds nothing to a model's lifetime. A build that raises caches nothing.
- `OperationIndex` (`knowledgeindex.nupp`): Smithy's `OperationIndex` with the `get` prefix dropped, as `Model:shape` drops it. Like Smithy's, it keeps its model and maps private, and it leaves out an input, output or error ID that names no shape of the model and an error that names no structure (`OperationIndex.java:67-74`). `errors` with a service ID is Smithy's `getErrors(service, operation)`: the service's errors first, then the operation's that the service does not list.
- `ModelAssembler`, `ValidatedResult`, `ValidationEvent`, `Validator` and the shape types are landed and keep their signatures. `Validator` is the seam where a later metadata validator would plug in.

## Contracts
### D1: Nodes
A node round-trips the value it was built from, lists object members sorted by name, and reads by kind.

| Input | Expected |
| --- | --- |
| `Node.from` of `{"b":1,"a":"x"}` decoded by `serde.json` | An `object` node; `memberNames()` is `{"a", "b"}`; `toValue()` is deeply equal to the input |
| `Node.from(json.NULL)` | A `null` node; `isNull()` is true; `stringValue()` is nil |
| `Node.from` of `[1,2]` decoded | An `array` node with two `number` elements, in order |
| `Node.from` of `[]` decoded | An empty `array` node; `toValue()` is still an array for `serde.json.isarray` |
| `Node.from` of `{}` decoded, and of a plain `{}` | An empty `object` node each; `memberNames()` is `{}` |
| `Node.from` of an array whose second element is a function | nil and `/1` |
| `member("missing")` on an object node | nil |
| `elements()` on a string node | `{}` |

### D2: Knowledge cache
`knowledge` builds an index once per model and name.

| Input | Expected |
| --- | --- |
| Two calls with model `m`, name `"op"` | The same instance; `build` ran once |
| `OperationIndex.of(m1)` and `OperationIndex.of(m2)`, where only `m2` has operation `op2` | Two instances; only the second gives `inputShape(op2)` |
| A `build` that raises, then a second call with a `build` that succeeds | The first call raises the build's error; the second returns the new index |
| `OperationIndex.of(m)` twice | The same instance |

### D3: Operation index
`OperationIndex` reads the input, output and errors of an operation.

| Input | Expected |
| --- | --- |
| An operation with input `A` and output `B` | `inputShape` is `A`, `outputShape` is `B` |
| An operation with no output | `outputShape` is nil |
| `errors(op)` for an operation with errors `E1`, `E3` | `{E1, E3}` |
| `errors(op, svc)` with service errors `E2`, `E1` | `{E2, E1, E3}` |
| A shape ID of a structure, not an operation | `inputShape` and `outputShape` nil; `errors` is `{}` |
| A shape ID that is not in the model | `inputShape` and `outputShape` nil; `errors` is `{}` |
| An operation listing an error ID that is not in the model | That error is left out |
| An operation listing an error ID that names a string shape | That error is left out |

### D4: One loader and its validation files
The assembler is the one loader, and its structural checks match Smithy's on the validation files. The cases are the oracle's, cited by file: each `<name>.json` of the vendored error files with its `<name>.errors`. The model package's own test runs them, as the landed `malformedtest` runs the loader cases, because `smithy.model` at level 0 cannot import the oracle runner in `smithy.conformance` at level 2.

| Input | Expected |
| --- | --- |
| Each vendored `<name>.json` the test doesn't skip | Its events equal the `<name>.errors` lines on event ID, severity and shape ID |
| A case whose events come only from validators the SDK doesn't run | Skipped, with the reason `validator not run` |
| A source over `LoadLimits.maxFileBytes` | A broken result with one ERROR event; no raised error |
| A source whose text is not JSON | A broken result with one `Model.MalformedJson` ERROR event |

## Lifecycle and failure
A `Model` and its shapes, traits and nodes are immutable after `assemble` returns, so they are shared across tasks with no lock. The knowledge cache is the one mutable state: it holds at most one index per model and name, lives as long as the model does, and a concurrent first call may build twice but keeps one result. `assemble` never raises for bad input: every refusal is an event in the `ValidatedResult`, and `unwrap` raises only when the caller asks for a broken model. Event messages never hold a trait value.

## Integration
- `smithy-nupp-rewrite-design-core-schema` reads `Model`, `Shape`, `Member`, `TraitMap` and `Node` to build schemas, and the converter is the one consumer of shapes at run time.
- `smithy-nupp-rewrite-design-codegen` reads `Model`, `OperationIndex` and later indexes through `knowledge`; an index the generator needs, such as Smithy's `TopologicalIndex`, is its own `KnowledgeIndex` in its package.
- `smithy-nupp-rewrite-design-dynamic-client` loads models with `ModelAssembler` only.

## Tests
- `modeltest/nodeKinds`: the cases of D1, and a property test that `Node.from(v):toValue()` is deeply equal to `v` and `memberNames()` is sorted for generated JSON values.
- `modeltest/knowledgeCache`: the cases of D2, and that the cache holds no model alive after the model is dropped.
- `modeltest/operationIndex`: the cases of D3 over `tests/fixtures/valid`.
- `modeltest/validationFiles`: the cases of D4, in the model package.
- The landed `malformedtest`, `loadertest`, `closuretest`, `determinismtest` and `shapeidtest` keep passing.
- Covers `A1`: `smithy-nupp-rewrite-core-model-validation-files`, `modeltest/validationFiles`

## Oracles
- Model validation files: the `.json` cases with their `.errors` files under `smithy-model/src/test/resources/software/amazon/smithy/model/errorfiles/` of `smithy-lang/smithy` at `981f95a2cae567752b70749c1f04502c076a7a63`, the `loader` cases as they are and the `validators` cases of structural checks converted with `smithy ast`. The case IDs are `errorfiles/loader/*` and `errorfiles/validators/*`, by file name. `smithy-nupp-rewrite-core-model-validation-files` runs them in `modeltest/validationFiles`, with each skipped case's reason beside it.
- Nodes and knowledge indexes: no oracle covers them; `## Tests` carries them.

## Commands
- Stub build: `sh scripts/pkg.sh packages/smithy-model check`.
- Tests: `sh scripts/pkg.sh packages/smithy-model test`.
- Public surface: `nupp run src/smithy/compat/main.nupp surface --root ../..` from `packages/smithy-compat`.
- Spec checks: `python3 .github/rewrite/check_rewrite_docs.py rewrite --specs specs`.

## Decisions implemented
- AR1.1: one `ModelAssembler` and no second loader.
- The architecture's `## Runtime schemas`: the eight parts, and unknown traits kept as `Node` values.

## Task order
Nodes, the knowledge indexes and the validation files change different files of one level 0 package, so they land side by side in one phase. None of them needs the oracle runner: the validation files run in the model package's own test.

## Breaking changes from previous version
None.

<!-- task-graph -->
```mermaid
graph TD
  subgraph phase_smithy_nupp_rewrite_core_model_parts["smithy-nupp-rewrite-core-model-parts Fill the model stubs and pass the validation files"]
    smithy_nupp_rewrite_core_model_nodes["smithy-nupp-rewrite-core-model-nodes Implement nodes behind their stub"]
    smithy_nupp_rewrite_core_model_knowledge["smithy-nupp-rewrite-core-model-knowledge Implement the knowledge cache and the operation index"]
    smithy_nupp_rewrite_core_model_validation_files["smithy-nupp-rewrite-core-model-validation-files Vendor the validation files and pass their structural cases"]
  end
```
<!-- /task-graph -->

## Tasks
- [ ] `smithy-nupp-rewrite-core-model-parts` Fill the model stubs and pass the validation files (**PARALLEL**) (**PHASE**)
  - [ ] `smithy-nupp-rewrite-core-model-nodes` Implement nodes behind their stub
    - Implements: M2.1, AR1.1, §D1
    - Replaces every stub body in `packages/smithy-model/src/smithy/model/node.nupp`, keeping each stub signature.
    - Uses: `smithy.model`
    - `modeltest/nodeKinds` proves the cases of D1 and the round-trip property; the pre-ready checks pass.
    - Rollback: revert the PR; the stubs stay and still build.
  - [ ] `smithy-nupp-rewrite-core-model-knowledge` Implement the knowledge cache and the operation index
    - Implements: M2.2, AR1.1, §D2, §D3
    - Replaces every stub body in `packages/smithy-model/src/smithy/model/knowledgeindex.nupp`, keeping each stub signature.
    - Uses: `smithy.model`
    - `modeltest/knowledgeCache` and `modeltest/operationIndex` prove the cases of D2 and D3; the pre-ready checks pass.
    - Rollback: revert the PR; the stubs stay and still build.
  - [ ] `smithy-nupp-rewrite-core-model-validation-files` Vendor the validation files and pass their structural cases
    - Implements: M1.1, M1.2, M3.1, AR1.1, §D4
    - Adds `packages/smithy-model/tests/errorfiles/smithy/manifest.json`: each vendored file's source path and SHA-256 at `981f95a2cae567752b70749c1f04502c076a7a63`, with the upstream `NOTICE`.
    - Changes `packages/smithy-model/tests/errorfiles/smithy/`: replaces the copy at `7e21b5cb08d8a139c7f6d800d784e91c93529c2c` with the pinned one, and adds the structural `validators` cases.
    - Uses: `smithy.model`
    - `modeltest/validationFiles` runs each vendored case in the model package; every case it doesn't skip passes, and each skipped case names its reason.
    - Rollback: revert the PR; the earlier copy and `malformedtest` stay.
