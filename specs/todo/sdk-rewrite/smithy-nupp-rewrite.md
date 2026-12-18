# Smithy Nupp rewrite

Deliver a Smithy-native Nupp SDK whose runtime and code generator are
written in Nupp. The [assignment](../../../rewrite/assignment.md)
records the scope, platform floor, authorizations and the rewrite guide's
commit. Every task follows the guide's `rewrite-sdk` skill at that
commit. Its stage guide, `skills/rewrite-sdk/references/stages.md`, says what
each stage writes, and the review addendum in `.github/review.md` checks that.

The rewrite is PR-tracked: each `(**PHASE**)` below, and each level
iteration of the architecture spec, lands as one draft PR, and there are
no task issues. The architecture is a child spec, and each level's phase
PR lands that level's design notes, stubs and code. The rewrite builds
level by level, in the dependency order of its own packages, and ships
code from its first iteration. Reports live in
`rewrite/`. Code lands in `nupp-lang/smithy-nupp`. The spec PR also adds
`.gitattributes`, which marks the generated breaking-change files
`-diff`.

## Cutover record

The phase-based workflow starts from `nupp-lang/smithy-nupp` commit
`1a390fa649c0578b3f5927bf69d2464198e01d01`. That commit contains every
change merged through pull request 101; the rewrite never replays those
changes. The architecture task audits the landed packages as an
`existing-target` rewrite, assigns them to the current level and component
model, and creates work only for missing behavior or a required correction.

Pull request 102 remains unmerged on branch `task/90` at
`54169779b246923957980fed4211bd54db9b2f81`. Its SigV4 slice work is preserved
as candidate input, but no task treats it as landed until a current phase PR
adopts and validates it. The pre-cutover assignment and specs are retained
under `docs/rewrite-history/` as history only. They and the old task issues are
not scheduling state; the specs under `specs/` and their `phase/` pull
requests are the plan.

