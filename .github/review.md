# Review addendum: SDK rewrites

Avoozl's one review reads this file at the PR's base. Apply Every PR
to every PR, and the section that fits the PR: Spec PRs for a rewrite
spec, and Code and report PRs for a rewrite task. A PR that does both
gets both.

## Every PR

- Fail a PR whose diff, title, body or commit messages, or whose
  comments, name an internal host, tool, team, path, user name, project or
  other internal system, even in a private repository: it can be
  published or mirrored later. The fix describes the problem in general
  terms.
- Fail any edit to `.github/rewrite/check_hygiene.py` or
  `.github/workflows/hygiene.yml` in a task PR.
- On a later round, for each earlier finding, name the kind of bug it
  found and search the head for other cases of that kind. Fail the round
  when you can see a case still unfixed, or when no fix commit message or
  PR comment lists the kind, what the author searched and the cases
  found. The guide's `rules.md` says this under "When a check fails".
- Split a review of more than about 10,000 changed lines, as the guide's
  `rules.md` says under "Split reviews". Write the split down first:
  sections by package area, about 10,000 changed lines or fewer each.
  Run one fresh section reviewer per section, at most 4 at once, each
  reading only its section and the interfaces it calls, with at most 3
  rounds a section and a new fresh reviewer each round. Then one fresh
  aggregate reviewer merges the findings, drops duplicates and reviews
  only the seams: the public API, the interfaces between sections and
  the MUST rules across them, with at most 3 rounds. After a cap, only a
  crash, a wrong result on the wire or a security hole still fails the
  PR; once it is fixed, the aggregate reviewer checks just that fix.
  Every other open finding passes once a task of the next phase carries
  it with its ID. The review comment lists the sections, the rounds and
  each round's findings. A smaller review stays one reviewer.

### Author checks

The head's `author-checks` run writes a table: each check, its result
(pass, fail or not run), and what it left out, such as differential and
fuzz cases past the 60 second cap, skipped cases and tests it did not
reach. Read it with `gh run list --workflow author-checks.yml --commit
<head> --json databaseId` and `gh run download <run id> -n
author-checks`. Quote the table in the review, or say the head has none.

- Don't re-check what a passing check owns: links and anchors, paths in
  the docs and the body, removed names, history notes, ticked tasks,
  counts, pass lists, regenerated reports, the task graph and level
  phases, declared doors, local paths, process starts in new tests and
  new tests that pass on the base. The checks own them.
- The body checks cover `## One-way doors`, the body's paths and that
  a perf fix's `## Perf fix` table is there. They fail a phase PR body
  with a `## One-way doors` section, since its doors are its tasks'
  `Door:` bullets. Read every other body section, and the table's
  numbers, against the diff.
- Spend the review on what needs a reader: spec intent and missing
  tasks, contradictions between texts, wrong claims in prose about code,
  trust and permission holes, design calls, and wrong results where no
  check reached: each case the cap left out, each skipped case, and code
  no oracle covers.
- A check that failed, didn't run or has no result for this head owns
  nothing: cover its area as before.

## Spec PRs

These rules apply to a PR that adds or changes a rewrite spec: a file under
`specs/` named `<ns>-architecture.md` or `<ns>-design-<area>.md`, where
`<ns>` is the `- Namespace:` of `rewrite/assignment.md`.
They change nothing for other specs. Treat the spec as wrong until the spec
and the cited sources prove otherwise.

### Read first

- Read the rewrite's `rewrite/assignment.md` at `BASE`, or at the
  PR head when this PR adds it. It pins the rewrite guide's commit and,
  with a legacy SDK, the legacy commit. The rewrite guide is the checkout that the `REWRITE_GUIDE` environment
  variable names; read each guide file at the pinned commit with
  `git -C "$REWRITE_GUIDE" show <commit>:<path>`. Without it, stop and
  say so: never guess the guide's location.
- From the guide at that commit, read the stage guide section for this spec
  in `skills/rewrite-sdk/references/stages.md`, and
  `opinionated-target-architecture.md`, `smithy-runtime-contracts.md`,
  `smithy-java-translation.md` and `major-component-contracts.md` under
  `skills/rewrite-sdk/references/`. Read
  `docs/rewrite/playbook/12-preserve-compatibility.md`, the
  `report-breaking-changes` skill and `scripts/lib/breaking_changes.py`.
- Read the set the author must read, as the guide's
  `skills/rewrite-sdk/references/rules.md` says under "Read what you
  build on": the architecture and what the spec's row of `## Component
  specs` names in `Reads`, the parent specs with their landed code
  among it, at `BASE`. Fail a decision, public symbol or area owner that
  differs from theirs unless the spec names the decision it changes and
  links a spec fix PR on the earlier spec.
- Read each Smithy-Java class and interface that `Reads` names, at the
  commit `## Smithy-Java reference mappings` pins, such as with `git show
  <commit>:<path>` in a clone of `https://github.com/smithy-lang/smithy-java`.
  Check the spec's decisions against them. Fail a decision that departs
  from one of them unless the spec records why, and fail a design that
  copies or transpiles one into the target language instead of
  translating it into the language's idiom.
- Read every other earlier rewrite spec and report the PR cites, and the
  `report.md` of any breaking-change report the PR adds. `report.md` is a
  generated summary: the counts by kind and area, and only the breaks
  that need a decision, each with its reason. Judge each of those breaks.
  Don't read the generated `report.json` and `legacy-surface.json`
  beside it: the `rewrite-docs` check and `scripts/rewrite/breaking_changes.py
  validate` judge them. Fail the PR when its body doesn't quote a passing
  `validate` run. Don't read the generated part of `<docs>/migration.md`
  either: the `rewrite-docs` check holds it to the reports. When the PR
  changes the guide's sections that people write, as
  `<ns>-validate-compatibility` does, read them against the new SDK at
  the PR head and fail a step, path, name or default that isn't true of
  it, and a section that repeats the generated part. With a legacy SDK,
  read the legacy SDK at the commit the assignment pins, and the current
  assessment the assignment names, if any.
