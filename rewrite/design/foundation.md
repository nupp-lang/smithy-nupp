# Smithy Nupp rewrite: foundation design note

The tooling every other task builds and checks with: the build configuration, the dependency check, the oracle runner with its pass lists, the vectors, the benchmark module, the mutation script, the nightly workflow and the coherence configuration. It answers AR11.1 and AR11.2 of `smithy-nupp-rewrite-architecture`, and the `A2`, `A11` and `C13` rows of its coverage record.

## Requirements
### Requirement F1: The dependency check
1. `sh scripts/depcheck/run.sh` SHALL fail each import from a package's `src/` that its `## Levels` row and its rules file don't name, and each import that breaks the side rule (A2).
2. A package's tests SHALL also import what its rules file's `tests:` lines name, and files under `tests/fixtures/` SHALL be data, not imports (A2).
3. The minimum install SHALL hold no generator and import zero third-party modules (A11).
### Requirement F2: Oracles and pass lists
1. The oracle runner and its pass lists SHALL land before any protocol, codec, signer, endpoint or model task, and every case on a pass list SHALL pass in CI (AR11.1, C13).
### Requirement F3: One compiler and one gate
1. Every command SHALL run the Nupp compiler at the commit `nupp.pin.json` pins, `6fd533a0bd2ab333ea1b4122627714e64002135b`, and each release criterion SHALL be a row of the architecture's `## Quality gates` (AR11.2).
2. `sh scripts/mutation.sh` SHALL score the tests of each package by the share of small source changes they fail on, against a bar of 70 percent nightly (AR11.2).

## Scope
This note owns the `testing-conformance` area of the architecture's `## Major component contracts` and the `Foundation tooling` row of `## Components`: `smithy.compat` at level 0 and `smithy.conformance` at level 2, both shared. It owns the `Modeled protocol tests` and `Model validation files` oracle rows and the `shared/schema-serde/new-document-type-test-cases.json` SEP row of `## Quality gates`, and the `A2`, `A11` and `C13` coverage rows. It audits the landed `packages/smithy-compat` and `packages/smithy-conformance` and keeps both: `SurfaceSnapshot`, `ImportBoundaryCheck`, `CompilerPin` and `FormatVersionCheck` in `smithy.compat`, and `ProtocolTestRunner`, `ProtocolTestCorpus` and `TestFilter` in `smithy.conformance`.

Out of scope: a second test runner beside `nupp test`, and a fuzz harness of its own, which the `author` block of `rewrite/check.json` runs through `run_capped.py`.

Not designed here: the oracle runner's pass lists and the vectors' fetch script, which `smithy-nupp-rewrite-build-oracle-runner` builds to D4 and D5; the benchmark module, the nightly workflow and `coherence.json` in `rewrite/`, which `smithy-nupp-rewrite-segment-checkpoint` lands to D6, D7 and D8 before its first coherence run, as Open items 1 says.

## Files
| Path | Holds | Lands with |
| --- | --- | --- |
| `scripts/depcheck/run.sh`, `scripts/depcheck/depcheck.py` | build | `smithy-nupp-rewrite-design-foundation-code` |
| `scripts/depcheck/rules/<package>.txt` | rules file per package | each package's row; `smithy-compat.txt` with `smithy-nupp-rewrite-design-foundation-code` |
| `scripts/test-depcheck.sh`, `packages/smithy-compat/tests/depchecktest.nupp` | tests | `smithy-nupp-rewrite-design-foundation-code` |
| `scripts/mutation.sh` | build | `smithy-nupp-rewrite-design-foundation-code` |
| `rewrite/check.json` | the commit hook's steps | each step's command once its code exists; `depcheck` with `smithy-nupp-rewrite-design-foundation-code` |
| `packages/smithy-conformance/passlists/<oracle>.txt` | pass list per oracle | `smithy-nupp-rewrite-build-oracle-runner`, then each task that passes a case |
| `fetch.sh` and `verify.sh` in a `vectors` folder under `scripts/`, and a `MANIFEST.json` beside each oracle's files | vectors | `smithy-nupp-rewrite-build-oracle-runner` |
| `perf-gate.json` in `rewrite/`, `packages/<package>/bench/` | benchmark module | `smithy-nupp-rewrite-segment-checkpoint` |
| `nightly.yml` in `.github/workflows/` | nightly workflow | `smithy-nupp-rewrite-segment-checkpoint` |
| `coherence.json` in `rewrite/` | coherence configuration | `smithy-nupp-rewrite-segment-checkpoint` |

The build configuration is landed and stays: `nupp.pin.json`, `bin/nupp`, `scripts/pinned-compiler.sh`, `scripts/bootstrap.sh`, `scripts/check-all.sh`, `scripts/pkg.sh`, `scripts/package-command.sh` and `.github/workflows/smithy-nupp.yml`.

