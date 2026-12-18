# Compatibility baseline

Task `smithy-nupp-rewrite-diagnose-compatibility`. Read-only: no SDK code changed.

Evidence pin `E` is `nupp-lang/smithy-nupp` commit
`1a390fa649c0578b3f5927bf69d2464198e01d01`, the cutover baseline that holds every
change merged through pull request 101. Paths below are at `E` unless a row says
otherwise. `docs/rewrite-history/`, `rewrite/assignment.md` and `rewrite/check.json` exist from cutover commit `c7aee9fb6f691de6032281f5718d2fd6d2f64509`, not at `E`; citations of them read that commit. The compiler pin `C` is Nupp `core-dev` commit
`6fd533a0bd2ab333ea1b4122627714e64002135b`, from `nupp.pin.json`.

## Contract

Smithy Nupp has no legacy SDK. `rewrite/assignment.md` says `Legacy SDK: none` and
`Assessment baseline: none`, and the pre-cutover architecture says "There is no
previous Smithy Nupp SDK" (`docs/rewrite-history/pre-cutover-architecture.md`, section
"Breaking changes from previous version"). No user code depends on a released
version, so the first release has no incompatibility with a predecessor.

What a rewrite must still respect is compatibility between the landed packages and
the first preview's promises.

## Versioning units and policy

Observation: no package declares a version. The manifests (`packages/*/nupp.lua`)
hold only `include` and `build.outDir`, and no file in `E` names a published
package, registry or version number.

| Unit | Landed at `E` | Policy a first release can promise | Evidence |
| --- | --- | --- | --- |
| Shared runtime packages | 11 packages with source: `smithy-model`, `smithy-compat`, `smithy-schema`, `smithy-http`, `smithy-codec`, `smithy-endpoints`, `smithy-client`, `smithy-binding`, `smithy-dynamic`, `smithy-aws`, `smithy-conformance` | One `0.y` line for all runtime packages, which release together | `scripts/check-all.sh` fixed `PACKAGES` order; the pre-cutover architecture's "Compatibility policy" table |
| Package placeholders | `smithy-transport`, `smithy-endpoint-compiler`, `smithy-codegen`: a `nupp.lua` and no `src/` | None yet; `check-all.sh` skips a package with no `src` by name | `packages/smithy-codegen/nupp.lua`; `scripts/check-all.sh` "skipping $pkg (no src yet)" |
| Generated service clients | None generated. `services/slice/model/slice.json` is a model and `services/slice/nupp.lua` includes `build/generated/slice`, which `E` does not contain | Independent versions per client are possible only once a generator exists | `services/slice/nupp.lua`; `.gitignore` (the generated tree is tracked, not ignored) |

Answer to whether service clients version independently (A13): not decidable at `E`,
because no client is generated. The architecture must decide it.

## Compatibility checks that exist

| Check | What it guards | Where |
| --- | --- | --- |
| Compiler pin | `nupp.pin.json` `compilerCommit` is 40 hex digits and equals `git rev-parse HEAD` of `NUPP_HOME`; exits 65 on mismatch | `scripts/pinned-compiler.sh` `verify_compiler_pin`; `bin/nupp` |
| Public surface | Each package's `surface.json` lists exported names and signatures, which `smithy-compat` compares to the source | `packages/smithy-compat/src/smithy/compat/surface.nupp`; `packages/*/surface.json` |
| Dependency boundaries | Import edges between packages | `packages/smithy-compat/src/smithy/compat/boundaries.nupp` |
| Manifest drift | Generated `nupp.lua` files match `scripts/bootstrap.sh` | `scripts/bootstrap.sh --verify`, run by `scripts/check-all.sh` |

`smithy-compat verify` runs the pin, boundary and surface checks together
(`packages/smithy-compat/src/smithy/compat/main.nupp`, header comment).

## Candidate incompatibilities

Each row is a place where a later change would break a landed contract. None is a
breaking change today.

| ID | Contract | Why it could break | Evidence |
| --- | --- | --- | --- |
| K1 | `ClientPipeline` and `ClientConfig` are built by constructors, not Smithy-Java's `of` and builder | Recorded decisions D14 and D15 keep the constructor form because the pinned compiler cannot return an owner whose cleanup is a method (NUPP2131) | `packages/smithy-client/src/smithy/client/pipeline.nupp` lines 51 to 91 and 188 to 205; `docs/rewrite-history/pre-cutover-architecture.md` D14 |
| K2 | `ClientProtocol` has no `Context` argument | Decision D10: the client design may add `Context` as a revision | `docs/rewrite-history/pre-cutover-architecture.md` D10 |
| K3 | `smithy.aws.sigv4` has 16 lines that raise `unimplemented: smithy-nupp-rewrite-segment-sigv4` | A signing implementation must keep each landed signature, or the surface file changes | `packages/smithy-aws/src/smithy/aws/sigv4.nupp`; `grep -rc 'unimplemented:' packages/*/src` is non-zero only for that file (16 lines) |
| K4 | `SdkError` holds one `category` literal of nine values | Adding a category changes a closed literal union that callers match on | `packages/smithy-client/src/smithy/client/pipeline.nupp` line 21 |
| K5 | `TransportErrorKind` is a closed list of 15 literals | A new kind breaks an exhaustive match, and a retry classifier will read it | `packages/smithy-http/src/smithy/http/transport.nupp` line 15 |
| K6 | Pull request 102 (`task/90` at `54169779b246923957980fed4211bd54db9b2f81`, draft, open) changes `packages/smithy-conformance/surface.json` and the oracle invoker | Adopting it moves a landed public surface; it is not landed | `git diff --stat 1a390fa 54169779` shows 15 files, 962 insertions, 68 deletions |

## Platform floor and its direction

| Item | Value | Direction | Evidence |
| --- | --- | --- | --- |
| Compiler | Nupp `core-dev` at `C` | Rolling: moves only by a reviewed spec change and a full conformance run | `rewrite/assignment.md` "Platform floor" |
| CI host | `ubuntu-24.04-arm` | Fixed | `.github/workflows/smithy-nupp.yml` job `build`, `runs-on` |
| Local host | macOS arm64 | Fixed; the pin file records `"host": "macos-arm64"` | `nupp.pin.json` |
| Shell | POSIX `sh` | Fixed | `scripts/*.sh` |

Contradiction found: `nupp.pin.json` names `macos-arm64` as `host`, while the
assignment names Ubuntu 24.04 ARM64 in CI and macOS ARM64 locally. Both can hold,
but the field names only one.

## Open questions

| Question | Evidence that would settle it |
| --- | --- |
| Does every landed package still build and pass at `C` on `ubuntu-24.04-arm`? | A literal `sh scripts/check-all.sh` run with `NUPP_HOME` at `C`. Not run here: the checkout the host provides is at `343b2c5fe2f2deae80253d1e559c3a8e2a4f9e1f`, not `C`, so the result would not count. Recorded as `not-run`. |
| Does the pull request CI run finish inside its 45 minute limit? | The `Smithy Nupp build` job of the cutover pull request took 38 minutes 23 seconds on `ubuntu-24.04-arm`; `timeout-minutes` is 45 (`.github/workflows/smithy-nupp.yml`). |
| May the first release promise independent client versions? | A decision in the architecture, after a generator exists. |

## Follow-up questions

- Which package names are public, given that `smithy.transport` and `smithy.endpointcompiler` have no source yet?
- Should `surface.json` become the release's compatibility record, or a new file?
- Does pull request 102 supersede the segment SigV4 task, or does the architecture replace it?