- For the core model design, also read the guide's
  `docs/rewrite/references/SMITHY_JAVA.md` section "Smithy Model
  Library". For the credential chain design, also read the guide's
  `docs/sources/mcc-items.md`. For the dynamic client and AWS shared
  designs, also read the guide's `docs/sources/program/dynamic-client.md`.
- Read every stub and `.smithy` test model the PR adds, as the design
  spec's `## Files` table lists them.
- Read the `rewrite-docs` check's result at the head. It decides the
  required sections, the legacy surface against the compatibility table
  and `report.json`, the recorded spec hashes, the requirement and
  design-section citations, the `## Files` table and the stub markers.
  Its task lint decides that every requirement and criterion has a task
  citing it, that no task title carries requirement IDs, that the
  architecture is under 1,000 lines, that its `## Levels` table's
  levels follow from its imports, that each `## Component specs` row
  has a kind, a level and a `Reads` cell, follows the specs it reads,
  sits in one finish band when it is a design row, and has a task that
  waits on stubs when it writes a design and on code when it builds,
  that tasks that can run side by side change different
  files, that each module a design adds is in the foundation's
  module list, that each task uses only what its `- Uses:` bullet names
  and an earlier task, a spec it depends on or the head provides, that
  no acceptance line names what a later task adds, and that each
  architecture component, role and oracle row names one owner spec.
  Its graph lint decides that each task names the files it writes,
  that tasks that can run at the same time, in one spec or two, write
  different files and never both need the module list, the dependency
  rules file or one module's build file, that a task that uses a
  component waits on its owner, and that a task that adds a public
  package or a module has a one-way `Door:` bullet and its dependency
  rules line. It also decides that each rule under `## Contracts` has
  a table of cases.
  Never redo those by hand, and never fail the PR for what the check
  passed. Still judge what it can't: that a task's `- Uses:` bullet
  names everything the task builds on, and that each owner spec really
  lands its row.
- Before it is ready, the writer walks this file as a checklist against
  the spec, as the guide's `rules.md` says under "Pre-ready checks".
  That walk decides nothing: review the spec in full.
- On a later round, for each finding the new head fixes, reread the
  Smithy-Java class the spec's `Reads` names for that rule and every
  section of the spec that names the changed rule, the decisions
  summary and stub docs among them, as the guide's `rules.md` says
  under "When a check fails". Fail a fix that one of them now
  contradicts.

### Design rules

- Fail each requirement in the stage guide that the spec doesn't meet,
  meets only in prose, or meets with a placeholder. "Use idiomatic code" or
  "follow Smithy-Java" is not a decision.
- Fail a contradiction with the approved architecture, with another design
  or between two sections of the spec, such as a module's role that a
  decision about that module contradicts.
- Fail a diagram that draws imports in both directions, or that doesn't
  match the tables it draws, such as an edge the module table reverses.
- Fail a count, such as a number of oracle cases, that no command the
  spec quotes beside it produces, and one the command's output at the
  pinned source doesn't match.
- Fail an acceptance line that neither its own task's PR nor an earlier
  task's can prove, such as one that needs a job or script a later task
  adds.
- For each coverage row, ask of the tests its `Tests` cell names: is
  each the right test, and does it drive the in-scope behavior end to
  end through the client pipeline, on the path a user takes? The
  checks run the tests and record the results; whether they are the
  right tests is yours. Fail a test that proves only a part. Event
  stream frames that pass their vectors, with no call that sends and
  receives a stream through the one `ClientPipeline`, fail it; so does
  a credential source no chain slot loads, or a checksum no request or
  response carries.
- Fail an architecture whose coverage record leaves out an obligation
  that applies, as the guide's `rules.md` "Scope and applicability"
  says, or brings one in only because the current assessment's
  repositories have it; that scores `SRA1`–`SRA3` or `C14` as a
  finding; that cuts or narrows a scope item of the assignment with no
  `## Open decisions` entry linking the owner's sign-off; or whose
  exclusion gives no reason or no clear failure.
- Fail an architecture whose release criteria table, in
  `## Quality gates`, leaves out a mandatory criterion of the stage
  guide's "The gate", sets a threshold no validation report measures,
  or leaves open how a skipped check moves the disposition.
- Fail a handoff, a `Not designed here:` line or an `## Open items`
  item, whose named task doesn't deliver that behavior: an open task
  whose acceptance doesn't cover it, or a landed one that didn't
  deliver it. A design that receives such a handoff changes the
  receiving task's acceptance or adds a follow-up task in the same PR.
- A design spec states contracts, not algorithms, as the guide's
  `rules.md` says under "Contracts as cases". For each `### D<n>` under
  `## Contracts`, check that its cases cover the rule's edges, that each
  `Expected` follows from the contract and from the Smithy-Java class
  `Reads` names, and that the stub's doc comment states the same
  contract and errors. Fail a missing edge case, a case whose result is
  wrong, a stub doc that disagrees with a case, and a step-by-step
  algorithm or pseudocode in place of a contract. Never fail a spec for
  leaving how to compute a rule to code.
- Construct one concrete request, such as a retried streaming upload with
  an expired credential, and trace it through the named types and flows.
  Fail the first step where the spec doesn't say what happens. In the
  architecture spec, a step is met when a decision covers it and names
  the design spec that owns its detail.
- The architecture spec is the overall doc, under 1,000 lines, which
  the check enforces. It records decisions, the levels, the verdicts,
  the interfaces, the one-way doors, the cross-layer needs, the design
  spec that owns each major component area, coverage of each invariant
  and capability by ID, and the order of the specs; full signatures,
  symbol lists and each area's detail belong to the design spec that
  owns the area. Never fail an architecture for leaving a signature, a
  symbol list or an area's detail to its design spec.