<!-- task-graph -->
```mermaid
graph TD
  subgraph phase_smithy_nupp_rewrite_diagnose["smithy-nupp-rewrite-diagnose Diagnose the starting point"]
    smithy_nupp_rewrite_diagnose_compatibility["smithy-nupp-rewrite-diagnose-compatibility Record the compatibility baseline"]
    smithy_nupp_rewrite_diagnose_runtime["smithy-nupp-rewrite-diagnose-runtime Trace the runtime contracts the rewrite must keep"]
    smithy_nupp_rewrite_diagnose_codegen["smithy-nupp-rewrite-diagnose-codegen Trace models, code generation and packaging"]
    smithy_nupp_rewrite_finish_cutover["smithy-nupp-rewrite-finish-cutover Remove the migration-only text-check exclusions"]
  end
  subgraph phase_smithy_nupp_rewrite_architecture["smithy-nupp-rewrite-architecture Write the architecture spec"]
    smithy_nupp_rewrite_architecture["smithy-nupp-rewrite-architecture Write the architecture spec"]
  end
  subgraph phase_smithy_nupp_rewrite_validate["smithy-nupp-rewrite-validate Validate the integrated rewrite"]
    smithy_nupp_rewrite_validate_tests["smithy-nupp-rewrite-validate-tests Run the full test and generated-source checks"]
    smithy_nupp_rewrite_validate_review["smithy-nupp-rewrite-validate-review Run the last review wave over the whole rewrite"]
    smithy_nupp_rewrite_validate_compatibility["smithy-nupp-rewrite-validate-compatibility Run the compatibility checks"]
    smithy_nupp_rewrite_validate_floor["smithy-nupp-rewrite-validate-floor Build and test on every platform floor minimum"]
    smithy_nupp_rewrite_validate_architecture["smithy-nupp-rewrite-validate-architecture Score the SDK with the guide's assessment"]
    smithy_nupp_rewrite_validate_performance["smithy-nupp-rewrite-validate-performance Measure performance, memory and lifecycle"]
    smithy_nupp_rewrite_validate_packaging["smithy-nupp-rewrite-validate-packaging Install the packages cleanly"]
    smithy_nupp_rewrite_validate_gate["smithy-nupp-rewrite-validate-gate Propose the release gate disposition"]
    smithy_nupp_rewrite_validate_process["smithy-nupp-rewrite-validate-process Report what the loop should fix"]
    smithy_nupp_rewrite_release["smithy-nupp-rewrite-release Approve the preview release"]
  end
  spec_smithy_nupp_rewrite_architecture[["spec smithy-nupp-rewrite-architecture"]]
  smithy_nupp_rewrite_diagnose_compatibility --> smithy_nupp_rewrite_architecture
  smithy_nupp_rewrite_diagnose_runtime --> smithy_nupp_rewrite_architecture
  smithy_nupp_rewrite_diagnose_codegen --> smithy_nupp_rewrite_architecture
  smithy_nupp_rewrite_finish_cutover --> smithy_nupp_rewrite_architecture
  smithy_nupp_rewrite_architecture --> smithy_nupp_rewrite_validate_tests
  smithy_nupp_rewrite_architecture --> smithy_nupp_rewrite_validate_review
  smithy_nupp_rewrite_architecture --> smithy_nupp_rewrite_validate_compatibility
  smithy_nupp_rewrite_architecture --> smithy_nupp_rewrite_validate_floor
  smithy_nupp_rewrite_architecture --> smithy_nupp_rewrite_validate_architecture
  smithy_nupp_rewrite_architecture --> smithy_nupp_rewrite_validate_performance
  smithy_nupp_rewrite_architecture --> smithy_nupp_rewrite_validate_packaging
  smithy_nupp_rewrite_validate_tests --> smithy_nupp_rewrite_validate_gate
  smithy_nupp_rewrite_validate_review --> smithy_nupp_rewrite_validate_gate
  smithy_nupp_rewrite_validate_compatibility --> smithy_nupp_rewrite_validate_gate
  smithy_nupp_rewrite_validate_floor --> smithy_nupp_rewrite_validate_gate
  smithy_nupp_rewrite_validate_architecture --> smithy_nupp_rewrite_validate_gate
  smithy_nupp_rewrite_validate_performance --> smithy_nupp_rewrite_validate_gate
  smithy_nupp_rewrite_validate_packaging --> smithy_nupp_rewrite_validate_gate
  smithy_nupp_rewrite_validate_gate --> smithy_nupp_rewrite_validate_process
  smithy_nupp_rewrite_validate_process --> smithy_nupp_rewrite_release
  smithy_nupp_rewrite_architecture --> spec_smithy_nupp_rewrite_architecture
  spec_smithy_nupp_rewrite_architecture --> smithy_nupp_rewrite_validate_tests
  spec_smithy_nupp_rewrite_architecture --> smithy_nupp_rewrite_validate_review
  spec_smithy_nupp_rewrite_architecture --> smithy_nupp_rewrite_validate_compatibility
  spec_smithy_nupp_rewrite_architecture --> smithy_nupp_rewrite_validate_floor
  spec_smithy_nupp_rewrite_architecture --> smithy_nupp_rewrite_validate_architecture
  spec_smithy_nupp_rewrite_architecture --> smithy_nupp_rewrite_validate_performance
  spec_smithy_nupp_rewrite_architecture --> smithy_nupp_rewrite_validate_packaging
```
<!-- /task-graph -->

## Tasks

- [x] `smithy-nupp-rewrite-diagnose` Diagnose the starting point (**PARALLEL**) (**PHASE**)
  - [x] `smithy-nupp-rewrite-diagnose-compatibility` Record the compatibility baseline
    - `rewrite/diagnosis/compatibility.md` states that no legacy SDK exists, and records the language's support policy and the forward compatibility promises the first release can make.
    - Every claim cites a repository path at a pinned commit, a stable evidence ID or a command with its output.
  - [x] `smithy-nupp-rewrite-diagnose-runtime` Trace the runtime contracts the rewrite must keep
    - `rewrite/diagnosis/runtime.md` traces the operation pipeline, retries, auth, identity, signing, endpoints, transport, configuration, errors and telemetry through ordered source paths in the target repositories and the language's established AWS and HTTP libraries.
    - It separates observations from hypotheses and names the evidence that would settle each open question.
  - [x] `smithy-nupp-rewrite-diagnose-codegen` Trace models, code generation and packaging
    - `rewrite/diagnosis/codegen.md` traces how Smithy models reach generated clients, what is generated and what is handwritten, and how artifacts are built, packaged and released.
    - It records the target repositories' build tools, test harness, linters and CI checks, or their absence.
  - [x] `smithy-nupp-rewrite-finish-cutover` Remove the migration-only text-check exclusions
    - Changes `rewrite/check.json`: removes the six `--exclude` arguments that permit the migration PR to replace the pre-cutover review addendum and specs without rewriting their completed task history.
    - Uses: none
    - The fast author checks and `rewrite-docs` pass with the ordinary `check_pr.py` command.
