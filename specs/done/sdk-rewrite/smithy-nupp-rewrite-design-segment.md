---
projected: true
repo: nupp-lang/smithy-nupp
share: true
---

# Smithy Nupp completed segment design

This projected component spec imports the accepted r2 design and
implementation-plan records into Avoozl-native task form. The source plan is
`build/sdk-rewrite/smithy-nupp/rewrite-smithy-nupp-2026-11-29/planning/implementation-plan-r2/deliverable.md` at SHA-256 `a1b8648019f656955d03d2d1186290cf5dd20d1f500a60e5288357af59120e3b`. The spec changes orchestration,
not the accepted architecture.

## Requirements

### Requirement CR1: Preserve the accepted architecture

1. The implementation SHALL follow the accepted r2 architecture at
   `build/sdk-rewrite/smithy-nupp/rewrite-smithy-nupp-2026-11-29/architecture/target-architecture-r2/deliverable.md` with SHA-256 `6fc137f24c9c6192b28ccd5338efcae5d6e026bb543e5f8d9ebfcb4cafc5a02a` (AR1, AR2, AR3).
2. It SHALL keep one Nupp-native runtime and authoritative Nupp code
   generator; Smithy-Java remains a reference implementation, not a host
   dependency (AR2).

### Requirement CR2: Preserve accepted component designs

1. Each phase SHALL implement the files, symbols, algorithms, lifecycle,
   tests, and commands in its numbered design section below (AR3, AR4).
2. The following accepted r2 component records are normative:

- `build/sdk-rewrite/smithy-nupp/rewrite-smithy-nupp-2026-11-29/design/design-foundation-r2/deliverable.md` at SHA-256 `ca91bad564e46ede7c190f9e169d3ff4879ca7788a356eba5d1b12129b74172e`
- `build/sdk-rewrite/smithy-nupp/rewrite-smithy-nupp-2026-11-29/design/design-models-r2/deliverable.md` at SHA-256 `da5d7007e51e66e7f47beb4528f8a4d9327604358eb738c710173f1db9106edb`
- `build/sdk-rewrite/smithy-nupp/rewrite-smithy-nupp-2026-11-29/design/design-pipeline-r2/deliverable.md` at SHA-256 `0a252de834e45b17db1efac8c666ad314d3763beb1e0342f017302f5db5d140d`
- `build/sdk-rewrite/smithy-nupp/rewrite-smithy-nupp-2026-11-29/design/design-transport-r2/deliverable.md` at SHA-256 `2479a742b429922f379a86107399d30c54d69df36adb449f1fbd67b972b46564`
- `build/sdk-rewrite/smithy-nupp/rewrite-smithy-nupp-2026-11-29/design/design-compatibility-r2/deliverable.md` at SHA-256 `bb2bc7df7f03608cf718c9239e4206d237e327b89a4f7ff7f8d077a584633bbe`

### Requirement CR3: Preserve the platform floor

1. Every phase SHALL build with Nupp compiler commit `6fd533a0bd2ab333ea1b4122627714e64002135b` on
   the arm64 hosts in the assignment and SHALL not introduce a JVM-hosted
   generator (AR2, AR6).

### Requirement CR4: Keep each phase independently reviewable

1. Every phase SHALL land in its own pull request and SHALL leave the
   destination CI check `Smithy Nupp` green (AR5).
2. A phase SHALL build only on destination commit `331c337cbec4fb1c4e081223c982bb569c7ca772` or
   work merged by an earlier phase in this spec (AR5).


## Scope

This completed segment owns repository/toolchain foundation and the bounded t01–t07b slice of model ingestion, compatibility, runtime schemas and values, HTTP primitives, and endpoint runtime. All code is present at `331c337cbec4fb1c4e081223c982bb569c7ca772`.

The destination is `nupp-lang/smithy-nupp`. The runtime and generator remain
Nupp-native. This spec uses the accepted r2 architecture, five accepted
component designs, and the exact phase records below.

## Files