## Symbols and signatures
- `sh scripts/depcheck/run.sh [--root DIR] [--spec FILE]`: exits 0 with one line, `depcheck: every import keeps the levels table and the side rule`, or 1 with one line per failure and a count. With no `--spec` it reads the one `*-architecture.md` under `DIR/specs` with a `## Levels` heading.
- A rules file, `scripts/depcheck/rules/smithy-<name>.txt`: `#` comments, one more import per plain line, which is an interim import that the side rule doesn't apply to until a task moves the code that makes it, and `tests: a, b` lines that only the package's tests may import.
- `sh scripts/test-depcheck.sh [sidePairs | rulesLines | minimumInstall]`: runs one group of cases, or all; prints `test-depcheck.sh: ok` or a `FAIL` line per case.
- `sh scripts/mutation.sh [--limit N] [--bar PERCENT] [PACKAGE...]`: 50 changes per package and a 70 percent bar by default; prints each survivor and `mutation.sh: K of T changes killed (S percent, bar B)`; exits 1 under the bar.
- `smithy.compat` and `smithy.conformance` keep their landed exports, which their `surface.json` files record.

## Contracts
### D1: The dependency check
A package `smithy.<name>` lives in `packages/smithy-<name>/`. Each `require("smithy.<x>...")` in its `src/` names its own package, a package its `Imports` cell names, or a plain line of its rules file; one in its `tests/` may also name a `tests:` line. The side rule: a client package imports no server package, a server package no client package, a shared package only shared ones, and only a mock package imports a mock one. A package folder with no `## Levels` row fails.

| Input | Expected |
| --- | --- |
| A shared package imports a shared one its cell doesn't name | fails, `imports smithy.other, which its ## Levels row and rules file don't name` |
| Shared to client, shared to server, client to server, server to client, client to mock, each named in the cell | each fails, `which the side rule forbids` |
| A mock package imports a client and a server one | passes |
| A test imports what a `tests:` line names, on another side | passes; the same import from `src/` fails |
| A file under `tests/fixtures/` requires anything | passes |
| A plain rules line names a cross-side import | passes, as an interim import |
| a package folder `smithy-stray` with no row | fails, `has no ## Levels row` |

### D2: The minimum install
The minimum install is every package that the generated test clients, the `services/slice` row and the AWS slice row beside it, reach through the `Imports` cells. It holds neither `smithy.codegen` nor `smithy.clientgen`, and its packages' sources require only `smithy.*` and `nupp.*` modules.

| Input | Expected |
| --- | --- |
| A generator outside the closure requires a third-party module | passes |
| A package in the closure requires `lpeg` | fails, `is in the minimum install and imports the third-party module lpeg` |
| `services/slice`'s cell names `smithy.codegen` | fails, `holds the generator smithy.codegen, which services/slice imports` |

### D3: The mutation script
The script copies the checkout's `packages`, `scripts`, `specs` and `nupp.pin.json` to a scratch folder and changes one code line at a time with one of ten operators: `==` and `~=` swapped, `<`, `>`, `<=` and `>=` widened or narrowed, `+ 1` to `- 1`, `true` and `false` swapped, and `and` to `or`. It skips `--[[ ]]` blocks, lines with a comment, lines with a string literal and blank lines. A change the package's tests fail on is killed.

| Input | Expected |
| --- | --- |
| `sh scripts/mutation.sh --limit 6 --bar 0 smithy-retry` | 6 changes, each on a code line; the killed ones count, and each survivor prints with its file and line |
| A score under `--bar` | exit 1 |

### D4: The oracle runner and its pass lists
Each oracle has one pass list, `packages/smithy-conformance/passlists/<oracle>.txt`, one case ID per line with `#` comments. `ProtocolTestRunner` runs every case of the corpus through the invoker the calling test supplies. A listed case that fails fails the run; a case off the list runs and is reported without failing; a listed ID the corpus lacks fails, so a list can't go stale. `conformancetest/passLists` runs every list.

| Input | Expected |
| --- | --- |
| A listed case that passes, and one off the list that fails | passes, reporting the second as off the list |
| A listed case that fails | fails, naming the case and its mismatch |
| A listed ID with no case | fails, naming the ID |

### D5: Vectors
Each oracle's files are vendored under the tests of the package that runs them, at the commit the `## Quality gates` oracle table pins, with a `MANIFEST.json` of each file's source path and SHA-256. `fetch.sh`, in a `vectors` folder under `scripts/`, writes them and the manifest; `verify.sh` beside it checks the files against the manifest offline, and pull request CI runs it when a pull request changes a vector or either script.

### D6: The benchmark module
`perf-gate.json` in `rewrite/` names each benchmark with the `## Component specs` row it measures, its command, `sh scripts/pkg.sh <package> bench`, and its margin: call overhead and allocations within 10 percent of the baseline the segment checkpoint records, as `## Quality gates` says. Each benchmark lives in `packages/<package>/bench/` and `.github/workflows/perf.yml` runs it through `.github/rewrite/check_perf.py`.