- [ ] `smithy-nupp-rewrite-architecture` Write the architecture spec (**PHASE**)
  - Writes spec: `specs/todo/sdk-rewrite/smithy-nupp-rewrite-architecture.md`
  - The spec has `## Requirements`, every section the stage guide requires for an architecture, and `## Tasks`, and the `rewrite-docs` check passes on it.
  - It names concrete repositories, packages, paths and the public types each component exports, with no placeholder.
  - It is the overall doc and stays under 1,000 lines, companions not counted, which the `rewrite-docs` check enforces. It records the decisions, the design row that owns each major component area, which sections and design notes answer each invariant and capability by ID, and the level phase of each design note or the writer band of each design spec. Full signatures, symbol lists and each area's detail belong to the design note that owns the area, `rewrite/design/<row>.md`, which its level's phase PR lands, or to the area's component design spec, `smithy-nupp-rewrite-design-<row>`, which its writer band's PR lands with its stubs.
  - Its coverage record, under `## Component specs`, has one row per applicable obligation, as the guide's "Scope and applicability" rule sets them: each scope item in the assignment's `## Scope`, each invariant and scored capability, and each annex item and shared case suite a scope item brings in, such as `MCC1`–`MCC19`. Each row names its one owner row, a planned acceptance a test can observe through the path a user takes, the tasks that deliver it and, in `Tests`, the IDs of the acceptance tests that prove it, each one the SDK's test command selects alone, or is `excluded` with its reason and the clear failure a user gets. A scope item is cut only by an entry in `## Open decisions` with the owner's sign-off, and every `AR<n>.<m>` criterion is in some task's `- Implements:` bullet; the `rewrite-docs` check passes on both.
  - Its `## Quality gates` holds the release criteria table, with `Criterion`, `Required`, `Threshold` and `If skipped` columns: the guide's mandatory criteria, as its "The gate" section lists them, and each threshold this rewrite adds, such as a dependency budget of zero third-party modules in the minimum install, each with how a check that didn't run affects the disposition. The gate applies this table and nothing else.
  - The runtime and the code generator are written in Nupp and the generator emits Nupp. Smithy-Java is the reference implementation, never the host, and it wins every conflict with other reference material unless the architecture's decisions record a bug, a missing feature or a form Nupp needs for the same intent, with its evidence.
  - It places each of the eight parts of the guide's Smithy model library (`ModelAssembler`, shapes and traits, `Node`, `ValidationEvent` and `Validator`, the assembler's structural checks with a result that holds the model and its events, `KnowledgeIndex`, the shape-to-`Schema` converter, and the minimum scope) in the core model design note, with one loader and one converter and no second loader.
  - The dynamic client ships in the first release as a public, supported client, the segment's dynamic client is that client, and it meets the guide's `docs/sources/program/dynamic-client.md`, with endpoints from the `smithy.rules#endpointBdd` trait.
  - Its "Endpoint resolution" section names the resolvers the SDK ships under the guide's "Endpoint resolution" rule, with the one front end's expression IR, the BDD-trait resolver (the tree back end, compiled on first use) as the dynamic client's default and any generated resolver built from the same IR, and records the `Endpoint resolver size budget`: by default, a generated resolver adds at most twice the byte size of each service's `endpointBdd` trait as compact JSON.
  - It follows the guide's "Client and server split" rule: each package of `## Levels` has a `Side` (`shared`, `client`, `server` or `mock`), and only the mock plugin imports both the client and server sides; each client protocol, generic and AWS, has a server protocol for the same shape ID built in its client protocol's finish band to the protocol tests that apply to servers; the mock plugin turns queued outputs and modeled errors into HTTP responses through them, with no code generation beyond the client's; the server-protocol contract, the mock's entry point and the provider's one function that hands the mock its server protocols are the only public exports of those sides, each public package name listed in `## One-way doors`; and it builds no service framework (no listener, transport server, Netty-like runtime, orchestrator, handler or operation-implementation API, routing, server stub codegen, validation framework or server middleware, and no hook, option, export or package for one), which a later effort may build on the server-protocol packages.
  - It follows the guide's "Package boundaries" rule: Smithy-Java's modules only order the work and never set the packages; a package exists only when users import it without its neighbors, or it carries its own dependency, feature, or client or server side, and is otherwise folded in or internal; a level number or a Java module is never a reason to split; the shape ID, schema, serde interfaces, document, errors, typed properties and data stream are one package at the module root; event stream types and the frame codec are generic; module, package and public type names that name the capability a user sees, never the algorithm behind it (`endpoints/rules`, not `endpointbdd`); no public package reuses a Nupp standard library package name; legacy code moved as an implementation detail stays internal; no two packages hold the same type; and `## One-way doors` lists every public package.
  - Its `## Levels` table maps each package to its level, its `## Component specs` row, its side and the rewrite packages it imports, from Nupp's own package graph, not Smithy-Java's build files; the `rewrite-docs` check passes on it, and the foundation's dependency check reads the same table. Its `## Interfaces`, `## One-way doors` and `## Cross-layer needs` sections list each interface other rows design against with its owner row, each one-way door with the task that opens it, and each need an upper level puts on a lower one, such as streaming members in the schema, with the level that carries it.
  - AWS credentials resolve through a modular credential chain that meets the guide's `MCC1`–`MCC19`, owned by the credential chain design note.
  - Its "Code generation" section names how a trimmed client is built (C2), such as a Smithy build projection that filters operations before ordinary generation, and the generated clients' level phase has a `smithy-nupp-rewrite-trimmed-client` task that builds one from a two-operation projection and lands the guide's trimmed client check in PR CI.
  - Every choice fits the platform floor in the assignment, or the spec records the floor raise as an open owner decision.
  - Each deviation from the opinionated defaults has a decision, rationale, rejected alternative, consequence and validation.
  - Its `## Component specs` table has a row per design, build, note and validate row, with `Kind`, `Level`, `Verdict`, `Evidence` and `Reads` columns, as the stage guide's "Default component specs" starts it: a big part, an area that adds a public interface other rows design against, is a `rewrite` with real choices, or is a hot path with a design trial, is a `design` row: one that two or more build tasks use, or with real choices, is a component design spec a writer band writes with its stubs, and any other has a design note, `rewrite/design/<row>.md`, that holds what a design spec would and lands with the row's stubs in its level's phase PR, before the row's code; an area whose choices are local, such as async, is a `note` row whose code PR carries a short design note in the package doc; a `keep` or `adapt` move, a close port of a Smithy-Java module, a small helper, or an area an outside suite fixes, such as signing, protocols, codecs, AWS endpoint functions, pagination, waiters and retries, is a `build` row with no design; thin areas merge, as the guide's "Component specs" rule lists; packaging and compatibility are this epic's validate tasks. A design row's levels sit in one finish band: 0 to 2, 3 and 4, 5 and 6, or 7. `Reads` names the architecture headings, Smithy-Java modules with the repository paths of their key classes and interfaces at the pinned Smithy-Java commit, oracle suites and parent specs each row's author reads.
  - Each row other than a `validate` row has a `keep`, `adapt` or `rewrite` verdict, as the guide's "Reuse verdicts" rule says; with no legacy SDK every row is `rewrite`.
  - Its tasks follow the levels, as the guide's "Levels" rule says, with one `(**PHASE**)` per iteration, so one phase PR lands each level: `smithy-nupp-rewrite-level-0-1`, `smithy-nupp-rewrite-level-2`, `smithy-nupp-rewrite-level-3`, `smithy-nupp-rewrite-level-4`, `smithy-nupp-rewrite-segment-checkpoint`, which finishes levels 0 to 4, `smithy-nupp-rewrite-level-5`, `smithy-nupp-rewrite-level-6`, `smithy-nupp-rewrite-aws-slice-checkpoint`, which finishes levels 5 and 6, and `smithy-nupp-rewrite-level-7`, which this epic's validate tasks follow. A level's phase holds a design-note task for each folded design row whose first level it is, which writes the note and lands the row's stubs, then the tasks that build every row of the level, each after the design notes and code its row reads, in task order; the code generator's core is a level 2 design. A design whose stubs two or more build tasks use, counted by the build tasks whose `- Uses:` bullet names a package its `- Adds:` bullet adds, or a design with real choices, is instead a component design spec, `smithy-nupp-rewrite-design-<row>`: a writer, a leaf with a `- Writes spec:` bullet, writes it and its stubs in a writer band, `smithy-nupp-rewrite-design-band-<n>`, a `(**PARALLEL**)` phase of writers whose `- Uses:` packages all land in the phases before it, placed right after the last phase that adds them and never before the level phase two before the first level phase it serves, so each design runs at most one level ahead and builds in its own session while the level below it builds; each architecture task that uses its packages has a `- Depends on spec:` bullet for it, so no build starts before the code it uses lands; two bands in a row share a `- Uses:` edge; a design one build task or none uses, with no real choices, stays folded into its level's phase, its note and code reviewed together, as the guide's "Design fold" rule says, and the `rewrite-docs` check passes on the bands. Every package of the `## Levels` table, the code generator's included, sits in a task of its own level's phase, or in the design spec of its row, which the `rewrite-docs` check enforces; only a design's code task may sit in a later level phase of the same band, when its tests need packages built there, such as a mock plugin whose level sits at or below the server protocols', as in Smithy-Java's graph. The segment checkpoint and the AWS slice checkpoint each run an adversarial review wave: fresh agents that wrote none of the code review everything landed so far against the target architecture's rules, split into sections of about 10,000 changed lines with one section reviewer each, at most 4 at once, then one aggregate reviewer of the seams, each capped at 3 rounds, as the guide's "Split reviews" rule says, and the benchmarks run against the saved legacy numbers on the same machine type at the same point; every finding is fixed in that phase's PR, each kind searched across the whole rewrite, a `## Levels` row fix the level-import check prints included; a level move goes in its own spec fix PR on the architecture, `spec-smithy-nupp-rewrite-architecture`; and a new fresh reviewer runs; after a cap only crashes, wrong wire results and security holes still block, and every other open finding becomes a task of the next phase. Neither checkpoint runs the assessment bar, which runs once, in `smithy-nupp-rewrite-validate-architecture`, as the guide's "Assessment bar" rule says; a checkpoint task cites no bar criterion. Both checkpoints also run the acceptance tests of each coverage row due by their levels, through `run_coherence.py`, and fail while one isn't `pass`. The AWS slice checkpoint also walks the coverage record and the design notes' handoffs: each row due by level 6 names a landed task whose acceptance proves it, and each handoff names an open task or the landed one that delivered it; each gap becomes a task of the next phase. Its `## Segment` is a fake protocol call end to end and a dynamic client call on a mock transport; its `## AWS slice` is one real awsJson call from a generated client with SigV4, the credential chain and the AWS endpoint functions, and the same client's call through the mock plugin. Each finish check follows every level it closes, and runs the guide's coherence script and one fresh reviewer of the levels' public interfaces, whose revisions become spec-fix or refactor tasks. Each design-note task, and each writer, lands the stubs of its row's public surface in the same commit, which build. Each task cites the requirements it carries out in an `- Implements:` bullet, each architecture criterion as `AR<n>.<m>`, never in its title, each leaf task has a `- Uses:` bullet, and each component, role and oracle row names one owner row, as the stage guide says.
  - Its `## Quality gates` section names the checks of each tier as exact Nupp commands: local, before review (build, lint and tests of the changed targets under one sanitizer setup or the race detector, the dependency check, the task's oracle cases, and a build cache); PR CI, on Linux and Windows only (the tests of the changed packages and every package that depends on them under every sanitizer setup, with everything on a shared input change, and the oracle vectors' offline manifest check when a PR changes the vectors or the script that fetches them), with the build and dependency caches; the author checks before review, as the guide's `rules.md` "Author checks" says, with the commands of their legs in `rewrite/check.json`'s `author` block (the PR fuzz within 60 seconds each, changed areas first, and test strength); at each checkpoint task and `smithy-nupp-rewrite-validate-tests` (the full suite and every fuzz target within 60 seconds in total, linking the latest nightly mutation result, never running or waiting for one); and nightly (the same, with long fuzz runs and mutation testing against the score bar it sets, never per PR or in a checkpoint). A nightly workflow, on a schedule and `workflow_dispatch` with `fuzz` and `legs` inputs, so a checkpoint runs through it and a failed leg reruns alone, runs the full suite on Linux, Windows and macOS; macOS is never a required check, and a nightly macOS failure opens or updates an issue and blocks no PR. Only a component whose code is macOS-specific adds a macOS PR leg, for its own paths. It also names the spec PR checks, the oracles the rewrite runs (modeled protocol tests, the server-side protocol tests, signing vectors, endpoint tests, the model validation files, the modular credential chain suite, the shared case suites with one row per source the guide's `references/sep-test-cases.md` gives an owner row) with their sources at pinned commits, and the regenerate-and-compare gate for generated code. The foundation's tasks land the oracle runner and its vectors before any protocol, codec, signer, endpoint or model-validation task, and the credential chain's tasks land the credential chain suite's runner before any credential provider task. Each task that implements behavior a shared case suite covers lands that suite's runner, which reads its files from `REWRITE_CASES` at run time and puts every case on the pass list, each case off it with its reason. `rewrite/check.json` holds the local tier's commands, which the commit hook runs on every commit.
- [ ] `smithy-nupp-rewrite-validate` Validate the integrated rewrite (**PHASE**)
  - [ ] `smithy-nupp-rewrite-validate-checks` Run the validation checks side by side (**PARALLEL**)
    - [ ] `smithy-nupp-rewrite-validate-tests` Run the full test and generated-source checks
      - Depends on spec: `smithy-nupp-rewrite-architecture`
      - `rewrite/validation/tests.md` is the output of `.github/rewrite/run_coherence.py rewrite smithy-nupp-rewrite-validate-tests` as written: the build, the full suite and the dependency check of `rewrite/coherence.json`'s `commands`, run once over every level, then its `validate` commands, each test, generated-source and codegen fixture command the design specs name that the full suite doesn't run, with the exact commit and each literal result, and `## Hosted minutes`.
      - Its `## CI legs` is `run_coherence.py --legs`'s output for the nightly workflow dispatched with `fuzz=checkpoint` on the default branch after that commit, each leg's latest result a pass, with the latest nightly long fuzz and mutation results linked as they are.
      - It records every oracle case's result and the trimmed client check's result for C2, and its `## Coverage tests` is `run_coherence.py`'s result, `pass`, `fail`, `skipped` or `missing`, for each coverage record row that isn't excluded, its named tests run alone on that commit; and no `unimplemented` stub body is left in the SDK's source, which the `rewrite-docs` check holds once the report exists.
    - [ ] `smithy-nupp-rewrite-validate-review` Run the last review wave over the whole rewrite
      - Depends on spec: `smithy-nupp-rewrite-architecture`
      - `rewrite/validation/review.md` records, at one commit, the last adversarial review wave over everything the rewrite landed, split into sections of about 10,000 changed lines with pure moves left out, one fresh round per section and one aggregate round of the seams, and one fresh reviewer of every level's public interfaces against the architecture, whose design revisions are under `## Revisions`.
      - `rewrite/validation/review/` holds the wave's record, which the `rewrite-docs` check passes, and every finding has its class; validation fixes nothing.
    - [ ] `smithy-nupp-rewrite-validate-compatibility` Run the compatibility checks
      - Depends on spec: `smithy-nupp-rewrite-architecture`
      - `rewrite/validation/compatibility.md` records each executable check in the architecture's "Compatibility policy" section, the repository and commit it ran against, and its literal result, or `not-run` with the missing tool.
    - [ ] `smithy-nupp-rewrite-validate-floor` Build and test on every platform floor minimum
      - Depends on spec: `smithy-nupp-rewrite-architecture`
      - `rewrite/validation/floor.md` records one build and test run for each toolchain and platform minimum in the assignment, or `not-run` with the missing prerequisite. No other version substitutes for a minimum.
    - [ ] `smithy-nupp-rewrite-validate-architecture` Score the SDK with the guide's assessment
      - Depends on spec: `smithy-nupp-rewrite-architecture`
      - `rewrite/validation/architecture.md` holds the `assessment_bar.py prepare` command and paid-call cap for the owner's terminal run of the old SDK's locked assessment on the validated commit, and links `rewrite/validation/assessment/validate-architecture.md`, the `bar --final` result, with each row as recorded: MUST 100% aligned or a signed-off one-way door, SHOULD at least 90% with a reason per miss, at most 2 Unknown, and each probe clause answered by a passing oracle, as the guide's "Assessment bar" rule says. A hand-run `assess-sdk-architecture` checkpoint is no substitute.
    - [ ] `smithy-nupp-rewrite-validate-performance` Measure performance, memory and lifecycle
      - Depends on spec: `smithy-nupp-rewrite-architecture`
      - `rewrite/validation/performance.md` records latency, allocation rate, retained memory, dependency growth and artifact size against the thresholds in the architecture's "Quality gates" section, with workload, environment and statistic, using only the authorized benchmark scopes.
    - [ ] `smithy-nupp-rewrite-validate-packaging` Install the packages cleanly
      - Depends on spec: `smithy-nupp-rewrite-architecture`
      - `rewrite/validation/packaging.md` records an isolated clean install of each package, its dependency tree and its archive contents.
  - [ ] `smithy-nupp-rewrite-validate-gate` Propose the release gate disposition
    - `rewrite/validation/gate.md` evaluates each required criterion against the other validation reports, the trimmed client check for C2, each row of the final assessment bar in `rewrite/validation/assessment/validate-architecture.md`, whose `Score:` line it quotes, and the last review wave's crash, wire and security findings, each one `rework`, among them, and states `Disposition: advance`, `Disposition: rework` or `Disposition: blocked`. Each other review finding and design revision is a follow-up task, which blocks no release.
    - It proposes `blocked` when the assessment run hasn't finished, when two validation reports validated different code, or when a limitation could change a required criterion. Commits that differ only under `rewrite/` or `specs/` count as the same code.
    - Each unmet criterion names the smallest follow-up task for a spec PR, and each clause of a failed assessment bar row its own task, with its clause ID.
    - Its criteria are the rows of the architecture's release criteria table, at the thresholds the table sets, and no others; a check that didn't run counts as the row's `If skipped` cell says. Each scope item and coverage row is one: a row of `tests.md`'s `## Coverage tests` that is `fail`, `skipped` or `missing` is `rework`, and an excluded scope item needs its `## Open decisions` sign-off instead.
  - [ ] `smithy-nupp-rewrite-validate-process` Report what the loop should fix
    - `rewrite/validation/process.md` holds, in tables: `## Timeline`, one row per phase or PR with its started and landed times in UTC from GitHub, working hours, waits with their cause and review rounds, a time GitHub can't give marked `estimated`, and each downtime, such as a crash or a spent budget, in a row of its own, started from `.github/rewrite/process_timeline.py rewrite` or a timeline the take already keeps; `## Waits`, each wait over 1 hour with the rule or step that caused it and whether it earned the time; `## Review rounds`, each PR's rounds and what each failed round found; `## Late finds`, each problem found at a checkpoint, in validation or after a merge that an earlier check could have caught, naming that check; and `## Proposed fixes`, each a suggestion to the guide or to Avoozl with its evidence.
    - It changes nothing in the guide or Avoozl, holds no credential, internal host or chat transcript, and is no release criterion. The `rewrite-docs` check passes on it.
  - [ ] `smithy-nupp-rewrite-release` Approve the preview release (**MANUAL**)
    - A release owner accepts the gate proposal, puts macOS back on PR CI as a required check once the latest nightly macOS run passes, records sign-off on the validate phase PR, publishes the preview and ticks the task there.
    - Door: one-way: the published preview's packages become public API that users install, and a published version cannot be taken back; macOS becomes a required check that every later PR must pass.