| Path | Holds | Lands with |
| --- | --- | --- |
| `nupp.pin.json` | build | `smithy-nupp-rewrite-t01-repository-foundation` |
| `bin/nupp` | build | `smithy-nupp-rewrite-t01-repository-foundation` |
| `scripts/pkg.sh` | build | `smithy-nupp-rewrite-t01-repository-foundation` |
| `scripts/check-all.sh` | build | `smithy-nupp-rewrite-t01-repository-foundation` |
| `scripts/test-wrapper.sh` | build | `smithy-nupp-rewrite-t01-repository-foundation` |
| `.gitignore` | build | `smithy-nupp-rewrite-t01-repository-foundation` |
| `scripts/bootstrap.sh` | build | `smithy-nupp-rewrite-t01-repository-foundation` |
| `scripts/test-bootstrap.sh` | build | `smithy-nupp-rewrite-t01-repository-foundation` |
| `packages/smithy-model/src/smithy/model/init.nupp` | build | `smithy-nupp-rewrite-t02-model-loader-core` |
| `packages/smithy-model/src/smithy/model/shapeid.nupp` | build | `smithy-nupp-rewrite-t02-model-loader-core` |
| `packages/smithy-model/src/smithy/model/shape.nupp` | build | `smithy-nupp-rewrite-t02-model-loader-core` |
| `packages/smithy-model/src/smithy/model/errors.nupp` | build | `smithy-nupp-rewrite-t02-model-loader-core` |
| `packages/smithy-model/src/smithy/model/limits.nupp` | build | `smithy-nupp-rewrite-t02-model-loader-core` |
| `packages/smithy-model/src/smithy/model/source.nupp` | build | `smithy-nupp-rewrite-t02-model-loader-core` |
| `packages/smithy-model/src/smithy/model/model.nupp` | build | `smithy-nupp-rewrite-t02-model-loader-core` |
| `packages/smithy-model/src/smithy/model/prelude.nupp` | build | `smithy-nupp-rewrite-t02-model-loader-core` |
| `packages/smithy-model/src/smithy/model/loader.nupp` | build | `smithy-nupp-rewrite-t02-model-loader-core` |
| `packages/smithy-model/src/smithy/model/resolve.nupp` | build | `smithy-nupp-rewrite-t02-model-loader-core` |
| `packages/smithy-model/src/smithy/model/closure.nupp` | build | `smithy-nupp-rewrite-t02-model-loader-core` |
| `packages/smithy-model/tests/shapeidtest.nupp` | oracle | `smithy-nupp-rewrite-t02-model-loader-core` |
| `packages/smithy-model/tests/loadertest.nupp` | oracle | `smithy-nupp-rewrite-t02-model-loader-core` |
| `packages/smithy-model/tests/malformedtest.nupp` | oracle | `smithy-nupp-rewrite-t02-model-loader-core` |
| `packages/smithy-model/tests/determinismtest.nupp` | oracle | `smithy-nupp-rewrite-t02-model-loader-core` |
| `packages/smithy-model/tests/helpers/golden.nupp` | oracle | `smithy-nupp-rewrite-t02-model-loader-core` |
| `packages/smithy-model/tests/fixtures/valid/slice.json` | oracle | `smithy-nupp-rewrite-t02-model-loader-core` |
| `packages/smithy-model/tests/fixtures/valid/features.json` | oracle | `smithy-nupp-rewrite-t02-model-loader-core` |
| `packages/smithy-model/tests/fixtures/malformed/cases.json` | oracle | `smithy-nupp-rewrite-t02-model-loader-core` |
| `packages/smithy-model/tests/fixtures/malformed/sensitive.json` | oracle | `smithy-nupp-rewrite-t02-model-loader-core` |
| `packages/smithy-model/tests/golden/slice.shapes.txt` | oracle | `smithy-nupp-rewrite-t02-model-loader-core` |
| `packages/smithy-model/tests/golden/features.shapes.txt` | oracle | `smithy-nupp-rewrite-t02-model-loader-core` |
| `packages/smithy-model/bench/load.bench.nupp` | oracle | `smithy-nupp-rewrite-t02-model-loader-core` |
| `packages/smithy-model/bench/baseline.json` | oracle | `smithy-nupp-rewrite-t02-model-loader-core` |
| `packages/smithy-compat/src/smithy/compat/init.nupp` | build | `smithy-nupp-rewrite-t03-compatibility-guard` |
| `packages/smithy-compat/src/smithy/compat/pin.nupp` | build | `smithy-nupp-rewrite-t03-compatibility-guard` |
| `packages/smithy-compat/src/smithy/compat/formats.nupp` | build | `smithy-nupp-rewrite-t03-compatibility-guard` |
| `packages/smithy-compat/src/smithy/compat/surface.nupp` | build | `smithy-nupp-rewrite-t03-compatibility-guard` |
| `packages/smithy-compat/src/smithy/compat/boundaries.nupp` | build | `smithy-nupp-rewrite-t03-compatibility-guard` |
| `packages/smithy-compat/src/smithy/compat/main.nupp` | build | `smithy-nupp-rewrite-t03-compatibility-guard` |
| `packages/smithy-compat/surface.json` | build | `smithy-nupp-rewrite-t03-compatibility-guard` |
| `packages/smithy-compat/tests/pintest.nupp` | oracle | `smithy-nupp-rewrite-t03-compatibility-guard` |
| `packages/smithy-compat/tests/formattest.nupp` | oracle | `smithy-nupp-rewrite-t03-compatibility-guard` |
| `packages/smithy-compat/tests/surfacetest.nupp` | oracle | `smithy-nupp-rewrite-t03-compatibility-guard` |
| `packages/smithy-compat/tests/boundarytest.nupp` | oracle | `smithy-nupp-rewrite-t03-compatibility-guard` |
| `packages/smithy-compat/tests/fixtures/pin/valid.json` | oracle | `smithy-nupp-rewrite-t03-compatibility-guard` |
| `packages/smithy-model/surface.json` | build | `smithy-nupp-rewrite-t03-compatibility-guard` |
| `services/slice/model/slice.json` | build | `smithy-nupp-rewrite-t04-model-ast-and-slice` |
| `packages/smithy-model/src/smithy/model/ast.nupp` | build | `smithy-nupp-rewrite-t04-model-ast-and-slice` |
| `packages/smithy-model/src/smithy/model/loader.nupp` | build | `smithy-nupp-rewrite-t04-model-ast-and-slice` |
| `packages/smithy-model/src/smithy/model/prelude.nupp` | build | `smithy-nupp-rewrite-t04-model-ast-and-slice` |
| `packages/smithy-model/src/smithy/model/closure.nupp` | build | `smithy-nupp-rewrite-t04-model-ast-and-slice` |
| `packages/smithy-model/src/smithy/model/init.nupp` | build | `smithy-nupp-rewrite-t04-model-ast-and-slice` |
| `packages/smithy-model/tests/shapeidtest.nupp` | oracle | `smithy-nupp-rewrite-t04-model-ast-and-slice` |
| `packages/smithy-model/tests/loadertest.nupp` | oracle | `smithy-nupp-rewrite-t04-model-ast-and-slice` |
| `packages/smithy-model/tests/malformedtest.nupp` | oracle | `smithy-nupp-rewrite-t04-model-ast-and-slice` |
| `packages/smithy-model/tests/closuretest.nupp` | oracle | `smithy-nupp-rewrite-t04-model-ast-and-slice` |
| `packages/smithy-model/tests/fixtures/recursive-mixin.json` | oracle | `smithy-nupp-rewrite-t04-model-ast-and-slice` |
| `packages/smithy-model/bench/load.bench.nupp` | oracle | `smithy-nupp-rewrite-t04-model-ast-and-slice` |
| `packages/smithy-schema/src/smithy/schema/init.nupp` | build | `smithy-nupp-rewrite-t05b-runtime-schemas-values` |
| `packages/smithy-schema/src/smithy/schema/schema.nupp` | build | `smithy-nupp-rewrite-t05b-runtime-schemas-values` |
| `packages/smithy-schema/src/smithy/schema/shapes.nupp` | build | `smithy-nupp-rewrite-t05b-runtime-schemas-values` |
| `packages/smithy-schema/src/smithy/schema/operation.nupp` | build | `smithy-nupp-rewrite-t05b-runtime-schemas-values` |
| `packages/smithy-schema/src/smithy/schema/registry.nupp` | build | `smithy-nupp-rewrite-t05b-runtime-schemas-values` |
| `packages/smithy-schema/src/smithy/schema/traits.nupp` | build | `smithy-nupp-rewrite-t05b-runtime-schemas-values` |
| `packages/smithy-schema/src/smithy/schema/extension.nupp` | build | `smithy-nupp-rewrite-t05b-runtime-schemas-values` |
| `packages/smithy-schema/src/smithy/schema/value.nupp` | build | `smithy-nupp-rewrite-t05b-runtime-schemas-values` |
| `packages/smithy-schema/src/smithy/schema/document.nupp` | build | `smithy-nupp-rewrite-t05b-runtime-schemas-values` |
| `packages/smithy-schema/src/smithy/schema/serialization.nupp` | build | `smithy-nupp-rewrite-t05b-runtime-schemas-values` |
| `packages/smithy-schema/src/smithy/schema/typeregistry.nupp` | build | `smithy-nupp-rewrite-t05b-runtime-schemas-values` |
| `packages/smithy-schema/tests/identitytest.nupp` | oracle | `smithy-nupp-rewrite-t05b-runtime-schemas-values` |
| `packages/smithy-schema/tests/registrytest.nupp` | oracle | `smithy-nupp-rewrite-t05b-runtime-schemas-values` |
| `packages/smithy-schema/tests/extensiontest.nupp` | oracle | `smithy-nupp-rewrite-t05b-runtime-schemas-values` |
| `packages/smithy-schema/tests/valuetest.nupp` | oracle | `smithy-nupp-rewrite-t05b-runtime-schemas-values` |
| `packages/smithy-schema/tests/redactiontest.nupp` | oracle | `smithy-nupp-rewrite-t05b-runtime-schemas-values` |
| `packages/smithy-schema/tests/documenttest.nupp` | oracle | `smithy-nupp-rewrite-t05b-runtime-schemas-values` |
| `packages/smithy-schema/tests/typeregistrytest.nupp` | oracle | `smithy-nupp-rewrite-t05b-runtime-schemas-values` |
| `packages/smithy-schema/bench/registry.bench.nupp` | oracle | `smithy-nupp-rewrite-t05b-runtime-schemas-values` |
| `packages/smithy-http/src/smithy/http/init.nupp` | build | `smithy-nupp-rewrite-t06b-http-primitives` |
| `packages/smithy-http/src/smithy/http/headers.nupp` | build | `smithy-nupp-rewrite-t06b-http-primitives` |
| `packages/smithy-http/src/smithy/http/body.nupp` | build | `smithy-nupp-rewrite-t06b-http-primitives` |
| `packages/smithy-http/src/smithy/http/request.nupp` | build | `smithy-nupp-rewrite-t06b-http-primitives` |
| `packages/smithy-http/src/smithy/http/response.nupp` | build | `smithy-nupp-rewrite-t06b-http-primitives` |
| `packages/smithy-http/src/smithy/http/transfer.nupp` | build | `smithy-nupp-rewrite-t06b-http-primitives` |
| `packages/smithy-http/src/smithy/http/transport.nupp` | build | `smithy-nupp-rewrite-t06b-http-primitives` |
| `packages/smithy-http/src/smithy/http/checksum.nupp` | build | `smithy-nupp-rewrite-t06b-http-primitives` |
| `packages/smithy-http/src/smithy/http/eventstream.nupp` | build | `smithy-nupp-rewrite-t06b-http-primitives` |
| `packages/smithy-http/src/smithy/http/testing/memory.nupp` | build | `smithy-nupp-rewrite-t06b-http-primitives` |
| `packages/smithy-http/tests/headerstest.nupp` | oracle | `smithy-nupp-rewrite-t06b-http-primitives` |
| `packages/smithy-http/tests/bodytest.nupp` | oracle | `smithy-nupp-rewrite-t06b-http-primitives` |
| `packages/smithy-http/tests/checksumtest.nupp` | oracle | `smithy-nupp-rewrite-t06b-http-primitives` |
| `packages/smithy-http/tests/memorytest.nupp` | oracle | `smithy-nupp-rewrite-t06b-http-primitives` |
| `packages/smithy-endpoints/src/smithy/endpoints/init.nupp` | build | `smithy-nupp-rewrite-t07b-endpoint-runtime` |
| `packages/smithy-endpoints/src/smithy/endpoints/endpoint.nupp` | build | `smithy-nupp-rewrite-t07b-endpoint-runtime` |
| `packages/smithy-endpoints/src/smithy/endpoints/resolver.nupp` | build | `smithy-nupp-rewrite-t07b-endpoint-runtime` |
| `packages/smithy-endpoints/src/smithy/endpoints/ruleset.nupp` | build | `smithy-nupp-rewrite-t07b-endpoint-runtime` |
| `packages/smithy-endpoints/src/smithy/endpoints/functions.nupp` | build | `smithy-nupp-rewrite-t07b-endpoint-runtime` |
| `packages/smithy-endpoints/src/smithy/endpoints/context.nupp` | build | `smithy-nupp-rewrite-t07b-endpoint-runtime` |
| `packages/smithy-endpoints/src/smithy/endpoints/bytecode.nupp` | build | `smithy-nupp-rewrite-t07b-endpoint-runtime` |
| `packages/smithy-endpoints/src/smithy/endpoints/evaluator.nupp` | build | `smithy-nupp-rewrite-t07b-endpoint-runtime` |
| `packages/smithy-endpoints/src/smithy/endpoints/bytecoderesolver.nupp` | build | `smithy-nupp-rewrite-t07b-endpoint-runtime` |
| `packages/smithy-endpoints/src/smithy/endpoints/tree.nupp` | build | `smithy-nupp-rewrite-t07b-endpoint-runtime` |
| `packages/smithy-endpoints/src/smithy/endpoints/template.nupp` | build | `smithy-nupp-rewrite-t07b-endpoint-runtime` |
| `packages/smithy-endpoints/tests/contexttest.nupp` | oracle | `smithy-nupp-rewrite-t07b-endpoint-runtime` |
| `packages/smithy-endpoints/tests/functionstest.nupp` | oracle | `smithy-nupp-rewrite-t07b-endpoint-runtime` |
| `packages/smithy-endpoints/tests/fixtures/vectors/slice.json` | oracle | `smithy-nupp-rewrite-t07b-endpoint-runtime` |
| `packages/smithy-endpoints/tests/fixtures/vectors/standard.json` | oracle | `smithy-nupp-rewrite-t07b-endpoint-runtime` |

## Symbols and signatures

- §D1 defines 24 symbol or generated-surface contract(s) for `t01-repository-foundation`.
- §D2 defines 43 symbol or generated-surface contract(s) for `t02-model-loader-core`.
- §D3 defines 28 symbol or generated-surface contract(s) for `t03-compatibility-guard`.
- §D4 defines 12 symbol or generated-surface contract(s) for `t04-model-ast-and-slice`.
- §D5 defines 71 symbol or generated-surface contract(s) for `t05b-runtime-schemas-values`.
- §D6 defines 36 symbol or generated-surface contract(s) for `t06b-http-primitives`.
- §D7 defines 30 symbol or generated-surface contract(s) for `t07b-endpoint-runtime`.

## Algorithms

- §D1 defines 8 ordered implementation instruction(s) for `t01-repository-foundation`.
- §D2 defines 4 ordered implementation instruction(s) for `t02-model-loader-core`.
- §D3 defines 3 ordered implementation instruction(s) for `t03-compatibility-guard`.
- §D4 defines 3 ordered implementation instruction(s) for `t04-model-ast-and-slice`.
- §D5 defines 5 ordered implementation instruction(s) for `t05b-runtime-schemas-values`.
- §D6 defines 3 ordered implementation instruction(s) for `t06b-http-primitives`.
- §D7 defines 4 ordered implementation instruction(s) for `t07b-endpoint-runtime`.