- Fail an architecture whose `## Levels` comes from Smithy-Java's
  build files instead of the target's own package graph, whose
  `## Cross-layer needs` leaves out a need an upper level puts on a
  lower one, such as streaming members the schema must carry, and whose
  `## Interfaces` leaves out an interface a later level designs
  against.
- Fail a spec that breaks the guide's client and server split: a
  `## Levels` package with no `Side`; an import across the client and
  server sides by anything but the mock plugin; a client protocol with
  no server protocol for the same protocol shape ID, or one built
  outside its client protocol's finish band; a server-protocol
  contract that resolves the operation from a request; a server or mock
  export beyond the server-protocol contract, the mock plugin's entry
  point and the provider's one function that hands the mock its server
  protocols, or a server protocol, their shared base or request
  deserialization left public; a generic mock that imports a provider
  package; a mock that needs code generation beyond the client's, or
  that hands the client a parsed result instead of an HTTP response
  through the server protocol; a public server-direction export, such
  as a request deserializer, in a shared package; no server-side
  protocol tests oracle;
  and a public server or mock package name the `## One-way doors`
  section doesn't list. Fail any part of a service framework: a listener, a
  transport server or a Netty-like runtime, an orchestrator, a handler or
  operation-implementation API, routing, server codegen of service
  stubs, a validation framework, server middleware, or a hook, option,
  export or package kept for one.
- Fail a package that breaks the guide's package boundaries: a package
  with no separate dependency direction, no public contract others
  build on and no shared, client or server boundary, which should be
  folded in or made internal; a package named for a Smithy-Java module
  whose scope it doesn't match; a public package that reuses a standard
  library package name, such as Go's `io` or `http`; legacy code moved
  as an implementation detail and left public; two packages that hold
  the same type, such as two credentials packages; and a public
  package `## One-way doors` doesn't list. Each break is a finding.
- Fail an `## Invocation model` whose case isn't the one the
  assignment's `- Invocation model:` line names, as the guide's
  `rules.md` "Invocation model" says: an async API or a wrapper package
  that only runs a blocking call on a thread or goroutine in a
  blocking-only language; a sync API or sync-over-async in an
  async-only one; and in a split, I/O, a sleep or a runtime type in the
  shared core, or serde, a protocol, signing, endpoints, a retry
  decision or an interceptor written once per form. Fail a
  concurrency design that adds a package or skips the test of bounded,
  cancel-safe calls that leave nothing running.
- In a Java rewrite, fail any re-implementation of a Smithy-Java
  capability, a `## Levels` row Smithy-Java covers that builds its own
  package instead of naming the Smithy-Java module it uses, and a
  workaround for a Smithy-Java gap instead of a blocked task naming the
  upstream change, as the guide's `rules.md` "Java builds on
  Smithy-Java" says.
- A design spec has no line cap: it owns one area, or a merged group
  of thin areas, across the levels of one finish band. Never fail a
  design for its length or for spanning its band's levels. Fail an
  order that runs a package before one it imports. Specs whose rows
  start at the same level are written side by side.
- In the architecture, fail a `design` row that adds no public interface
  other rows design against, has no real choices and has no design
  trial: it is a `note` or `build` row. Fail a `keep` or `adapt` move,
  a close port of a Smithy-Java module, a small helper, or an area an
  outside suite or standard fixes, such as signing, a protocol, a
  codec, endpoint functions, pagination, waiters or retries, that is
  not a `build` row, unless an `adapt` changes a public interface other
  rows design against. Fail a `design` row for an area no other row
  designs against: that is a `note` row. Fail separate rows for
  thin areas the guide's "Component specs" rule merges, and a `Reads`
  cell that leaves out an architecture heading, Smithy-Java module, key
  Smithy-Java class or interface, oracle suite or parent spec the row's
  author needs, or names a class path that doesn't exist at the pinned
  commit.
- In the architecture, fail a `## Component specs` row, other than a
  `validate` row, whose verdict isn't `keep`, `adapt` or `rewrite` with
  evidence, and one that differs from `<docs>/reuse/verdicts.md`
  without a decision that cites new evidence. Fail a fit claim that
  contradicts the clause outcomes `verdicts.md` carries from the current
  assessment without saying why. Fail a `keep` whose
  legacy part doesn't fit the target architecture on every point the
  guide's "Reuse verdicts" rule lists, such as one that keeps the
  legacy middleware stack instead of the one `ClientPipeline`, and a
  `keep` that doesn't name what it checked. Fail a `rewrite` of a
  legacy part that fits with no stated reason, and a verdict that lets
  performance outweigh a real mismatch on fit. Fail a `keep` or `adapt`
  row whose `Reads` doesn't name the legacy code paths first.
- In an `adapt` design spec, fail stubs that don't start from the
  legacy signatures its `Reads` names, and a spec that changes a legacy
  signature without recording why.
- Fail a runtime or generator not written in the assignment's language, or
  a generator that doesn't emit it. A JVM generator that emits the target
  language is a finding.
- Fail a deviation from the opinionated defaults without a decision,
  rationale, rejected alternative, consequence and validation.
- Smithy-Java is the reference implementation and wins every conflict with
  other reference material: SEPs, the SRA, client guidance and other
  SDKs. Fail a design that departs from Smithy-Java unless the
  architecture's decisions record one of three reasons with its evidence:
  a bug, such as a failing conformance test or a confirmed bug; a missing
  feature; or a form the target language needs for the same intent.
  Never fail a design for following Smithy-Java over a SEP or the SRA.
  The guide's modular credential chain requirements, `MCC1`–`MCC19`,
  count as accepted: where Smithy-Java lacks one, that is a missing
  feature, and the requirement holds.
- In the core model design, fail a model library that skips any of the eight
  parts in the guide's opinionated architecture, "Model and schema": the
  `ModelAssembler`, shapes and traits with unknown traits kept as node
  values, `Node` values, `ValidationEvent` and `Validator`, the
  structural checks that the assembler always applies and a result that
  holds the model and its events, `KnowledgeIndex`, and the
  shape-to-`Schema` converter. Fail a second loader, such as a direct JSON-to-schema path
  or a custom loading adapter. Never fail one for leaving an IDL parser,
  selectors or metadata-configured validators for later, or for leaving
  value validation to Smithy, and fail one whose types or signatures
  rule them out.
