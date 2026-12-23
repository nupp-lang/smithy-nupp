# Models, code generation and packaging

Task `smithy-nupp-rewrite-diagnose-codegen`. Read-only: no SDK code changed.

Evidence pin `E` is `nupp-lang/smithy-nupp` commit
`1a390fa649c0578b3f5927bf69d2464198e01d01`. Paths are at `E`. The compiler pin is
Nupp `core-dev` `6fd533a0bd2ab333ea1b4122627714e64002135b` (`nupp.pin.json`). `rewrite/assignment.md` and `rewrite/check.json` exist from cutover commit
`c7aee9fb6f691de6032281f5718d2fd6d2f64509`, not at `E`, and are read at that commit.

## Contract: from a model to a client

| Stage | Landed at `E` | Evidence |
| --- | --- | --- |
| Read a model | `ModelAssembler` reads each declared source once through `AstReader`, interns shapes, resolves them, computes the service closure, freezes one immutable `Model` and runs registered validators. It accepts Smithy JSON AST with a `smithy` version string; no Smithy IDL parser exists (`grep -in 'idl\|\.smithy' packages/smithy-model/src/smithy/model/*.nupp` prints nothing) | `packages/smithy-model/src/smithy/model/assembler.nupp` header and lines 263 to 267 |
| Limits | `LoadLimits` bounds file bytes, depth and shape count; an invalid limit fails with `Model.InvalidLimits` | `packages/smithy-model/src/smithy/model/limits.nupp`; `assembler.nupp` line 350 |
| Runtime schemas | A registry interns `Schema` values from a model; extensions attach through `SchemaExtensionKey` slots | `packages/smithy-schema/src/smithy/schema/registry.nupp`, `extension.nupp` |
| Dynamic client | `DynamicClient` calls a loaded operation by name through `ClientPipeline` with a `Document` | `packages/smithy-dynamic/src/smithy/dynamic/client.nupp` |
| Generated client | Not present. `packages/smithy-codegen` and packages/smithy-endpoint-compiler, retired since, each hold only a `nupp.lua`. `services/slice/nupp.lua` includes `build/generated/slice`, and `find . -type d -name generated` at `E` prints nothing | `packages/smithy-codegen/nupp.lua`; packages/smithy-endpoint-compiler (retired since by `smithy-nupp-rewrite-design-endpoints`); `services/slice/nupp.lua` |

What is generated and what is handwritten at `E`: the only generated files are the
`nupp.lua` manifests, which `scripts/bootstrap.sh` writes and `--verify` checks for
drift (`scripts/bootstrap.sh` header; `scripts/check-all.sh`). All 14,000 or so lines of
`.nupp` source are handwritten (11 packages, source counts from `wc -l` over
`packages/*/src`: schema 3464, endpoints 1834, model 1619, conformance 1372, client 1081,
binding 1061, http 1020, codec 987, compat 923, dynamic 450, aws 171).

## Models and protocol fixtures in the tree

| File | Role | Evidence |
| --- | --- | --- |
| `services/slice/model/slice.json` | The `example.slice` service: 6 shapes (one service, one operation, structures), traits `aws.protocols#restJson1`, `aws.auth#sigv4` and `smithy.rules#endpointRuleSet` | read with `python3` over the file's `shapes` keys |
| `packages/smithy-conformance/corpus/restjson1.json`, `segment.json` | Protocol test corpus loaded through `ModelAssembler` by `ProtocolTestCorpus` | `packages/smithy-conformance/src/smithy/conformance/corpus.nupp` header |
| `packages/smithy-aws/tests/fixtures/restjson1.json` | restJson1 request and response cases | `packages/smithy-aws/tests/restjson1test.nupp` |
| `packages/smithy-model/tests/{fixtures,golden,errorfiles}` | Loader inputs, expected output and expected error text | `packages/smithy-model/tests/loadertest.nupp` |

The assignment's shared case suites (`REWRITE_CASES`, commit
`7dcea731f5927d0bfa954cae8edc9744e20f0d82`) have no reader at `E`: no source mentions
`REWRITE_CASES` (`grep -rn REWRITE_CASES packages scripts` prints nothing).

## Build tools, tests and CI