## Lifecycle and failure

- §D1 defines generated boundaries, cleanup obligations, failure handling, and rollback for `t01-repository-foundation`.
- §D2 defines generated boundaries, cleanup obligations, failure handling, and rollback for `t02-model-loader-core`.
- §D3 defines generated boundaries, cleanup obligations, failure handling, and rollback for `t03-compatibility-guard`.
- §D4 defines generated boundaries, cleanup obligations, failure handling, and rollback for `t04-model-ast-and-slice`.
- §D5 defines generated boundaries, cleanup obligations, failure handling, and rollback for `t05b-runtime-schemas-values`.
- §D6 defines generated boundaries, cleanup obligations, failure handling, and rollback for `t06b-http-primitives`.
- §D7 defines generated boundaries, cleanup obligations, failure handling, and rollback for `t07b-endpoint-runtime`.

## Integration

- §D1 defines the dependencies and exchanged package contracts for `t01-repository-foundation`.
- §D2 defines the dependencies and exchanged package contracts for `t02-model-loader-core`.
- §D3 defines the dependencies and exchanged package contracts for `t03-compatibility-guard`.
- §D4 defines the dependencies and exchanged package contracts for `t04-model-ast-and-slice`.
- §D5 defines the dependencies and exchanged package contracts for `t05b-runtime-schemas-values`.
- §D6 defines the dependencies and exchanged package contracts for `t06b-http-primitives`.
- §D7 defines the dependencies and exchanged package contracts for `t07b-endpoint-runtime`.

## Tests

- §D1 defines 5 exact test target(s) for `t01-repository-foundation`.
- §D2 defines 13 exact test target(s) for `t02-model-loader-core`.
- §D3 defines 9 exact test target(s) for `t03-compatibility-guard`.
- §D4 defines 10 exact test target(s) for `t04-model-ast-and-slice`.
- §D5 defines 16 exact test target(s) for `t05b-runtime-schemas-values`.
- §D6 defines 11 exact test target(s) for `t06b-http-primitives`.
- §D7 defines 4 exact test target(s) for `t07b-endpoint-runtime`.

## Oracles

- The exact test targets in §D1–§D7 are the offline oracles for their
  completed phases; their landed pull requests and `Smithy Nupp` results are
  the historical evidence for this imported record.
- No completed phase depends on live AWS calls or a cost-bearing benchmark.

## Commands

- §D1 defines 4 executable validation command(s) for `t01-repository-foundation`.
- §D2 defines 3 executable validation command(s) for `t02-model-loader-core`.
- §D3 defines 4 executable validation command(s) for `t03-compatibility-guard`.
- §D4 defines 2 executable validation command(s) for `t04-model-ast-and-slice`.
- §D5 defines 3 executable validation command(s) for `t05b-runtime-schemas-values`.
- §D6 defines 2 executable validation command(s) for `t06b-http-primitives`.
- §D7 defines 2 executable validation command(s) for `t07b-endpoint-runtime`.

## Decisions implemented

- §D1 maps `t01-repository-foundation` to its architecture decisions, references, extensions, roles, and component contracts.
- §D2 maps `t02-model-loader-core` to its architecture decisions, references, extensions, roles, and component contracts.
- §D3 maps `t03-compatibility-guard` to its architecture decisions, references, extensions, roles, and component contracts.
- §D4 maps `t04-model-ast-and-slice` to its architecture decisions, references, extensions, roles, and component contracts.
- §D5 maps `t05b-runtime-schemas-values` to its architecture decisions, references, extensions, roles, and component contracts.
- §D6 maps `t06b-http-primitives` to its architecture decisions, references, extensions, roles, and component contracts.
- §D7 maps `t07b-endpoint-runtime` to its architecture decisions, references, extensions, roles, and component contracts.

## Task order

1. `t01-repository-foundation` follows the accepted cutover base `331c337cbec4fb1c4e081223c982bb569c7ca772` and lands before the next numbered phase.
2. `t02-model-loader-core` follows `t01-repository-foundation` and lands before the next numbered phase.
3. `t03-compatibility-guard` follows `t02-model-loader-core` and lands before the next numbered phase.
4. `t04-model-ast-and-slice` follows `t03-compatibility-guard` and lands before the next numbered phase.
5. `t05b-runtime-schemas-values` follows `t04-model-ast-and-slice` and lands before the next numbered phase.
6. `t06b-http-primitives` follows `t05b-runtime-schemas-values` and lands before the next numbered phase.
7. `t07b-endpoint-runtime` follows `t06b-http-primitives` and lands before the next numbered phase.

## Design details

### D1: t01-repository-foundation

#### Files
- `nupp.pin.json` — **create**: The one data file that records the pinned Nupp compiler commit, the format version of this file, and the supported host. The compatibility guard, the compiler wrapper, and the packaging gate all read this file and no other source of the pin.
- `bin/nupp` — **create**: Compiler wrapper that every build, test, run, bench, and check command in this repository goes through. It resolves the pinned compiler from NUPP_HOME, runs the compatibility guard with the compiler that NUPP_HOME names, and only then hands the original arguments to that compiler.
- `scripts/pkg.sh` — **create**: Runs one nupp subcommand for one package directory through the wrapper, so every package is built and tested as its own Nupp project from its own directory and no command depends on the caller's working directory.
- `scripts/check-all.sh` — **create**: The root script that runs the guard checks and then check, build, and test for every package in dependency order. It is the single command that a continuous integration job and a developer run before a change lands.
- `scripts/test-wrapper.sh` — **create**: Shell test for bin/nupp. It runs the wrapper against a stub NUPP_HOME that holds a fake compiler, so the refusal paths are tested without a second real compiler.
- `.gitignore` — **create**: Keeps generated build output, the rock tree, and local benchmark records out of version control while leaving the generated service tree and the snapshot files committed.
- `scripts/bootstrap.sh` — **create**: Writes and verifies the root manifest, the fourteen package manifests, and the generated slice service manifest. Nupp requires the file name nupp.lua for a manifest, and the component-design validator rejects a path with the suffix .lua for a Nupp implementation, so these manifests are defined by this script's symbols and are not listed as separate files.
- `scripts/test-bootstrap.sh` — **create**: Shell test for scripts/bootstrap.sh that runs the script in a temporary copy of the repository skeleton and checks the manifests it writes.

#### Symbols and signatures
- Normative source designs: `design-foundation`. Their accepted records above define complete signatures and behavior.
- `compiler pin record`
- `nupp wrapper`
- `pkg.sh`
- `check-all.sh`
- `test-wrapper.sh`
- `ignore rules`
- `root manifest`
- `smithy.model manifest`
- `smithy.schema manifest`
- `smithy.http manifest`
- `smithy.codec manifest`
- `smithy.binding manifest`
- `smithy.endpoints manifest`
- `smithy.client manifest`
- `smithy.dynamic manifest`
- `smithy.transport manifest`
- `smithy.aws manifest`
- `smithy.codegen manifest`
- `smithy.endpointcompiler manifest`
- `smithy.compat manifest`
- `smithy.conformance manifest`
- `example.slice manifest`
- `bootstrap.sh`
- `test-bootstrap.sh`