- Fail a design that treats the dynamic client as a prototype: one that
  keeps it out of the first release, makes it non-public, or plans to
  replace it rather than extend it.
- In the dynamic client and AWS shared designs, fail one that leaves out
  a MUST of the guide's `docs/sources/program/dynamic-client.md`, or one
  of its `DC-1` to `DC-58` cases, except where the guide's endpoint rule
  is stricter. Fail one that offers a plugin to every client when the
  plugin doesn't check the client's service, model or configuration, has no customization claims, no critical-fails and
  non-critical-warns check, no exact-ID waiver or no checking switch,
  forces a feature's auxiliary operation into the generated surface, or
  lets a feature install without its required indirection. Fail one
  whose dynamic calls do not carry the `DYNAMIC_CLIENT` business metric
  and the model's publication date, or whose date can change a semantic
  part of the request.
- In the credential chain design, fail one that leaves
  out the modular credential chain or any item `MCC1` to `MCC19`, and
  one whose tasks don't land the modular credential chain suite's
  runner before any credential provider task.
- Fail an architecture whose "Code generation" section doesn't name how
  a trimmed client is built (C2), and a generated-clients design with
  no task that builds one from a two-operation projection and lands the
  guide's trimmed client check in PR CI, or whose first tasks don't
  generate the AWS slice's client.
- Fail names that replace the established Smithy vocabulary.
  `PipelineMachine`, `EndpointProgram`, `CompiledEndpointResolver`,
  `HttpBindingPlan`, `SchemaExtensionCache` and similar inventions are findings outside a
  rejected-alternatives section.
- Fail a task that the review couldn't check without inventing
  criteria, and a task whose order lets it build on code no earlier task or
  merged spec provides.
- In the architecture spec, fail a major component area that doesn't
  belong to exactly one row of `## Component specs`, or to rows that
  each name the part they own. Fail tasks that don't follow the stage
  guide's iterations: a design task that waits on code or a checkpoint,
  or that sits before a design whose stubs it uses; a build of level 5
  or 6 before `<ns>-segment-checkpoint`, or of level 7 before
  `<ns>-aws-slice-checkpoint`; a finish check that doesn't wait on every
  design spec of the levels it closes; and a last phase other than
  `<ns>-level-7`. Fail a design note kept in a phase of its own that
  fewer than two build tasks use, and a design two or more build tasks
  use that is folded into a level's phase, counting the build tasks
  whose `- Uses:` bullet names a package its `- Adds:` bullet adds;
  fail a writer band out of `- Uses:` order, one that runs more than one
  level ahead of the builds it serves, and two bands in a row with no
  edge, as the guide's `rules.md` "Design fold" says. Fail a code
  generator core designed later than level 2. Fail a `## Segment` that isn't a fake protocol call end to
  end and a dynamic client call on a mock transport, and an
  `## AWS slice` that isn't one real awsJson call from a generated
  client with SigV4, the credential chain and the AWS endpoint
  functions, plus the same client's call through the mock plugin with
  a queued output and a queued modeled error.
- When the stage guide names an oracle for a role (modeled protocol
  tests, the server-side protocol tests, signing vectors, endpoint
  tests, the legacy wire differential, the model validation files,
  the modular credential chain suite, the shared case suites),
  fail a design that names no oracle cases for that role. Fail a design
  whose roles implement behavior a shared case suite covers, as the
  guide's `references/sep-test-cases.md` lists by owner row, and whose
  `## Oracles` doesn't name that suite's sources, or, for behavior with
  no shipped cases, the MUST clauses its tests prove. Never fail a
  design for leaving to a named oracle a wire detail that the oracle's
  cases pin, and fail one that restates such a detail in prose.
- In the foundation spec, fail a PR CI or nightly job that runs code
  jobs on drafts, decides draft from `github.event.pull_request.draft`
  rather than the PR's live state, lacks `ready_for_review`, keeps a
  PR's stale runs, has a job with no `timeout-minutes`, runs the code
  suite on a text-only PR or leaves a required check unreported there,
  tests more than the changed packages and their dependents per PR
  without a shared input changing, leaves the full suite out of the
  nightly job, or caches no build or dependencies. Fail a nightly job
  without the `fuzz` and `legs` `workflow_dispatch` inputs, whose `fuzz=checkpoint`
  run fuzzes for more than 60 seconds in total, or whose `legs` input
  can't run one failed leg alone, as the guide's "Failed legs" says.
- In the foundation spec, fail an oracle runner that doesn't drive
  protocol, signing and endpoint cases through the dynamic client and the
  one `ClientPipeline`, or model cases through the `ModelAssembler`, and
  oracle tasks that come after any protocol, codec, signer, endpoint or
  model-validation task.

### Stub code

A design PR lands the public surface it designs as stubs: source whose
bodies only fail with a plain `unimplemented`. Review them as design
and as one-way doors, not as code a compiler checks.

- Judge each stub's package and file, which types, functions and methods
  exist, their names, visibility and receivers, the dependency edges its
  imports add, and whether each doc comment's behavior, errors and
  lifecycle match the spec's prose. Every exported name is a public
  surface: fail one the design doesn't need, and one the architecture
  doesn't place in that component.
- Don't check what the compiler and the check decide: syntax, that names
  resolve, that signatures agree across files, import cycles or that a
  task's `- Replaces` bullet names each stub file. Read the stub build and model validation output the PR body
  quotes, and fail the PR when either is missing or didn't pass at the
  head.
- Fail a stub body that does anything but fail with
  a plain `unimplemented`, a package-level value that calls a stub,
  a stub that declares a private helper, a doc comment that names a
  rewrite-process thing such as a level, task or spec, and
  spec prose that restates a signature its stub gives.

### Compatibility rules

