# Design: Smithy Nupp bounded slice implementation plan: Build the smithy.compat pin, format, surface, and boundary guards

## References

- Architecture: `architecture/target-architecture/architecture.json` (`037ea923c88880dab99480abe45e6864677cbc5909f625326e5e0aa8deaad57f`)
- Design: `design/design-foundation/design.json` (`7627e48b15e801ce541e2cfad93b5f574a192494edc8ec553931f5fe0cda13cf`)

## Validation lanes

- None

## Planned commit sequence

- 3. Build the smithy.compat pin, format, surface, and boundary guards: `t03-compatibility-guard`

## Task details

### T1. t03-compatibility-guard

Build the smithy.compat pin, format, surface, and boundary guards

- Repository: `smithy-nupp`
- Designs: `design-foundation`

#### Instructions

- Implement CompilerPin.load and CompilerPin.check against nupp.pin.json, FormatVersionCheck.verify, SurfaceSnapshot.capture and compare over AST output, and ImportBoundaryCheck.check with the architecture's forbidden edges as the default rules.
- Implement smithy.compat main with the surface and boundaries subcommands taking --root, run from its own project through scripts/pkg.sh.
- Generate packages/smithy-model/surface.json and packages/smithy-compat/surface.json with the surface subcommand and commit them as the first promised-surface snapshots.

#### Rollback

- Revert this task's commit; packages/smithy-compat and the smithy.model surface snapshot are removed.
- Re-run sh scripts/bootstrap.sh --verify and the previous task's commands to confirm the tree is back at the prior green state.

#### Files

- `packages/smithy-compat/src/smithy/compat/init.nupp` (create): Public module of smithy.compat that re-exports the guard functions the build tooling and the conformance harness call.
- `packages/smithy-compat/src/smithy/compat/pin.nupp` (create): Compiler pin check: loads the pin record and compares the active compiler identity with it.
- `packages/smithy-compat/src/smithy/compat/formats.nupp` (create): Versioned-format check: every document the SDK writes carries an integer formatVersion, and every reader verifies it through this one function.
- `packages/smithy-compat/src/smithy/compat/surface.nupp` (create): Public surface snapshot: captures a package's exports as a sorted list of names and signatures and compares two snapshots.
- `packages/smithy-compat/src/smithy/compat/boundaries.nupp` (create): Import-boundary check: reads each package's module imports and fails on a forbidden package edge, the only enforcement of dependency direction because all packages share the smithy module root.
- `packages/smithy-compat/src/smithy/compat/main.nupp` (create): Command entry run by nupp run: the pin check that bin/nupp calls before every guarded subcommand, and the surface and boundary subcommands used by check-all.sh.
- `packages/smithy-compat/surface.json` (generate): Committed public surface snapshot of smithy.compat.
- `packages/smithy-compat/tests/pintest.nupp` (create): Compiler pin tests for smithy.compat, run by nupp test in packages/smithy-compat.
- `packages/smithy-compat/tests/formattest.nupp` (create): Format version tests for smithy.compat, run by nupp test in packages/smithy-compat.
- `packages/smithy-compat/tests/surfacetest.nupp` (create): Surface snapshot tests for smithy.compat, run by nupp test in packages/smithy-compat.
- `packages/smithy-compat/tests/boundarytest.nupp` (create): Import boundary tests for smithy.compat, run by nupp test in packages/smithy-compat.
- `packages/smithy-compat/tests/fixtures/pin/valid.json` (create): Valid pin record used by the pin tests, with a stub commit that differs from the real pin so tests never depend on the installed compiler.
- `packages/smithy-model/surface.json` (generate): Committed public surface snapshot of smithy.model, written by smithy.compat main surface --update and compared by the surface check on every build.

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

- `["sh", "scripts/pkg.sh", "smithy-compat", "check"]`
- `["sh", "scripts/pkg.sh", "smithy-compat", "test"]`
- `["sh", "scripts/pkg.sh", "smithy-compat", "run", "src/smithy/compat/main.nupp", "boundaries", "--root", "../.."]`
- `["sh", "scripts/pkg.sh", "smithy-compat", "run", "src/smithy/compat/main.nupp", "surface", "--root", "../.."]`