#### Algorithms
1. Create nupp.pin.json at the repository root with the pinned Nupp core-dev commit 343b2c5fe2f2deae80253d1e559c3a8e2a4f9e1f; bin/nupp reads it and refuses any compiler whose git rev-parse HEAD under NUPP_HOME differs, naming both commits.
2. Create scripts/bootstrap.sh so it writes the root nupp.lua, one nupp.lua per package under packages/, and services/slice/nupp.lua. Nupp resolves source and test imports only from the project root and its include roots (core-dev 343b2c5f src/nupp/compiler/project/env.nupp projectRoots), and the manifest has no test-only include key, so bootstrap.sh keeps two lists per package and writes include as src, then the source roots, then the test roots, with build.outDir set to build.
3. Source roots are the src roots of the transitive architecture dependencies in dependency order, plus ../smithy-endpoints/src for smithy-codec and smithy-binding, because design-pipeline's ClientProtocol and HttpBindingFactory signatures take an Endpoint: smithy-model, smithy-http, and smithy-compat have none; smithy-schema has ../smithy-model/src; smithy-transport has ../smithy-http/src; smithy-endpoints has ../smithy-model/src, ../smithy-schema/src, ../smithy-http/src; smithy-codec has those three and ../smithy-endpoints/src; smithy-binding has those four and ../smithy-codec/src; smithy-client has ../smithy-model/src, ../smithy-schema/src, ../smithy-http/src, ../smithy-endpoints/src, ../smithy-codec/src; smithy-dynamic has the smithy-client roots and ../smithy-client/src; smithy-endpoint-compiler has ../smithy-model/src, ../smithy-schema/src, ../smithy-http/src, ../smithy-endpoints/src; smithy-aws has the smithy-client roots, ../smithy-binding/src, ../smithy-client/src; smithy-codegen has ../smithy-model/src, ../smithy-schema/src, ../smithy-http/src, ../smithy-endpoints/src, ../smithy-endpoint-compiler/src.
4. Test roots reach only what a package's own suites import, and each is listed only once its directory exists by that package's first build: smithy-aws has ../smithy-transport/src and ../smithy-transport/tests/helpers for networktest's NuppHttpTransport and LoopbackPeer; smithy-codegen has ../smithy-codec/src, ../smithy-binding/src, ../smithy-client/src, ../smithy-aws/src so goldentest can check the generated slice. smithy-dynamic has ../smithy-client/tests/helpers so dynamicclienttest can use ScriptedTransport; smithy-client and smithy-transport have their own tests/helpers, so each shared helper derives one bare module name, scriptedtransport or loopback, in every project that reaches it. t14 adds the smithy-endpoints test root and t17 adds the smithy-schema, smithy-binding, and smithy-dynamic test roots, when their targets exist.
5. Write services/slice/nupp.lua with include set to build/generated/slice followed by ../../packages/NAME/src for smithy-model, smithy-schema, smithy-http, smithy-codec, smithy-binding, smithy-endpoints, smithy-client, smithy-aws, and smithy-dynamic (sliceclienttest compares against DynamicClient), then the test root ../../packages/smithy-client/tests/helpers, and with build.outDir set to build/out, as design-foundation specifies, so the committed generated tree is never under outDir and nupp clean never deletes it. Include roots are the linkage for this milestone; no rock or rockspec is used, because nothing is packaged or published. --verify reports drift and --force restores. The manifests are written by this script and are not plan files, because the guide refuses the .lua suffix for a Nupp implementation.
6. Create scripts/pkg.sh, which runs bin/nupp inside packages/NAME, and scripts/check-all.sh, which runs check and test for every package in dependency order and skips a package whose src directory does not exist yet, so the script works from this task onward.
7. Create scripts/test-wrapper.sh and scripts/test-bootstrap.sh as POSIX shell tests of the wrapper and bootstrap; writesEveryManifest asserts every source and test root list above, including the smithy-dynamic and slice roots, and the slice outDir build/out. Create .gitignore with the anchored rules /packages/*/build/, /services/slice/build/out/, and /.rocks/, plus /build/ for the bench records that the config and dynamic bench commands write at the repository root, so services/slice/build/generated stays tracked.
8. This task only creates the harness. The first package build in t02 confirms the stage-zero rule (U-stage0-rule), and the first sibling import in t05 confirms the include-root linkage.

#### Lifecycle and failure
- Generated boundary: Every nupp.lua manifest is generated by scripts/bootstrap.sh and checked for drift by --verify; no task edits a manifest by hand.
- Rollback: Revert this task's commit; the repository returns to its single empty commit.
- Rollback: Re-run sh scripts/bootstrap.sh --verify and the previous task's commands to confirm the tree is back at the prior green state.

#### Integration
- Starts from destination commit `331c337cbec4fb1c4e081223c982bb569c7ca772`.
- Exchanged types and package boundaries are those in the accepted `design-foundation` records.

#### Tests
- `scripts/test-wrapper.sh::refusesDifferentCompilerCommit`
- `scripts/test-wrapper.sh::refusesUnsetOrInvalidCompilerHome`
- `scripts/test-wrapper.sh::passesThroughUnguardedSubcommands`
- `scripts/test-bootstrap.sh::writesEveryManifest`
- `scripts/test-bootstrap.sh::verifyDetectsDriftAndForceRestores`

#### Commands
- `sh scripts/test-wrapper.sh`
- `sh scripts/test-bootstrap.sh`
- `sh scripts/bootstrap.sh`
- `sh scripts/bootstrap.sh --verify`

#### Decisions implemented
- Architecture decisions: `A12`.
- Reference mappings: none added by this phase.
- Schema extensions: none added by this phase.
- Endpoint roles: none added by this phase.
- Runtime roles: none added by this phase.
- Major component contracts: `packaging-distribution`.
### D2: t02-model-loader-core

#### Files
- `packages/smithy-model/src/smithy/model/init.nupp` — **create**: Public module of smithy.model. It re-exports the only exported types and the loader entry point, so a package imports smithy.model and never a file below it.
- `packages/smithy-model/src/smithy/model/shapeid.nupp` — **create**: Absolute shape identifier, the key of every shape and member in the model and the identity that generated schemas and runtime schemas intern by.
- `packages/smithy-model/src/smithy/model/shape.nupp` — **create**: Shape, member, kind, and trait types: the node types of the interned model graph that the generator, the schema builder, and the dynamic client consume.
- `packages/smithy-model/src/smithy/model/errors.nupp` — **create**: Named failure type for model loading, so every rejected input produces a distinct kind, the file, and the JSON pointer, and tests assert kinds instead of message text.
- `packages/smithy-model/src/smithy/model/limits.nupp` — **create**: Resource limits applied to untrusted AST input, with defaults that bound memory before parsing and after parsing.
- `packages/smithy-model/src/smithy/model/source.nupp` — **create**: Declared inputs and options of one load call: each source has a label, a path or an in-memory document, and the options select the service and set limits.
- `packages/smithy-model/src/smithy/model/model.nupp` — **create**: The immutable Model, its provenance, and the digest type, which together are the loader's whole output and what generated artifacts cite.
- `packages/smithy-model/src/smithy/model/prelude.nupp` — **create**: The Smithy prelude shapes, from smithy.api#String through smithy.api#Unit, built once per load so a single identity per Model exists for each.
- `packages/smithy-model/src/smithy/model/loader.nupp` — **create**: The loader entry point. It reads each declared source once, enforces limits, decodes through serde.json, and runs the two passes and the service closure to build one immutable Model.
- `packages/smithy-model/src/smithy/model/resolve.nupp` — **create**: Pass two of the loader: member target resolution, mixin expansion, and apply statements, kept apart from pass one so each pass is tested on its own.
- `packages/smithy-model/src/smithy/model/closure.nupp` — **create**: Service closure computation: the breadth-first set of operations, resources, and error shapes reachable from the selected service.
- `packages/smithy-model/tests/shapeidtest.nupp` — **create**: ShapeId and error tests for smithy.model, run by nupp test in packages/smithy-model.
- `packages/smithy-model/tests/loadertest.nupp` — **create**: ModelLoader load tests for smithy.model, run by nupp test in packages/smithy-model.
- `packages/smithy-model/tests/malformedtest.nupp` — **create**: Malformed and hostile input tests for smithy.model, run by nupp test in packages/smithy-model.
- `packages/smithy-model/tests/determinismtest.nupp` — **create**: Deterministic load tests for smithy.model, run by nupp test in packages/smithy-model.
- `packages/smithy-model/tests/helpers/golden.nupp` — **create**: Shared test helper that renders a Model as the golden listing text and reads fixture files, kept under helpers/ so the runner does not discover it as a suite.
- `packages/smithy-model/tests/fixtures/valid/slice.json` — **create**: Smithy 2.0 JSON AST of the bounded slice service example.slice, with one restJson1 operation that uses a label, a query parameter, a header, and a JSON body member. It is the model that the first-increment exit criterion loads.
- `packages/smithy-model/tests/fixtures/valid/features.json` — **create**: AST that exercises recursion, mixins, apply statements, metadata, and enum and intEnum member lists, which the serde bench fixture skips.
- `packages/smithy-model/tests/fixtures/malformed/cases.json` — **create**: Table of malformed AST documents with the expected LoadErrorKind, label, and pointer for each, one case per kind that a document can trigger.
- `packages/smithy-model/tests/fixtures/malformed/sensitive.json` — **create**: AST that carries a sensitive trait value in a position that fails to resolve, so the redaction test can prove the value never reaches a LoadError.
- `packages/smithy-model/tests/golden/slice.shapes.txt` — **create**: Golden shape listing of the slice model and prelude, reviewed with any model or loader change.
- `packages/smithy-model/tests/golden/features.shapes.txt` — **create**: Golden shape listing of the features model.
- `packages/smithy-model/bench/load.bench.nupp` — **create**: nupp bench program that measures load time and allocation per shape for the slice model and the prelude, which records the first baseline that the performance gate compares against.
- `packages/smithy-model/bench/baseline.json` — **generate**: Committed loader benchmark baseline that later nupp bench runs compare against with --baseline and --margin 10, so a later commit or CI run uses the same record.

#### Symbols and signatures
- Normative source designs: `design-foundation`. Their accepted records above define complete signatures and behavior.
- `smithy.model exports`
- `ShapeId`
- `ShapeId.parse`
- `ShapeIdError`
- `ShapeKind`
- `TraitMap`
- `Member`
- `Shape`
- `LoadErrorKind`
- `LoadError`
- `LoadLimits`
- `ModelSource`
- `LoadOptions`
- `InputDigest`
- `ModelProvenance`
- `Model`
- `Prelude.shapes`
- `ModelLoader.load`
- `ModelLoader.version`
- `Resolver.run`
- `ServiceClosure.compute`
- `parsesNamespaceNameAndMember`
- `rejectsMalformedIds`
- `loadsSliceAndPreludeToGoldenListing`
- `resolvesRecursionMixinsApplyAndEnums`
- `recordsProvenance`
- `returnsServiceClosureInBreadthFirstOrder`
- `everyMalformedCaseReturnsItsNamedKind`
- `boundsSizeDepthAndShapeCount`
- `refusesUndeclaredPathsAndRedactsTraits`
- `cancelledLoadReturnsCancelledAndWritesNothing`
- `sameInputsLoadEqualModels`
- `parallelLoadsShareNoState`
- `Golden.render`
- `Golden.read`
- `example.slice#Slice`
- `example.features#Tree`
- `malformed case table`
- `sensitive trait fixture`
- `slice golden listing`
- `features golden listing`
- `loadSliceModel`
- `loader bench baseline`

#### Algorithms
1. Implement ShapeId, ShapeKind, TraitMap, Member, Shape, LoadError, LoadLimits, ModelSource, LoadOptions, InputDigest, ModelProvenance, and Model once each in the files this task names; later tasks extend these files and never define a second Model, ModelSource, LoadOptions, InputDigest, or ModelProvenance.
2. Implement ModelLoader.load as the two-pass loader (intern, then Resolver.run) over declared paths only, with LoadLimits defaults of 4 MiB, depth 64 checked by a byte pre-scan, and 100000 shapes, returning a named LoadErrorKind for every malformed case and redacting @sensitive trait values from errors.
3. Implement Prelude.shapes and ServiceClosure.compute in breadth-first order, and keep loads free of shared mutable state so parallel loads are independent.
4. This is the first package build with the pinned compiler; record in the task result whether the stage-zero rule restricted the package, which resolves U-stage0-rule.

#### Lifecycle and failure
- Generated boundary: packages/smithy-model/bench/baseline.json is written by nupp bench --accept on its first run and compared with --margin 10 afterward.
- Rollback: Revert this task's commit; packages/smithy-model is removed and only the root harness remains.
- Rollback: Re-run sh scripts/bootstrap.sh --verify and the previous task's commands to confirm the tree is back at the prior green state.

#### Integration
- Depends on merged phase `t01-repository-foundation`.
- Exchanged types and package boundaries are those in the accepted `design-foundation` records.

#### Tests
- `packages/smithy-model/tests/shapeidtest.nupp::parsesNamespaceNameAndMember`
- `packages/smithy-model/tests/shapeidtest.nupp::rejectsMalformedIds`
- `packages/smithy-model/tests/loadertest.nupp::loadsSliceAndPreludeToGoldenListing`
- `packages/smithy-model/tests/loadertest.nupp::resolvesRecursionMixinsApplyAndEnums`
- `packages/smithy-model/tests/loadertest.nupp::recordsProvenance`
- `packages/smithy-model/tests/loadertest.nupp::returnsServiceClosureInBreadthFirstOrder`
- `packages/smithy-model/tests/malformedtest.nupp::everyMalformedCaseReturnsItsNamedKind`
- `packages/smithy-model/tests/malformedtest.nupp::boundsSizeDepthAndShapeCount`
- `packages/smithy-model/tests/malformedtest.nupp::refusesUndeclaredPathsAndRedactsTraits`
- `packages/smithy-model/tests/malformedtest.nupp::cancelledLoadReturnsCancelledAndWritesNothing`
- `packages/smithy-model/tests/determinismtest.nupp::sameInputsLoadEqualModels`
- `packages/smithy-model/tests/determinismtest.nupp::parallelLoadsShareNoState`
- `packages/smithy-model/bench/load.bench.nupp::loadSliceModel`

#### Commands
- `sh scripts/pkg.sh smithy-model check`
- `sh scripts/pkg.sh smithy-model test`
- `sh -c 'cd packages/smithy-model && ../../bin/nupp bench --file bench/load.bench.nupp --pilot && if [ -f bench/baseline.json ]; then ../../bin/nupp bench --file bench/load.bench.nupp --forks 10 --baseline bench/baseline.json --margin 10; else ../../bin/nupp bench --file bench/load.bench.nupp --forks 10 --baseline bench/baseline.json --accept; fi'`

#### Decisions implemented
- Architecture decisions: `A2`.
- Reference mappings: `R1`.
- Schema extensions: none added by this phase.
- Endpoint roles: none added by this phase.
- Runtime roles: none added by this phase.
- Major component contracts: `model-ingestion`.
### D3: t03-compatibility-guard

#### Files
- `packages/smithy-compat/src/smithy/compat/init.nupp` — **create**: Public module of smithy.compat that re-exports the guard functions the build tooling and the conformance harness call.
- `packages/smithy-compat/src/smithy/compat/pin.nupp` — **create**: Compiler pin check: loads the pin record and compares the active compiler identity with it.
- `packages/smithy-compat/src/smithy/compat/formats.nupp` — **create**: Versioned-format check: every document the SDK writes carries an integer formatVersion, and every reader verifies it through this one function.
- `packages/smithy-compat/src/smithy/compat/surface.nupp` — **create**: Public surface snapshot: captures a package's exports as a sorted list of names and signatures and compares two snapshots.
- `packages/smithy-compat/src/smithy/compat/boundaries.nupp` — **create**: Import-boundary check: reads each package's module imports and fails on a forbidden package edge, the only enforcement of dependency direction because all packages share the smithy module root.
- `packages/smithy-compat/src/smithy/compat/main.nupp` — **create**: Command entry run by nupp run: the pin check that bin/nupp calls before every guarded subcommand, and the surface and boundary subcommands used by check-all.sh.
- `packages/smithy-compat/surface.json` — **generate**: Committed public surface snapshot of smithy.compat.
- `packages/smithy-compat/tests/pintest.nupp` — **create**: Compiler pin tests for smithy.compat, run by nupp test in packages/smithy-compat.
- `packages/smithy-compat/tests/formattest.nupp` — **create**: Format version tests for smithy.compat, run by nupp test in packages/smithy-compat.
- `packages/smithy-compat/tests/surfacetest.nupp` — **create**: Surface snapshot tests for smithy.compat, run by nupp test in packages/smithy-compat.
- `packages/smithy-compat/tests/boundarytest.nupp` — **create**: Import boundary tests for smithy.compat, run by nupp test in packages/smithy-compat.
- `packages/smithy-compat/tests/fixtures/pin/valid.json` — **create**: Valid pin record used by the pin tests, with a stub commit that differs from the real pin so tests never depend on the installed compiler.
- `packages/smithy-model/surface.json` — **generate**: Committed public surface snapshot of smithy.model, written by smithy.compat main surface --update and compared by the surface check on every build.

#### Symbols and signatures
- Normative source designs: `design-foundation`. Their accepted records above define complete signatures and behavior.
- `smithy.compat exports`
- `CompilerIdentity`
- `PinMismatch`
- `PinFileError`
- `CompilerPin.check`
- `CompilerPin.load`
- `FormatVersionError`
- `FormatVersionCheck.verify`
- `Snapshot`
- `SurfaceChange`
- `SurfaceSnapshot.capture`
- `SurfaceSnapshot.compare`
- `BoundaryRule`
- `BoundaryViolation`
- `ImportBoundaryCheck.check`
- `smithy.compat main`
- `smithy.compat surface snapshot`
- `acceptsTheExactPinnedCommit`
- `reportsBothCommitsOnMismatch`
- `refusesUnusablePinInputs`
- `acceptsSupportedVersion`
- `refusesUnknownAbsentAndMalformedVersions`
- `reportsAddedRemovedAndChangedExports`
- `equalSurfacesSerializeToEqualBytes`
- `flagsForbiddenEdgesAndInternalImports`
- `acceptsTheDefaultRulesOverTheRepository`
- `valid pin fixture`
- `smithy.model surface snapshot`

#### Algorithms
1. Implement CompilerPin.load and CompilerPin.check against nupp.pin.json, FormatVersionCheck.verify, SurfaceSnapshot.capture and compare over AST output, and ImportBoundaryCheck.check with the architecture's forbidden edges as the default rules.
2. Implement smithy.compat main with the surface and boundaries subcommands taking --root, run from its own project through scripts/pkg.sh.
3. Generate packages/smithy-model/surface.json and packages/smithy-compat/surface.json with the surface subcommand and commit them as the first promised-surface snapshots.

#### Lifecycle and failure
- Generated boundary: Every surface.json is generated by the smithy.compat surface subcommand and never edited by hand.
- Rollback: Revert this task's commit; packages/smithy-compat and the smithy.model surface snapshot are removed.
- Rollback: Re-run sh scripts/bootstrap.sh --verify and the previous task's commands to confirm the tree is back at the prior green state.

#### Integration
- Depends on merged phase `t02-model-loader-core`.
- Exchanged types and package boundaries are those in the accepted `design-foundation` records.

#### Tests
- `packages/smithy-compat/tests/pintest.nupp::acceptsTheExactPinnedCommit`
- `packages/smithy-compat/tests/pintest.nupp::reportsBothCommitsOnMismatch`
- `packages/smithy-compat/tests/pintest.nupp::refusesUnusablePinInputs`
- `packages/smithy-compat/tests/formattest.nupp::acceptsSupportedVersion`
- `packages/smithy-compat/tests/formattest.nupp::refusesUnknownAbsentAndMalformedVersions`
- `packages/smithy-compat/tests/surfacetest.nupp::reportsAddedRemovedAndChangedExports`
- `packages/smithy-compat/tests/surfacetest.nupp::equalSurfacesSerializeToEqualBytes`
- `packages/smithy-compat/tests/boundarytest.nupp::flagsForbiddenEdgesAndInternalImports`
- `packages/smithy-compat/tests/boundarytest.nupp::acceptsTheDefaultRulesOverTheRepository`

#### Commands
- `sh scripts/pkg.sh smithy-compat check`
- `sh scripts/pkg.sh smithy-compat test`
- `sh scripts/pkg.sh smithy-compat run src/smithy/compat/main.nupp boundaries --root ../..`
- `sh scripts/pkg.sh smithy-compat run src/smithy/compat/main.nupp surface --root ../..`

#### Decisions implemented
- Architecture decisions: `A4`, `A12`.
- Reference mappings: none added by this phase.
- Schema extensions: none added by this phase.
- Endpoint roles: none added by this phase.
- Runtime roles: none added by this phase.
- Major component contracts: `compatibility-migration`.
### D4: t04-model-ast-and-slice

#### Files
- `services/slice/model/slice.json` — **create**: The bounded slice service model (U-slice default) as a Smithy 2.0 JSON AST, the only input the generator reads for example.slice.
- `packages/smithy-model/src/smithy/model/ast.nupp` — **create**: Read one declared AST file into a bounded document tree.
- `packages/smithy-model/src/smithy/model/loader.nupp` — **modify**: Implement the two-pass loader with mixins, apply statements, metadata, and enum member lists.
- `packages/smithy-model/src/smithy/model/prelude.nupp` — **modify**: Provide the Smithy prelude shapes with one identity per Model.
- `packages/smithy-model/src/smithy/model/closure.nupp` — **modify**: Select one service and compute its closure of operations, resources, and error shapes.
- `packages/smithy-model/src/smithy/model/init.nupp` — **modify**: Declare module smithy.model and export the only public types of the model loader.
- `packages/smithy-model/tests/shapeidtest.nupp` — **modify**: Test absolute shape ID validation.
- `packages/smithy-model/tests/loadertest.nupp` — **modify**: Test loading the slice model, the prelude, and a model with recursion, mixins, apply, and enum members.
- `packages/smithy-model/tests/malformedtest.nupp` — **modify**: Test every rejected input path.
- `packages/smithy-model/tests/closuretest.nupp` — **create**: Test service selection and closure termination.
- `packages/smithy-model/tests/fixtures/recursive-mixin.json` — **create**: Smithy 2.0 JSON AST fixture with a recursive structure, a mixin, an apply statement, enum and intEnum members, and metadata.
- `packages/smithy-model/bench/load.bench.nupp` — **modify**: Benchmark loader time and allocation per shape.

#### Symbols and signatures
- Normative source designs: `design-models`, `design-compatibility`. Their accepted records above define complete signatures and behavior.
- `example.slice#Slice`
- `AstReader`
- `AstReader.read`
- `ModelLoader`
- `ModelLoader.load`
- `internPass`
- `resolvePass`
- `Prelude`
- `Prelude.shapes`
- `ServiceClosure`
- `ServiceClosure.compute`
- `ShapeId.parse`

#### Algorithms
1. Create services/slice/model/slice.json as the canonical example.slice#Slice JSON AST: one restJson1 operation with a label, a query parameter, a header, a JSON body member, and the SigV4 auth trait (the U-slice default); packages/smithy-model/tests/fixtures/valid/slice.json stays a byte-identical copy.
2. Move JSON AST reading out of loader.nupp into AstReader.read and express ModelLoader.load as internPass then resolvePass, keeping Model, ModelSource, LoadOptions, InputDigest, and ModelProvenance where t02 defined them; do not create provenance.nupp or options.nupp.
3. Add the design-models cases to the existing smithy-model test files and add closuretest.nupp, so both designs' cases run in one suite.

#### Lifecycle and failure
- Rollback: Revert this task's commit; the loader returns to the t02 reader and the slice model is removed.
- Rollback: Re-run sh scripts/bootstrap.sh --verify and the previous task's commands to confirm the tree is back at the prior green state.

#### Integration
- Depends on merged phase `t03-compatibility-guard`.
- Exchanged types and package boundaries are those in the accepted `design-models`, `design-compatibility` records.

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
- `sh scripts/pkg.sh smithy-model check`
- `sh scripts/pkg.sh smithy-model test`

#### Decisions implemented
- Architecture decisions: `A2`.
- Reference mappings: `R1`.
- Schema extensions: none added by this phase.
- Endpoint roles: none added by this phase.
- Runtime roles: none added by this phase.
- Major component contracts: `model-ingestion`.
### D5: t05b-runtime-schemas-values

#### Files
- `packages/smithy-schema/src/smithy/schema/init.nupp` — **create**: Declare module smithy.schema and export its public surface.
- `packages/smithy-schema/src/smithy/schema/schema.nupp` — **create**: Define the Schema interface and MemberSchema satisfied structurally by loaded and generated schemas.
- `packages/smithy-schema/src/smithy/schema/shapes.nupp` — **create**: Define the private concrete schema records for each shape family.
- `packages/smithy-schema/src/smithy/schema/operation.nupp` — **create**: Define OperationSchema, resolved once at registry construction.
- `packages/smithy-schema/src/smithy/schema/registry.nupp` — **create**: Build interned schema registries from descriptors, from a Model or from generated literals.
- `packages/smithy-schema/src/smithy/schema/traits.nupp` — **create**: Define TraitKey<T>, the predefined runtime trait keys, and the decode-once lookup behind Schema:getTrait; every other trait stays a Document.
- `packages/smithy-schema/src/smithy/schema/extension.nupp` — **create**: Implement typed schema extensions with write-once slots and the lookup function that Schema's default extension method calls.
- `packages/smithy-schema/src/smithy/schema/value.nupp` — **create**: Construct and validate schema-backed values and redact sensitive members.
- `packages/smithy-schema/src/smithy/schema/document.nupp` — **create**: Define Smithy-Java's Document interface, one implementation per kind, and its constructors; each Document holds its Schema directly.
- `packages/smithy-schema/src/smithy/schema/serialization.nupp` — **create**: Define Smithy-Java's serializer stack: ShapeSerializer, MapSerializer, ShapeDeserializer and its member consumers, SerializableShape, SerializableStruct and ShapeBuilder.
- `packages/smithy-schema/src/smithy/schema/typeregistry.nupp` — **create**: Map shape IDs to generated ShapeBuilder factories per client instance, with compose and Document deserialization as in Smithy-Java; no registry is global.
- `packages/smithy-schema/tests/identitytest.nupp` — **create**: Test interning, recursion, and member-index stability.
- `packages/smithy-schema/tests/registrytest.nupp` — **create**: Test registry construction failures and traits.
- `packages/smithy-schema/tests/extensiontest.nupp` — **create**: Test extension slots, including concurrent first use.
- `packages/smithy-schema/tests/valuetest.nupp` — **create**: Test value construction, validation, and unknown variants.
- `packages/smithy-schema/tests/redactiontest.nupp` — **create**: Test that sensitive members never reach string output.
- `packages/smithy-schema/tests/documenttest.nupp` — **create**: Test Documents holding their Schema, accessors, discriminator, and asShape.
- `packages/smithy-schema/tests/typeregistrytest.nupp` — **create**: Test per-instance TypeRegistry construction, compose, and Document deserialization.
- `packages/smithy-schema/bench/registry.bench.nupp` — **create**: Benchmark registry build, lookup, and first extension computation.

#### Symbols and signatures
- Normative source designs: `design-models`. Their accepted records above define complete signatures and behavior.
- `smithy.schema exports`
- `Schema`
- `Schema:extension`
- `MemberSchema`
- `SimpleSchema`
- `StructSchema`
- `UnionSchema`
- `ListSchema`
- `MapSchema`
- `EnumSchema`
- `UnitSchema`
- `OperationSchema`
- `MemberDescriptor`
- `SchemaDescriptor`
- `SchemaRegistry`
- `SchemaRegistry.build`
- `SchemaRegistry.fromModel`
- `RegistryError`
- `OperationDescriptor`
- `TraitKey<T>`
- `TraitKeys`
- `Schema:getTrait`
- `SchemaExtensionProvider<T>`
- `SchemaExtensionKey<T>`
- `ExtensionSlot`
- `lookup`
- `ValidationError`
- `Value`
- `Value.validate`
- `Value.construct`
- `Value.withCopy`
- `ValueLimits`
- `Value.redact`
- `Document`
- `Documents`
- `Documents.of`
- `Documents.ofStruct`
- `Documents.ofShape`
- `Documents.deserializer`
- `StructDocument`
- `ListDocument`
- `MapDocument`
- `ScalarDocument`
- `ShapeSerializer`
- `MapSerializer`
- `ShapeDeserializer`
- `StructMemberConsumer<S>`
- `ListMemberConsumer<S>`
- `MapMemberConsumer<S>`
- `SerializableShape`
- `SerializableStruct`
- `ShapeBuilder<T>`
- `TypeRegistry`
- `TypeRegistryBuilder`
- `sameIdSameInstance`
- `recursiveReferenceIdentity`
- `memberIndexStableAcrossRuns`
- `buildsFromModel`
- `rejectsDuplicateUnknownAndUnsupported`
- `traitFallbackToTarget`
- `publishesOneValueUnderConcurrency`
- `providerErrorLeavesSlotEmpty`
- `validatesRequiredDefaultConstraintSparseNull`
- `preservesUnknownVariantAndOpenEnum`
- `withCopyRevalidates`
- `sensitiveMembersRedacted`
- `documentHoldsSchemaAndAccessors`
- `asShapeBuildsGeneratedRecord`
- `perInstanceRegistriesShareNothing`
- `composeAsksFirstThenSecond`
- `registryBuild`

#### Algorithms
1. Implement Schema, MemberSchema, the shape schemas, OperationSchema, SchemaRegistry.build and SchemaRegistry.fromModel with interned identity per ShapeId, and TraitKey, TraitKeys and Schema:getTrait with decode-once trait fallback to the target shape.
2. Implement SchemaExtensionKey, SchemaExtensionProvider, and ExtensionSlot so Schema:extension derives each extension at most once per schema and publishes with one atomic compare-and-set; confirm that call at compiler 343b2c5f before writing the slot, and leave the slot empty when a provider fails.
3. Implement Value.validate, Value.construct, Value.withCopy and Value.redact over Documents; the serializer stack (ShapeSerializer, ShapeDeserializer, SerializableShape, SerializableStruct, ShapeBuilder); Document with one implementation per kind holding its Schema; and the per-instance TypeRegistry with builder, putType, createBuilder, deserialize and compose. No registry or weak table maps values to schemas, and no serde document, access or binding module is imported.
4. Add no serde metadata cache outside Schema:extension.
5. smithy.schema is the first package that imports a sibling (smithy.model); sh scripts/pkg.sh smithy-schema check proves the include-root linkage from t01, and the task result records that it resolved.

#### Lifecycle and failure
- Rollback: Revert this task's commit; packages/smithy-schema is removed; smithy.model is unchanged.
- Rollback: Re-run sh scripts/bootstrap.sh --verify and the previous task's commands to confirm the tree is back at the prior green state.

#### Integration
- Depends on merged phase `t04-model-ast-and-slice`.
- Exchanged types and package boundaries are those in the accepted `design-models` records.

#### Tests
- `packages/smithy-schema/tests/identitytest.nupp::sameIdSameInstance`
- `packages/smithy-schema/tests/identitytest.nupp::recursiveReferenceIdentity`
- `packages/smithy-schema/tests/identitytest.nupp::memberIndexStableAcrossRuns`
- `packages/smithy-schema/tests/registrytest.nupp::buildsFromModel`
- `packages/smithy-schema/tests/registrytest.nupp::rejectsDuplicateUnknownAndUnsupported`
- `packages/smithy-schema/tests/registrytest.nupp::traitFallbackToTarget`
- `packages/smithy-schema/tests/extensiontest.nupp::publishesOneValueUnderConcurrency`
- `packages/smithy-schema/tests/extensiontest.nupp::providerErrorLeavesSlotEmpty`
- `packages/smithy-schema/tests/valuetest.nupp::validatesRequiredDefaultConstraintSparseNull`
- `packages/smithy-schema/tests/valuetest.nupp::preservesUnknownVariantAndOpenEnum`
- `packages/smithy-schema/tests/valuetest.nupp::withCopyRevalidates`
- `packages/smithy-schema/tests/redactiontest.nupp::sensitiveMembersRedacted`
- `packages/smithy-schema/tests/documenttest.nupp::documentHoldsSchemaAndAccessors`
- `packages/smithy-schema/tests/documenttest.nupp::asShapeBuildsGeneratedRecord`
- `packages/smithy-schema/tests/typeregistrytest.nupp::perInstanceRegistriesShareNothing`
- `packages/smithy-schema/tests/typeregistrytest.nupp::composeAsksFirstThenSecond`

#### Commands
- `sh scripts/pkg.sh smithy-schema check`
- `sh scripts/pkg.sh smithy-schema test`
- `sh scripts/pkg.sh smithy-schema bench --file bench/registry.bench.nupp --forks 12 --json`

#### Decisions implemented
- Architecture decisions: `A1`, `A8`.
- Reference mappings: `R1`.
- Schema extensions: none added by this phase.
- Endpoint roles: none added by this phase.
- Runtime roles: none added by this phase.
- Major component contracts: `runtime-schemas`, `runtime-values`.
### D6: t06b-http-primitives

#### Files
- `packages/smithy-http/src/smithy/http/init.nupp` — **create**: Public module of smithy.http. It re-exports the message, body, transfer, transport-contract, checksum, and event-stream exclusion types, so other packages import smithy.http and never a file below it.
- `packages/smithy-http/src/smithy/http/headers.nupp` — **create**: Ordered, case-insensitive, multi-value header map with token and value validation and sensitive-name redaction.
- `packages/smithy-http/src/smithy/http/body.nupp` — **create**: Body kinds with explicit replayability, exact length, single-reader rule, and exactly-once close.
- `packages/smithy-http/src/smithy/http/request.nupp` — **create**: Immutable request value and the one mutable builder used by binding wrappers and signers.
- `packages/smithy-http/src/smithy/http/response.nupp` — **create**: Response value whose body is an affine owner, and the disposal rule for every path.
- `packages/smithy-http/src/smithy/http/transfer.nupp` — **create**: The transfer-state record that tells retry whether a body was sent and can be replayed.
- `packages/smithy-http/src/smithy/http/transport.nupp` — **create**: The HttpTransport contract with its options and error types. They live in smithy.http so the contract has no dependency on smithy.transport, which re-exports them.
- `packages/smithy-http/src/smithy/http/checksum.nupp` — **create**: Request and response checksums over bytes.checksum and bytes.digest, applied as headers for operations that require them.
- `packages/smithy-http/src/smithy/http/eventstream.nupp` — **create**: The named error for the event-stream exclusion of the first milestone.
- `packages/smithy-http/src/smithy/http/testing/memory.nupp` — **create**: Scripted in-memory HttpTransport used by pipeline, protocol, and conformance tests in place of the network.
- `packages/smithy-http/tests/headerstest.nupp` — **create**: Header validation, case, repetition, and redaction tests for smithy.http.
- `packages/smithy-http/tests/bodytest.nupp` — **create**: Body replayability, single-reader, and close tests for smithy.http.
- `packages/smithy-http/tests/checksumtest.nupp` — **create**: Checksum vector and comparison tests for smithy.http.
- `packages/smithy-http/tests/memorytest.nupp` — **create**: Tests of the scripted in-memory transport.

#### Symbols and signatures
- Normative source designs: `design-transport`. Their accepted records above define complete signatures and behavior.
- `smithy.http exports`
- `Headers`
- `Headers.of`
- `HeaderError`
- `HttpBody`
- `ByteBody`
- `StreamBody`
- `EmptyBody`
- `BodyError`
- `HttpRequest`
- `HttpRequestBuilder`
- `HttpResponse`
- `ResponseDisposal`
- `TransferState`
- `HttpTransport`
- `TransportOptions`
- `ProxySettings`
- `TransportErrorKind`
- `TransportError`
- `ChecksumAlgorithm`
- `ChecksumStream`
- `RequestChecksumPolicy`
- `EventStreamUnsupported`
- `InMemoryTransport`
- `ScriptedExchange`
- `rejectsInvalidNamesAndValues`
- `keepsRepeatedValuesInOrder`
- `redactsSensitiveHeaders`
- `byteBodyIsReplayable`
- `streamBodyIsSingleUse`
- `closeIsExactlyOnce`
- `matchesKnownVectors`
- `mismatchAndLengthFailClosed`
- `streamBodyRejectsRequestChecksum`
- `returnsScriptInOrderAndRecordsRequests`
- `tracksLiveResponses`

#### Algorithms
1. Implement Headers with validated names and values and ordered repeated values, HttpBody, ByteBody (replayable), StreamBody (single use), EmptyBody, HttpRequest, HttpRequestBuilder, HttpResponse, and ResponseDisposal closing exactly once.
2. Define HttpTransport, TransportOptions, ProxySettings, TransportErrorKind, and TransportError here so smithy.http never imports smithy.transport.
3. Implement ChecksumAlgorithm, ChecksumStream, and RequestChecksumPolicy failing closed on mismatch, EventStreamUnsupported as a named error, and InMemoryTransport with ScriptedExchange for the pipeline tests.

#### Lifecycle and failure
- Rollback: Revert this task's commit; packages/smithy-http is removed.
- Rollback: Re-run sh scripts/bootstrap.sh --verify and the previous task's commands to confirm the tree is back at the prior green state.

#### Integration
- Depends on merged phase `t05b-runtime-schemas-values`.
- Exchanged types and package boundaries are those in the accepted `design-transport` records.

#### Tests
- `packages/smithy-http/tests/headerstest.nupp::rejectsInvalidNamesAndValues`
- `packages/smithy-http/tests/headerstest.nupp::keepsRepeatedValuesInOrder`
- `packages/smithy-http/tests/headerstest.nupp::redactsSensitiveHeaders`
- `packages/smithy-http/tests/bodytest.nupp::byteBodyIsReplayable`
- `packages/smithy-http/tests/bodytest.nupp::streamBodyIsSingleUse`
- `packages/smithy-http/tests/bodytest.nupp::closeIsExactlyOnce`
- `packages/smithy-http/tests/checksumtest.nupp::matchesKnownVectors`
- `packages/smithy-http/tests/checksumtest.nupp::mismatchAndLengthFailClosed`
- `packages/smithy-http/tests/checksumtest.nupp::streamBodyRejectsRequestChecksum`
- `packages/smithy-http/tests/memorytest.nupp::returnsScriptInOrderAndRecordsRequests`
- `packages/smithy-http/tests/memorytest.nupp::tracksLiveResponses`

#### Commands
- `sh scripts/pkg.sh smithy-http check`
- `sh scripts/pkg.sh smithy-http test`

#### Decisions implemented
- Architecture decisions: `A5`.
- Reference mappings: `R5`.
- Schema extensions: none added by this phase.
- Endpoint roles: none added by this phase.
- Runtime roles: `transport-contract`, `streaming-lifecycle`.
- Major component contracts: `http-message-primitives`, `streaming-event-streams-checksums`.
### D7: t07b-endpoint-runtime

#### Files
- `packages/smithy-endpoints/src/smithy/endpoints/init.nupp` — **create**: Public module of smithy.endpoints, the endpoint runtime. It holds no compiler code and no provider names.
- `packages/smithy-endpoints/src/smithy/endpoints/endpoint.nupp` — **create**: The immutable endpoint result and the endpoint error.
- `packages/smithy-endpoints/src/smithy/endpoints/resolver.nupp` — **create**: The resolver contract and its parameter record.
- `packages/smithy-endpoints/src/smithy/endpoints/ruleset.nupp` — **create**: The parsed Smithy endpoint ruleset shared by the decision-tree resolver and the compiler. It lives in the runtime package so the runtime never imports the compiler.
- `packages/smithy-endpoints/src/smithy/endpoints/functions.nupp` — **create**: The explicit function table and the generic Smithy rules-engine functions.
- `packages/smithy-endpoints/src/smithy/endpoints/context.nupp` — **create**: Context-parameter filling from the five sources in precedence order.
- `packages/smithy-endpoints/src/smithy/endpoints/bytecode.nupp` — **create**: The versioned binary endpoint program, its opcodes, limits, and the validating decoder.
- `packages/smithy-endpoints/src/smithy/endpoints/evaluator.nupp` — **create**: The bounded stack evaluator over integer arrays.
- `packages/smithy-endpoints/src/smithy/endpoints/bytecoderesolver.nupp` — **create**: Resolver used by generated clients over compiled bytecode.
- `packages/smithy-endpoints/src/smithy/endpoints/tree.nupp` — **create**: Decision-tree resolver used by dynamic clients directly over the parsed ruleset.
- `packages/smithy-endpoints/src/smithy/endpoints/template.nupp` — **create**: Shared string-template expansion used by both resolvers.
- `packages/smithy-endpoints/tests/contexttest.nupp` — **create**: Context-parameter precedence and type tests.
- `packages/smithy-endpoints/tests/functionstest.nupp` — **create**: Generic function and function-table tests.
- `packages/smithy-endpoints/tests/fixtures/vectors/slice.json` — **create**: Endpoint ruleset and test vectors for example.slice, written by hand from the slice model's endpointTests trait.
- `packages/smithy-endpoints/tests/fixtures/vectors/standard.json` — **create**: Hand-written vectors for each generic function and rule kind, written from the Smithy rules-engine specification text.

#### Symbols and signatures
- Normative source designs: `design-transport`. Their accepted records above define complete signatures and behavior.
- `smithy.endpoints exports`
- `Endpoint`
- `EndpointError`
- `EndpointResolver`
- `EndpointResolverParams`
- `EndpointRuleSet`
- `EndpointParameter`
- `EndpointRule`
- `Condition`
- `RuleSetParser.parse`
- `FunctionTable`
- `EndpointFunction`
- `FunctionTable.standard`
- `EndpointContext`
- `ContextFiller.fill`
- `Bytecode`
- `Bytecode.decode`
- `BytecodeLimits`
- `Opcodes`
- `RegisterDef`
- `BytecodeEvaluator`
- `BytecodeEndpointResolver`
- `DecisionTreeEndpointResolver`
- `Template.expand`
- `fillsFromFiveSourcesInPrecedence`
- `rejectsMissingAndMistypedParameters`
- `standardFunctionsMatchSpecification`
- `tableRegistrationIsExplicit`
- `slice endpoint vectors`
- `standard endpoint vectors`

#### Algorithms
1. Implement Endpoint, EndpointError, EndpointResolver with resolveEndpoint, EndpointResolverParams, EndpointRuleSet with RuleSetParser.parse, FunctionTable.standard with explicit registration, ContextFiller.fill, and Template.expand.
2. Implement Bytecode.decode with BytecodeLimits and program validation before any execution, BytecodeEvaluator as a bounded register VM without pooling, BytecodeEndpointResolver over a decoded program, and DecisionTreeEndpointResolver as the direct rule-set fallback.
3. Keep the generic VM free of provider branches; provider functions arrive only through FunctionTable registration.
4. The vector, differential, and fuzz suites need compiled programs and are added in t14 after the compiler exists.

#### Lifecycle and failure
- Rollback: Revert this task's commit; packages/smithy-endpoints is removed.
- Rollback: Re-run sh scripts/bootstrap.sh --verify and the previous task's commands to confirm the tree is back at the prior green state.

#### Integration
- Depends on merged phase `t06b-http-primitives`.
- Exchanged types and package boundaries are those in the accepted `design-transport` records.

#### Tests
- `packages/smithy-endpoints/tests/contexttest.nupp::fillsFromFiveSourcesInPrecedence`
- `packages/smithy-endpoints/tests/contexttest.nupp::rejectsMissingAndMistypedParameters`
- `packages/smithy-endpoints/tests/functionstest.nupp::standardFunctionsMatchSpecification`
- `packages/smithy-endpoints/tests/functionstest.nupp::tableRegistrationIsExplicit`

#### Commands
- `sh scripts/pkg.sh smithy-endpoints check`
- `sh scripts/pkg.sh smithy-endpoints test`

#### Decisions implemented
- Architecture decisions: `A10`.
- Reference mappings: `R6`.
- Schema extensions: none added by this phase.
- Endpoint roles: `bytecode-program`, `vm-evaluator`, `resolver`, `dynamic-fallback`.
- Runtime roles: none added by this phase.
- Major component contracts: `endpoint-resolution`.

## Breaking changes from previous version

None. There is no legacy Smithy Nupp SDK. Public commitments introduced by
these pre-release phases are tracked as one-way doors and validated before a
preview release.

PRs: split

## Tasks

- [x] `smithy-nupp-rewrite-phase-t01-repository-foundation` Phase t01: Create the root build configuration, compiler pin, wrapper, and test harness
  - [x] `smithy-nupp-rewrite-t01-repository-foundation` Create the root build configuration, compiler pin, wrapper, and test harness (AR1, AR2, AR3, AR4, AR5, AR6, §D1)
    - Deliver every file and symbol in §D1 with the behavior and boundaries defined there.
    - Pass every test and command in §D1, plus the destination `Smithy Nupp` CI check.
    - bin/nupp refuses an unset or invalid NUPP_HOME and any compiler commit other than the pin, and passes unguarded subcommands through.
    - scripts/bootstrap.sh writes the root manifest, every package manifest, and the slice manifest, and --verify exits non-zero on drift.
    - Keep compiler commit `6fd533a0bd2ab333ea1b4122627714e64002135b`, the Nupp-only implementation boundary, and the accepted r2 compatibility policy.
    - Roll back only by the procedure in §D1, then rerun the preceding phase's commands.
    - Door: one-way: phase t01 adds reviewed SDK packages, public contracts, or generated surfaces that later phases consume.
- [x] `smithy-nupp-rewrite-phase-t02-model-loader-core` Phase t02: Build smithy.model core types and the bounded JSON AST loader
  - [x] `smithy-nupp-rewrite-t02-model-loader-core` Build smithy.model core types and the bounded JSON AST loader (AR1, AR2, AR3, AR4, AR5, AR6, §D2)
    - Deliver every file and symbol in §D2 with the behavior and boundaries defined there.
    - Pass every test and command in §D2, plus the destination `Smithy Nupp` CI check.
    - Every malformed fixture case returns its named LoadErrorKind, and the size, depth, and shape-count limits stop loading with a named error.
    - The slice and features fixtures load to their golden listings, and two loads of the same inputs are equal.
    - Keep compiler commit `6fd533a0bd2ab333ea1b4122627714e64002135b`, the Nupp-only implementation boundary, and the accepted r2 compatibility policy.
    - Roll back only by the procedure in §D2, then rerun the preceding phase's commands.
    - Door: one-way: phase t02 adds reviewed SDK packages, public contracts, or generated surfaces that later phases consume.
- [x] `smithy-nupp-rewrite-phase-t03-compatibility-guard` Phase t03: Build the smithy.compat pin, format, surface, and boundary guards
  - [x] `smithy-nupp-rewrite-t03-compatibility-guard` Build the smithy.compat pin, format, surface, and boundary guards (AR1, AR2, AR3, AR4, AR5, AR6, §D3)
    - Deliver every file and symbol in §D3 with the behavior and boundaries defined there.
    - Pass every test and command in §D3, plus the destination `Smithy Nupp` CI check.
    - CompilerPin.check accepts the exact pinned commit and reports both commits on a mismatch.
    - ImportBoundaryCheck accepts the default rules over the repository and flags forbidden edges and internal imports in its fixtures.
    - Keep compiler commit `6fd533a0bd2ab333ea1b4122627714e64002135b`, the Nupp-only implementation boundary, and the accepted r2 compatibility policy.
    - Roll back only by the procedure in §D3, then rerun the preceding phase's commands.
    - Door: one-way: phase t03 adds reviewed SDK packages, public contracts, or generated surfaces that later phases consume.
- [x] `smithy-nupp-rewrite-phase-t04-model-ast-and-slice` Phase t04: Add the AST reader, closure checks, and the canonical slice model
  - [x] `smithy-nupp-rewrite-t04-model-ast-and-slice` Add the AST reader, closure checks, and the canonical slice model (AR1, AR2, AR3, AR4, AR5, AR6, §D4)
    - Deliver every file and symbol in §D4 with the behavior and boundaries defined there.
    - Pass every test and command in §D4, plus the destination `Smithy Nupp` CI check.
    - Every .json file under services/slice/model loads with the prelude, and repeated loads are equal.
    - Closure computation terminates on recursive mixins and names ambiguous and missing services.
    - Keep compiler commit `6fd533a0bd2ab333ea1b4122627714e64002135b`, the Nupp-only implementation boundary, and the accepted r2 compatibility policy.
    - Roll back only by the procedure in §D4, then rerun the preceding phase's commands.
    - Door: one-way: phase t04 adds reviewed SDK packages, public contracts, or generated surfaces that later phases consume.
- [x] `smithy-nupp-rewrite-phase-t05b-runtime-schemas-values` Phase t05b: Build smithy.schema schemas, registry, extensions, and values
  - [x] `smithy-nupp-rewrite-t05b-runtime-schemas-values` Build smithy.schema schemas, registry, extensions, and values (AR1, AR2, AR3, AR4, AR5, AR6, §D5)
    - Deliver every file and symbol in §D5 with the behavior and boundaries defined there.
    - Pass every test and command in §D5, plus the destination `Smithy Nupp` CI check.
    - The same ShapeId yields the same schema instance, including through recursive references, and member indexes are stable across runs.
    - Concurrent extension lookups publish one value, and @sensitive members are redacted.
    - A generated record and the equivalent Document serialize through the same ShapeSerializer calls, and two clients never share a TypeRegistry.
    - Keep compiler commit `6fd533a0bd2ab333ea1b4122627714e64002135b`, the Nupp-only implementation boundary, and the accepted r2 compatibility policy.
    - Roll back only by the procedure in §D5, then rerun the preceding phase's commands.
    - Door: one-way: phase t05b adds reviewed SDK packages, public contracts, or generated surfaces that later phases consume.
- [x] `smithy-nupp-rewrite-phase-t06b-http-primitives` Phase t06b: Build smithy.http messages, bodies, checksums, and the in-memory transport
  - [x] `smithy-nupp-rewrite-t06b-http-primitives` Build smithy.http messages, bodies, checksums, and the in-memory transport (AR1, AR2, AR3, AR4, AR5, AR6, §D6)
    - Deliver every file and symbol in §D6 with the behavior and boundaries defined there.
    - Pass every test and command in §D6, plus the destination `Smithy Nupp` CI check.
    - A StreamBody is single use and every body closes exactly once.
    - InMemoryTransport returns its script in order and tracks live responses.
    - Keep compiler commit `6fd533a0bd2ab333ea1b4122627714e64002135b`, the Nupp-only implementation boundary, and the accepted r2 compatibility policy.
    - Roll back only by the procedure in §D6, then rerun the preceding phase's commands.
    - Door: one-way: phase t06b adds reviewed SDK packages, public contracts, or generated surfaces that later phases consume.
- [x] `smithy-nupp-rewrite-phase-t07b-endpoint-runtime` Phase t07b: Build smithy.endpoints rule sets, the bytecode evaluator, and both resolvers
  - [x] `smithy-nupp-rewrite-t07b-endpoint-runtime` Build smithy.endpoints rule sets, the bytecode evaluator, and both resolvers (AR1, AR2, AR3, AR4, AR5, AR6, §D7)
    - Deliver every file and symbol in §D7 with the behavior and boundaries defined there.
    - Pass every test and command in §D7, plus the destination `Smithy Nupp` CI check.
    - ContextFiller fills parameters from five sources in precedence and rejects missing and mistyped parameters.
    - Standard functions match the Smithy specification and the table holds only what is registered.
    - Keep compiler commit `6fd533a0bd2ab333ea1b4122627714e64002135b`, the Nupp-only implementation boundary, and the accepted r2 compatibility policy.
    - Roll back only by the procedure in §D7, then rerun the preceding phase's commands.
    - Door: one-way: phase t07b adds reviewed SDK packages, public contracts, or generated surfaces that later phases consume.