| Item | State at `E` | Evidence |
| --- | --- | --- |
| Compiler | Nupp, found through `NUPP_HOME` and checked against `nupp.pin.json` before every guarded subcommand | `bin/nupp`; `scripts/pinned-compiler.sh` |
| Package commands | `check`, `build`, `test`, `bench`, `run`, one package at a time from its directory; `test` adds `--jobs` | `scripts/package-command.sh` |
| Full check | `scripts/check-all.sh` verifies the pin, runs `bootstrap.sh --verify`, runs `smithy-compat verify`, then runs `test --fresh` for each package, `CHECK_ALL_LANES` at a time (default 2), longest first, printing each log when its package finishes and a summary in the fixed order, skipping a package with no `src/` | `scripts/check-all.sh` |
| Fixed package order | `smithy-model smithy-compat smithy-schema smithy-http smithy-codec smithy-endpoints smithy-client smithy-binding smithy-dynamic smithy-transport smithy-aws smithy-endpoint-compiler smithy-codegen smithy-conformance`; a directory outside it exits 66 | `scripts/check-all.sh`; `scripts/bootstrap.sh` |
| Formatting | StyLua 2.6.0 over tracked `*.lua` (`.stylua.toml`: LuaJIT syntax, 100 columns, 4 spaces); Nupp sources have no formatter or linter | `scripts/format-lua.sh`; `.stylua.toml`; `.github/workflows/smithy-nupp.yml` "Install StyLua" |
| Shell tests | `scripts/test-wrapper.sh`, `test-bootstrap.sh`, `test-pkg.sh` | `.github/workflows/smithy-nupp.yml` "Run repository shell tests" |
| Benchmarks | `bench/` folders in `smithy-model` (with `baseline.json`), `smithy-schema` and `smithy-codec` | `packages/smithy-model/bench/`, `packages/smithy-schema/bench/`, `packages/smithy-codec/bench/` |
| CI | One workflow: `Classify the change`, then `Smithy Nupp build` on `ubuntu-24.04-arm` (45 minute limit), then the required check `Smithy Nupp`. The cutover run of the build job took 38 minutes 23 seconds. A pull request that changes only Markdown or `.kiro/` files skips the build | `.github/workflows/smithy-nupp.yml`; the `Smithy Nupp build` job of pull request 103 |
| Linters, dependency check, sanitizers, fuzzing, mutation tests | None found; `rewrite/check.json` sets `build`, `vet`, `unit tests`, `depcheck`, `level imports` and `moved imports` to `null` | `rewrite/check.json` |

The package dependency edges live in two places that must agree: each `nupp.lua`
include list, written by `scripts/bootstrap.sh` `src_roots` and `test_roots`, and the
import checks in `packages/smithy-compat/src/smithy/compat/boundaries.nupp`. The
generated `smithy-codegen` manifest already includes `smithy-aws`, `smithy-binding`
and `smithy-client` through `test_roots`.

## Packaging and release

Observation: nothing builds a distributable. No file names a package version, a
registry, a publish command or a lock file, and `rewrite/assignment.md` sets
`Package publication: no`. A consumer today reads source by include path
(`services/slice/nupp.lua` includes `../../packages/smithy-*/src`), so a package
boundary is an include root and not an installable unit.

## Risks and contradictions

- `services/slice/nupp.lua` points at a generated tree the repository does not contain, and `scripts/check-all.sh` does not build `services/slice`, so no check notices the gap.
- `.kiro/specs/` holds 6 retired task specification folders from the issue-driven workflow (`git ls-files .kiro/specs`). They are history; the plan is `specs/todo/`.
- `rewrite/check.json` leaves every SDK check command `null`; the fast author checks are the only gate until the architecture names commands.

## Hypotheses and how to settle them

| ID | Hypothesis | Evidence that would settle it |
| --- | --- | --- |
| G1 | The Nupp compiler can emit the code the generator must write, within the pinned version | A throwaway generator step compiled at `6fd533a`, recorded with its output |
| G2 | JSON AST input is enough for the first release | The architecture's decision on the IDL, with the assignment's scope lines SC1 and SC2 as input |
| G3 | `scripts/check-all.sh` cost grows past the 45 minute limit as packages land | The job duration of later pull requests; the cutover run used 38 of 45 minutes |

Not run here: `sh scripts/check-all.sh`. The `NUPP_HOME` checkout on this host is at
`343b2c5fe2f2deae80253d1e559c3a8e2a4f9e1f`, not the pin, and `check-all.sh` would exit
65. Recorded as `not-run`.

## Candidate follow-up questions

- Where does generated client code land, and is it tracked as the slice's generated tree is today (`test-bootstrap.sh` expects it tracked)?
- Does the generator read IDL, or only JSON AST?
- What is the install unit, one package or the whole repository?
- Which command stands in for `depcheck`, `level imports` and `moved imports`?