- The `rewrite-docs` check holds every legacy symbol to a row of the
  compatibility table, and every changed row to a `report.json` break.
  Judge each row's category: preserve, adapt, automate, document or
  remove.
- The spec's "Breaking changes from previous version" section names its
  `report.md` and lists only the breaks that `report.md` says need a
  decision, each with its reason, a short before and after, and a `keep`
  or `soften` recommendation. Every other break's full entry lives in the
  generated `report.json`; never fail the spec for leaving it out of the
  section. Fail a listed entry that bundles separately breaking APIs,
  types, configuration keys, environment variables, error types or
  behaviors, and a listed recommendation the reason doesn't support.
- Each chapter 12 behavior is marked committed or not committed: defaults,
  retries, endpoint precedence, credential sources, streams, pagination,
  checksums, request metadata, protocol selection and document coercion.
- Generated service clients depend on the shared runtime by range, never an
  exact pin (A13), and each versioning unit says which component carries a
  break.
- Every choice fits the assignment's platform floor. A feature unavailable
  at a listed minimum is a finding unless the spec records the floor raise
  as an owner decision.
- Each kind of future addition (operations, members, errors, enum values,
  union variants and extension-point methods) has a mechanism that keeps it
  non-breaking.
- Pick one `preserve` row of the compatibility table, read its symbols
  in the legacy source, and report whether the design keeps their
  behavior.

Report each finding with the file, line, the requirement or source it
violates and the smallest correction. Don't ask for subjective rewording.
Pass only when you can't construct a failing case for any required section.

### Copied diagnosis

When the PR that adds the epic spec `<ns>.md` also adds
`rewrite/diagnosis/`, the assignment names the legacy baseline
those reports were copied from, and the guide reviewed them when it saved
the baseline. Don't review them again. Run
`python3 "$REWRITE_GUIDE/scripts/rewrite/rewrite_baseline.py" verify --tracker-root .
--docs rewrite --legacy <legacy repository>@<legacy commit>`
and fail the PR on any difference it prints.

## Code and report PRs

These rules apply to a PR that works a rewrite task: a phase PR whose
`<!-- spec-phase:PATH phase:PHASE -->` marker names `<ns>.md`,
`<ns>-architecture.md` or `<ns>-design-<area>.md` under `specs/`, where
`<ns>` is the `- Namespace:` of
`rewrite/assignment.md`. A design note under `rewrite/design/` in a
level's phase PR is held to the Spec PRs section's design rules, as a
design spec would be, and the code after it in the same PR to these
rules. They change nothing for other
PRs. Assume the change is wrong until you have tried to break it.

### Read first

- Read the rewrite's `rewrite/assignment.md` from the tracker's
  default branch. It pins the rewrite guide's commit, the legacy SDK
  commit, the platform floor and the authorizations. The rewrite guide is the checkout that the `REWRITE_GUIDE` environment
  variable names; read each guide file at the pinned commit with
  `git -C "$REWRITE_GUIDE" show <commit>:<path>`. Without it, stop and
  say so: never guess the guide's location.
- From the guide at that commit, read the task's section of
  `skills/rewrite-sdk/references/stages.md`.
- For a code PR, also read the approved architecture spec, the component
  design spec the task belongs to and the design sections the task cites,
  or for a build task what its row's `Reads` names in `## Component
  specs`, and `smithy-runtime-contracts.md`, `smithy-java-translation.md` and
  `major-component-contracts.md` under `skills/rewrite-sdk/references/` at
  the guide commit. Read the repository's contributor and style guides,
  linters and formatters.

### Every rewrite PR

- Fail a change to a test, expectation, threshold or fixture made only to
  pass, and any edit to `.github/rewrite/check_rewrite_docs.py`,
  `.github/rewrite/check_moved_imports.py`,
  `.github/workflows/rewrite-docs.yml`, `.github/rewrite/check_perf.py`,
  `.github/workflows/perf.yml`, an author check script
  (`author_checks.py`, `check_pr.py`, `check_tables.py`,
  `run_capped.py`, `check_test_strength.py`),
  `.github/workflows/author-checks.yml`, the `"checks"` list, a cap or a
  timeout in a rewrite's `check.json`, or the margin or run rules in a
  rewrite's `perf-gate.json` in a task PR. A task PR may set an author
  leg's commands and add a differential skip that names its fix task; the
  foundation's PR CI task may also add its language's toolchain step to
  `author-checks.yml` and an import reader to `check_moved_imports.py`. The reuse diagnosis sets
  `benchmarks`, `runner`, `toolchain_command`, `legacy.command` and any `env`;
  the foundation's benchmark task sets only `command`. Fail any PR
  that edits or deletes a file under a rewrite's `reuse/benchmarks/`;
  adding one is fine.
- Fail work outside the task's acceptance, and a design choice that the
  approved architecture or design specs don't make. The fix for either is a
  spec PR, not this one.
- Fail live AWS calls, cost-bearing benchmarks, developer credentials or
  publication that `assignment.md` doesn't authorize.
- Read the head's CI results. Run a suite yourself only to reproduce a
  failure you report. An acceptance line that a command proves is unmet
  on a head with no passing result for that command.

### Reports

For a PR that adds or changes a report under `rewrite/`: a diagnosis,
a breaking-change report, a validation report or a gate proposal. Assume each
claim is overstated until you check its source.

- Each claim cites a repository path at a pinned commit, a stable evidence
  ID, a command with its literal output, or an artifact in the PR. Open a
  sample of at least five citations and confirm they say what the report
  says.
- Observations are separate from hypotheses, and each open question names
  the evidence that would settle it.
- Results keep their original meaning. An unavailable environment or a
  skipped command is not a pass.
- A focused check, benchmark or fixture isn't generalized beyond what it
  measured.
- Validation reports name the exact commit they checked. A gate proposal refuses `advance` when two reports validated
  different code; run `git diff --stat A B` between the named commits and
  ignore only `rewrite/` and `specs/`.
- A gate proposal evaluates each required criterion separately. An optional
  success doesn't offset a failed required criterion, and a limitation that
  could change a required criterion makes the disposition `blocked`.
- A gate proposal's criteria are the rows of the architecture's release
  criteria table, at its thresholds. Fail a gate that adds, drops or
  relaxes a criterion, or counts a check that didn't run otherwise than
  the row's `If skipped` cell says.
- A validation or gate report records a failed SDK command as a result. Fail
  a report PR that edits SDK code.
- `validation/architecture.md` holds the `assessment_bar.py prepare`
  command and its paid-call cap, and links
  `validation/assessment/validate-architecture.md`, `bar --final`'s output
  as written at the validated commit, after the owner's run finished. A
  failed row is a result there; the gate proposal makes it `rework`. Fail
  a `one-way door` gap whose linked decision isn't the owner's, and a
  SHOULD `miss` whose reason doesn't say why. Fail a hand-run
  `assess-sdk-architecture` checkpoint offered in its place.
- A gate proposal quotes the bar's `Score:` line in `## Criteria`, and is
  `blocked` while the bar has no result.