### D7: The nightly workflow
`nightly.yml` in `.github/workflows/` runs on a schedule and on `workflow_dispatch` with two inputs: `fuzz`, `long` by default or `checkpoint` (every fuzz target within 60 seconds in total), and `legs`, a comma list of job names with no spaces, empty on the schedule to run every leg, as the guide's rules.md 'Failed legs' says. Its legs are `test-linux` (Ubuntu 24.04 ARM64, `sh scripts/check-all.sh`), `test-macos` (macOS ARM64, `sh scripts/check-all.sh`; its failure opens an issue or comments on the open one and blocks no pull request, D10 of the architecture), `fuzz`, and `mutation` (Ubuntu 24.04 ARM64, `sh scripts/mutation.sh` against the 70 percent bar), which a checkpoint run skips. A `plan` job turns `legs` into the test matrix, so `-f legs=mutation` reruns only the mutation leg and `-f legs=test-macos,fuzz` those two.

### D8: The coherence configuration
`coherence.json` in `rewrite/` holds what `.github/rewrite/run_coherence.py` reads: the commands `sh scripts/bootstrap.sh --verify`, `sh scripts/check-all.sh` and `sh scripts/depcheck/run.sh`; the regenerate-and-compare command under `validate`; each checkpoint's `check_perf.py` milestones; `"nightly": "nightly.yml"`; and `coverage_tests`, which runs one test ID of the coverage record, `<suite>/<case>`, through `nupp test --case=<suite>/<case>` in the package whose `tests/` holds the suite.

## Lifecycle and failure
Every tool here writes only under a scratch folder it removes on exit, except `mutation.sh`'s output and the files a fetch writes. The dependency check reads files and writes nothing. A tool that can't start its compiler or Python exits non-zero with the reason; none retries.

## Integration
The commit hook runs `rewrite/check.json`'s `depcheck` step, `sh scripts/depcheck/run.sh`, on every commit. Pull request CI runs `packages/smithy-compat/tests/depchecktest.nupp` with the package tests, through `sh scripts/check-all.sh`. Each package's row adds its rules file when it adds the package. `smithy.conformance` imports `smithy.http`, `smithy.model` and `smithy.schema`, and no client or server package: each test that calls the runner supplies the invoker.

## Tests
- `depchecktest/sidePairs`: D1's unlisted import and each side pair, through `scripts/test-depcheck.sh sidePairs`.
- `depchecktest/rulesLines`: D1's `tests:` lines, fixtures, interim lines and a package with no row.
- `depchecktest/minimumInstall`: D2's cases, and the check over this checkout.
- Covers `A2`: `smithy-nupp-rewrite-design-foundation-code`, `depchecktest/sidePairs`.
- Covers `A11`: `smithy-nupp-rewrite-design-foundation-code`, `depchecktest/minimumInstall`.
- Covers `C13`: `smithy-nupp-rewrite-build-oracle-runner`, `conformancetest/passLists`.

## Oracles
The `Modeled protocol tests` of `smithy-lang/smithy` at `981f95a2cae567752b70749c1f04502c076a7a63`, its model validation files at the same commit, and `shared/schema-serde/new-document-type-test-cases.json` of the SEP repository at `7dcea731f5927d0bfa954cae8edc9744e20f0d82`, each through D4. The runner's reference is Smithy-Java's `protocol-test-harness/src/main/java/software/amazon/smithy/java/protocoltests/harness/ProtocolTestExtension.java` at `98f5aad`.

## Commands
- `sh scripts/depcheck/run.sh` and `sh scripts/test-depcheck.sh`
- `sh scripts/pkg.sh smithy-compat test`
- `sh scripts/mutation.sh --limit 6 --bar 0 smithy-retry`
- `sh scripts/bootstrap.sh --verify` and `sh scripts/check-all.sh`

## Decisions implemented
- The dependency check is a Python script beside the commit hook's other checks, not a `smithy.compat` command: the hook runs it on every commit, and Python starts in well under a second where a Nupp program first compiles. `ImportBoundaryCheck` stays for the architecture's named forbidden edges.
- The minimum install is the closure of the generated test clients' imports: those clients are what an application installs, and the closure follows the `## Levels` table as it grows.
- The mutation script changes code lines only: a change in a comment or a string tests nothing and would lower the score without finding a weak test.
- The nightly workflow, the benchmark module and the coherence configuration land with the first checkpoint, the first task that runs them, so no scheduled run spends hosted minutes on levels that aren't built.

## Task order
`smithy-nupp-rewrite-design-foundation` lands this note, `smithy-nupp-rewrite-design-foundation-code` the dependency check, its tests and the mutation script, `smithy-nupp-rewrite-build-oracle-runner` D4 and D5, and `smithy-nupp-rewrite-segment-checkpoint` D6, D7 and D8.

## Breaking changes from previous version
None: the landed exports of `smithy.compat` and `smithy.conformance` stay.

## Open items
1. `smithy-nupp-rewrite-segment-checkpoint` lands `perf-gate.json` in `rewrite/` with the first benchmarks, `nightly.yml` in `.github/workflows/` and `coherence.json` in `rewrite/` to D6, D7 and D8 before its first `run_coherence.py` run, and records the nightly schedule's hosted minutes against the assignment's cap from then on.
2. `smithy-nupp-rewrite-build-oracle-runner` builds the pass lists and `conformancetest/passLists` to D4, and the vectors' scripts and manifests to D5.