- `validation/review.md` records the last review wave and the fresh
  interface reviewer at the commit it names. Fail a section of
  `review/split.md` that isn't one package area or counts a pure move,
  a reviewer who wrote code under review, a second round, a fix commit
  in the validation PR, and a finding or revision rewritten after its
  reviewer wrote it.
- `validation/process.md`, the process report, needs no `## Commits`:
  it reports the take, not a commit. Fail one that edits the guide,
  Avoozl or SDK code, holds a credential, an internal host or a chat
  transcript, gives a time that GitHub shows otherwise without marking it
  `estimated`, or proposes a fix with no evidence.

### Coherence reports

For a coherence check's report: `segment.md` or `aws-slice.md` under
`rewrite/validation/`. Apply this section instead of
Reports. For `tests.md`, apply its first and third bullets to the
sections `run_coherence.py` writes, and Reports to the rest. Don't review its content: the fresh
reviewer's revisions are not yours to judge, and each revision's fix PR
gets its own review. Fail the report only when:

- `## Commits`, `## Commands` and `## Results` aren't the output of
  `.github/rewrite/run_coherence.py` as written, at the commit
  `## Commits` names, such as a command the script didn't run or a
  result edited by hand;
- with a legacy SDK, an Area done or Slice check run that the guide's
  "Performance gate" puts in this check is missing from the script's
  output;
- `## CI legs` isn't the output of `run_coherence.py --legs` as
  written; a leg's latest result is not a pass; a run after a fix
  commit skips a leg whose code the fix touches;
- a `### V<n>` under `## Revisions` names no spec-fix or refactor task
  or spec PR, or a failed command has no revision;
- in the segment or AWS slice checkpoint, a criterion of the stage
  guide's checkpoint section has no result line;
- `## Coverage tests` isn't `run_coherence.py`'s output as written, at
  the commit `## Commits` names. The `rewrite-docs` check holds each
  row to the coverage record's tests and its `Result` to the worst of
  them, and a row that isn't `pass` to a revision;
- in the AWS slice checkpoint, a coverage record row due by level 6 has
  no landed task whose acceptance proves it, or a design's handoff names
  a task that is neither open nor delivered it, and no next-phase task
  carries the gap;
- in the segment or AWS slice checkpoint, the report runs the
  assessment or cites an assessment bar result: only
  `validate-architecture` runs it, as the guide's "Assessment bar" rule
  says; or
- in a checkpoint's review wave record, `<report>-review/`, a section of
  `split.md` isn't one package area, its line count isn't the change's,
  or a section round reviews code outside its section and the
  interfaces it calls. The `rewrite-docs` check holds the rest: the round
  caps, the fresh reviewers, the fixes, the blocker check and the
  leftover tasks.

### Reuse diagnosis

For a PR that adds or changes `rewrite/reuse/`, besides the
report rules.

- Fail a section with no legacy code path at the legacy commit, and a
  verdict whose evidence doesn't weigh fit with the target architecture
  first, then the tradeoffs, then performance.
- When the assignment names a current assessment, fail a fit claim that
  ignores the outcome of a clause the section's areas serve, or
  contradicts it, without saying why from the legacy code at the legacy
  commit. Fail a `- Clauses:` bullet that leaves out a clause those
  areas plainly serve, or whose outcome or citations differ from the
  assessment's clause outcomes. Fail an `unknown`, a citation of the
  legacy repository at another commit, or a `prior-outcome:`-only clause
  used as fit evidence without a recheck in `## Rechecked clauses`, and
  a recheck of a clause none of those reasons covers. Fail a verdict
  that an outcome alone decides: a `satisfied` clause still leaves the
  other fit points, the tradeoffs and performance to weigh.
- When the assignment's current assessment is `none`, fail a
  `verdicts.md` that doesn't say so, or that cites an assessment as fit
  evidence.
- Fail a `keep` that doesn't name what it checked for each fit point,
  or whose legacy part misses one; a `rewrite` of a part that fits with
  no reason; and a verdict that lets performance outweigh a real
  mismatch on fit.
- Fail a hot area the legacy SDK has, among the core schema, codecs,
  protocols, HTTP bindings, SigV4, endpoints, the core client, HTTP,
  the slice call and startup, with no benchmark in `perf-gate.json`; a
  startup set without one small and one large service, or whose IDs
  aren't `"kind": "startup"` on the generated clients row; a benchmark
  for an area that isn't hot; a benchmark whose `area` isn't one row
  of the default component specs or `slice`; and a benchmark added to
  the legacy code instead of under `rewrite/reuse/bench/`.
- Fail a Baseline with no legacy entry under `reuse/benchmarks/` that
  matches its machine and legacy commit for the selected IDs, or with a
  new one that lacks the machine key, the
  legacy commit, the command, the load before the runs, the date, or
  a median and spread over at least 5 runs per ID.

### Code

For a PR that changes SDK code. Every such PR gets this review before
it merges, at the weight the guide's `rules.md` sets under "Review
weight":

- Moved legacy code gets no review. Run `python3
  .github/rewrite/check_moved_imports.py --legacy legacy --specs specs
  --moves <base>` at the PR's head, with the PR's base commit, and skip
  exactly the files its `pure move` rows name: each matches the legacy
  file its spec moves byte for byte but for the import paths and the
  package clause the guide's `rules.md` "Pure moves" allows. Fail a PR
  body whose quoted output differs from yours. Every `review` row is
  new code to you, whatever its `Moves` bullet says.
- A `keep` move, or the move step of an `adapt` row, gets one light
  review of the rest: each `review` row's file, each moved path against
  its `Moves` bullet, the imports against the `### Moved code` table,
  the wiring into the one `ClientPipeline` and the oracle cases the
  acceptance names. Don't review the moved bodies' design.
- A `note` row's PR carries its code and the design note in the
  package's own doc, and gets one review of both. Fail a note decision
  another row designs against: the row is then `design`.
- Every other code PR gets every rule below.

#### Conventions

- Check package and module layout, naming, visibility and dependency
  direction; the value, construction, polymorphism, error, cleanup, async
  and cancellation idioms the architecture's idiom profile selected; and
  public signatures, typing, documentation and compatibility conventions.
- Check which code is generated and which is handwritten. Generated code
  changes through the generator: fail a hand-edited generated file or
  fixture. From the first generator task on, fail a head whose CI
  doesn't regenerate every checked-in generated file and fail on a
  difference, or doesn't run the generator twice and compare the bytes.
- Fail runtime or generator source outside the assignment's language, and a
  JVM-hosted generator or a wrapper around one.
- Fail literal Java translations, needless abstraction, duplicated
  capability models and non-idiomatic synchronization or lifecycle APIs.
- Fail language or library features unavailable at any platform floor
  minimum in the assignment.
- Run the repository's formatter and linter in check mode, or read their CI
  results. Don't ask for rewrites with no maintainability, compatibility or
  architecture consequence.

#### Correctness and performance

- For each acceptance line, find the test that proves it. A line proved
  only by the happy path is unmet.
- For each oracle case the task's acceptance names, find its result in
  the head's CI. A named case that is skipped, filtered out, missing
  from the pass list, or run through a path the generated or dynamic
  client doesn't use is unmet. Fail a case removed from the pass list
  without a spec revision.
- For a task that implements behavior a shared case suite covers, fail
  it when it lands no runner for a source the guide's
  `references/sep-test-cases.md` gives its row to run; when the runner
  reads a copy of the cases in the tracker instead of the files under
  `REWRITE_CASES`; when it starts a process per case or uses a
  test-only path; when a case is off the pass list with no reason, or a
  reason that doesn't hold; when a CI case without the checkout reports a
  pass; when the runner passes the local check without `REWRITE_CASES`
  while `check.json` sets `REWRITE_CASES_REQUIRED`; or when the PR body
  doesn't quote the local run's pass, skip and `not-run` counts per
  source, or every count is `not-run`. For behavior with no shipped
  cases, fail a MUST clause of its source with no test that names it.
- Fail a special case keyed to a test input: a branch on a case ID, an
  operation or member name from a test model, or a literal from a
  vector. Fail an example whose `// Output:` comment, or the language's
  equivalent, the code can't produce for a user.
- Try error paths, retries, state transitions, cleanup, cancellation,
  concurrency, streaming, abandonment, saturation, malformed input and
  generated or dynamic boundaries. Write down one input per area that you
  expect to fail, then check whether the code or a test handles it.
- Look for unbounded queues, caches, pools or buffers, extra copies and
  allocations on hot paths, blocking calls on async paths, lock contention,
  and resources that outlive their owner.
- Check parsing, redaction, credentials, proxies, TLS and signing when the
  change touches them, and that the change keeps the architecture's
  compatibility policy.
- For a decoder or parser, fail: a number changed silently, such as a
  big decimal rounded or truncated; work that depends on an exponent's
  size rather than the input's length; equal values that get different
  verdicts by spelling or precision; an allocation sized by an untrusted
  length before that length is checked; a nesting depth with no limit or
  an off-by-one at it; and invalid UTF-8, duplicate keys, nil or typed
  nil, or a race that no test tries; a value the codec reads that it
  can't write back, and read and write limits that differ; and a
  timestamp with no range bound in either direction. Each decoder has a
  fuzz target.
- For transport and stream code, try a typed-nil sink or signer, a
  drain or close from another goroutine or thread, a length at the
  integer maximum, an HTTP/1.0 response without keep-alive offered for
  reuse, an HTTP/2 body whose length differs from `content-length`, and
  two callers dialing one host at once.
- Treat a performance claim without a reproducible measurement as unproven.
- With a legacy SDK, fail a command or benchmark change that lowers how
  much of a benchmark it measures, such as one that skips the ID's
  workload, and a benchmark command that pins its tool's CPUs, count or
  time with fixed flags instead of reading the `BENCH_*` settings in
  `perf-gate.json`'s `env`.
- In the design spec of a `rewrite` row for the core schema, endpoints,
  the core client, HTTP or HTTP bindings, fail a PR with no Design
  trial: a prototype
  under `rewrite/trials/<area>/`, its `perf.json`, the
  `--out` report of `check_perf.py --area <row> --command`, and the result in the
  spec's `## Tests`. Fail one whose trial misses the margin, and a core
  schema trial that doesn't also run the startup IDs.
- Fail a schema or generator design that builds schemas for unused
  services or shapes when the SDK or one client loads, such as an
  eager whole-SDK or whole-service build at import or startup; one
  that doesn't name its schema form and why; and one that skips static
  data where the compiler lays it out (Go, Rust, C, C++). Fail an init
  allocation only where the legacy SDK has zero.
- Fail a codec, parser and transport design that copies without reason
  across codecs, transports and body handling alike. Zero copy is not
  required: one copy, a copy of a direct buffer or a copy with a stated
  reason never fails it.
- Fail a speedup that adds public API without a gain the gate measures
  at the bar in the guide's "Speedups and public API", a small,
  documented API, and a one-way door in its design spec.
- Fail a PR that fixes a speed failure from a design trial, a
  checkpoint or validation when its body doesn't start with
  `<!-- perf-fix -->` and a `## Perf fix` table from `check_perf.py
  --before --summary`, or when the table lacks an ID the PR fixes or
  touches, or still shows `fail` for an ID it fixes. Numbers in prose
  don't count. Fail a table whose before and after ran on another
  machine, with other settings or with another command, such as a
  design trial's fix run without its prototype's `--command`, with no
  reason in the body.
- In `validate-performance`, fail a report whose table doesn't hold
  every benchmark in `perf-gate.json`, old against new, from
  `check_perf.py --all`, or that doesn't commit that run's
  `--out` results as `validation/performance-perf.json`.
- For a `keep` or `adapt` row, fail a task that rewrites what the row
  keeps, and a moved file that drops its license header or the
  legacy path its `Moves` bullet names.
- Fail a PR that changes a file under `legacy/`, or new code outside
  the wire differential's own module and the docs folder's legacy benchmark harness that imports the legacy SDK; the
  `rewrite-docs` workflow's checks fail both. The one exception is the
  validate phase PR, which at `<ns>-release` deletes the whole folder and sets the `moved imports`
  step of `check.json` back to `null`, which the workflow lets through.

#### Architecture conformance

Trace every public surface, generated output, cross-component contract
and dependency edge the PR adds to the design that defines it. Private
helper files, private symbols and their boundaries, and test files and
test names are the builder's, and never fail for being unnamed. Fail:

- a public surface, generated output, cross-component contract or
  dependency edge that no design names, and design symbols the task
  should deliver but doesn't;
- an internal type that leaks through a public one, such as a returned
  value whose concrete type is private;
- a change to a stub's signature that no merged spec revision made, and
  a stub body in a file this task's `- Replaces` bullet names that the
  PR leaves;
- a change to the architecture's `## Levels` table in a code or phase
  PR other than a row fix the level-import check prints, which Avoozl's
  `rules.md` "Check-printed spec fixes" checks: its own commit right
  before the commit whose code needs it, with cells that match the
  rerun;
- a level move outside its own spec fix PR on the architecture;
- dependency edges the architecture forbids, such as the generic runtime
  depending on a provider, a generated service or a compatibility facade;
- an import across the client and server sides outside the mock
  plugin; a public export on the server or mock side that the mock
  plugin doesn't need; and any part of a service framework, or a hook,
  option or export kept for one;
- a package the guide's package boundaries reject: one with no reason
  to exist, a standard library name, a module, package or public type
  named for the algorithm or data structure behind it (a BDD or a
  tree) instead of the capability, a public legacy copy of an
  implementation detail, or a type another package already holds;
- code, a comment, a doc comment, a test name, an error or log message
  or generated output that names a rewrite-process thing the
  `rewrite-docs` check can't match, such as a phase, a stage, a gate,
  a spec or the guide in prose, as the guide's `rules.md` "No process
  in code" says. Ask: would a reader who never saw the rewrite
  understand this comment? A comment that says where the code sits in
  the rewrite instead of what it does and why fails, and so does a
  check of the rewrite's process placed in an SDK package;
- a second capability model: generated, dynamic, sync or async paths with
  their own protocol, retry, auth, endpoint or error semantics;
- a public API that doesn't match the assignment's invocation case: an
  async API or a blocking-call wrapper package in a blocking-only
  language, a sync API or sync-over-async in an async-only one, and in
  a split any I/O, sleep or runtime type in the shared sans-I/O core;
- in a Java rewrite, code that re-implements a Smithy-Java capability
  or works around a Smithy-Java gap instead of depending on its
  published module;
- a second model loader: any path to schemas other than the
  `ModelAssembler` and the one converter, or codegen's generated schemas;
- bypassed pipeline phases, reused attempt state, hidden transport retries,
  signing before final endpoint resolution, request-time external config
  reads, leaked implementation exceptions and high-cardinality telemetry;
- serde or HTTP binding metadata cached outside schema extensions, a single
  combined HTTP binding extension, or HTTP routing inside a body codec;
- serde or binding metadata that loaded and generated schemas reach through
  different extension keys, providers or lookups;
- endpoint resolution that breaks `C4` or the guide's Endpoints design
  page, `docs/target-architecture/endpoints.md`: an SDK that can't read
  the `smithy.rules#endpointBdd` trait; no resolver that
  evaluates the `endpointBdd` trait directly, or a dynamic client that
  does not use it by default; a resolver of the `endpointBdd` trait
  other than the BDD-trait resolver and private generated resolver
  code; one that doesn't start from the one front end's expression IR,
  or a second compiler;
  a BDD-trait resolver that compiles every expression when it's
  created; a front end that compares `""` or `"{Region}"` other than as
  that page's test cases say; a generated resolver that
  adds public types, uses another interface, has no speed evidence on the
  endpoint test suite, exceeds the architecture's `Endpoint resolver size
  budget`, or can't be switched back to the BDD-trait resolver without a
  public API change; resolvers of the `endpointBdd` trait with their own function implementations, or any
  resolver off the endpoint rule test suites; invocation that differs
  between resolvers; a model with no `endpointBdd` trait that fails
  without an error naming the missing trait; provider branches inside a
  resolver; or evaluator pooling without a bounded, measured, reset-safe
  design;
- in a build task, a contract another spec would design against, an
  export or module no `Door:` bullet names, or an oracle case its
  acceptance names that isn't on the pass list;
- invented names for established Smithy concepts; and
- a selected major component area reduced to a marker interface or missing
  its failure, lifecycle or performance tests.

Report each finding with the file, line, the failing input or the contract
it violates, and the smallest correction. A design gap the task can't
resolve is a finding that names the spec to revise.
