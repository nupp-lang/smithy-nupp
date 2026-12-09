# Review addendum: SDK rewrites

Avoozl's one review reads this file at the PR's base. Apply the
section that fits the PR: Spec PRs for a rewrite spec, and Code and
report PRs for a rewrite task. A PR that does both gets both.

## Spec PRs

These rules apply to a PR that adds or changes a rewrite spec: a file under
`specs/` named `<ns>-architecture.md` or `<ns>-design-<area>.md`, where
`<ns>` names a rewrite folder `rewrites/<ns>/` with an `assignment.md`.
They change nothing for other specs. Treat the spec as wrong until the spec
and the cited sources prove otherwise.

### Read first

- Read the rewrite's `rewrites/<ns>/assignment.md` at `BASE`, or at the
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
- Read every earlier rewrite spec and report the PR cites, and the
  `report.md` of any breaking-change report the PR adds. `report.md` is a
  generated summary: the counts by kind and area, and only the breaks
  that need a decision, each with its reason. Judge each of those breaks.
  Its `report.json` is the full generated list that
  `scripts/breaking_changes.py validate` checks and the `rewrite-docs`
  check compares with `report.md`; don't read it, and fail the PR when its
  body doesn't quote a passing `validate` run. With a legacy SDK, read the
  legacy SDK at the commit the assignment pins, and the current
  assessment the assignment names, if any.
- Read every stub and `.smithy` test model the PR adds, as the design
  spec's `## Files` table lists them.
- Read the `rewrite-docs` check's result at the head. It decides the
  required sections, the legacy surface against the compatibility table
  and `report.json`, the recorded spec hashes, the requirement and
  design-section citations, the `## Files` table and the stub markers.
  Never redo those by hand, and never fail the PR for what the check
  passed.

### Design rules

- Fail each requirement in the stage guide that the spec doesn't meet,
  meets only in prose, or meets with a placeholder. "Use idiomatic code" or
  "follow Smithy-Java" is not a decision.
- Fail a contradiction with the approved architecture, with another design
  or between two sections of the spec.
- Construct one concrete request, such as a retried streaming upload with
  an expired credential, and trace it through the named types and flows.
  Fail the first step where the spec doesn't say what happens. In the
  architecture spec, a step is met when a decision covers it and names
  the design spec that owns its detail.
- The architecture spec aims to stay under about 1,000 lines and each
  design spec under about 800, companion reports not counted. The
  architecture records decisions, the design spec that owns each major
  component area, coverage of each invariant and capability by ID, and
  the order of the specs; full signatures, symbol lists and each area's
  detail belong to the design spec that owns the area. Never fail an
  architecture for leaving a signature, a symbol list or an area's detail
  to its design spec. Fail a spec well past its size, naming the detail
  to move to the design spec that owns it or the split to propose.
- Fail a runtime or generator not written in the assignment's language, or
  a generator that doesn't emit it. A JVM generator that emits the target
  language is a finding.
- Fail a deviation from the opinionated defaults without a decision,
  rationale, rejected alternative, consequence and validation.
- Smithy-Java is the reference implementation and wins every conflict with
  other reference material: SEPs, the SRA, client guidance, case studies
  and other SDKs. Fail a design that departs from Smithy-Java unless the
  architecture's decisions record one of three reasons with its evidence:
  a bug, such as a failing conformance test or a confirmed bug; a missing
  feature; or a form the target language needs for the same intent.
  Never fail a design for following Smithy-Java over a SEP or the SRA.
- Fail names that replace the established Smithy vocabulary.
  `PipelineMachine`, `EndpointProgram`, `EndpointProgramVm`,
  `EndpointBytecodeCompiler`, `CompiledEndpointResolver`, `HttpBindingPlan`,
  `SchemaExtensionCache` and similar inventions are findings outside a
  rejected-alternatives section.
- Fail a task that the review couldn't check without inventing
  criteria, and a task whose order lets it build on code no earlier task or
  merged spec provides.
- In the architecture spec, fail a major component area that doesn't belong
  to exactly one component design spec, and any area design that can start
  before `<ns>-segment-checkpoint` except the foundation, core and segment
  designs. Fail a `<ns>-design-segment` that doesn't follow the
  `<ns>-design-core` task, or that waits on the core spec's build
  through `Depends on spec:`, a missing `<ns>-design-coherence-segment` before the
  checkpoint, and a missing `<ns>-design-coherence` after the area designs
  and before `<ns>-integration`. Fail a last task other than
  `<ns>-integration`, or one without a `Depends on spec:` bullet for every
  component design spec.
- In the segment design spec, fail a symbol its one operation doesn't
  call, a slice the stage guide gives to an area spec, and a first task
  without a `Depends on spec:` bullet for `<ns>-design-core`.
- When the stage guide names an oracle for a role (modeled protocol
  tests, signing vectors, endpoint tests, the legacy wire differential),
  fail a design that names no oracle cases for that role. Never fail a
  design for leaving to a named oracle a wire detail that the oracle's
  cases pin, and fail one that restates such a detail in prose.
- In the foundation spec, fail an oracle runner that doesn't drive cases
  through the dynamic client and the one `ClientPipeline`, and oracle
  tasks that come after any protocol, codec, signer or endpoint task.

### Stub code

A design PR lands the public surface it designs as stubs: source whose
bodies only fail with `unimplemented: <task-id>`. Review them as design
and as one-way doors, not as code a compiler checks.

- Judge each stub's package and file, which types, functions and methods
  exist, their names, visibility and receivers, the dependency edges its
  imports add, and whether each doc comment's behavior, errors and
  lifecycle match the spec's prose. Every exported name is a public
  surface: fail one the design doesn't need, and one the architecture
  doesn't place in that component.
- Don't check what the compiler and the check decide: syntax, that names
  resolve, that signatures agree across files, import cycles or marker
  names. Read the stub build and model validation output the PR body
  quotes, and fail the PR when either is missing or didn't pass at the
  head.
- Fail a stub body that does anything but fail with
  `unimplemented: <task-id>`, a stub that declares a private helper, and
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

## Code and report PRs

These rules apply to a PR that works a rewrite task: a task issue whose
`spec:` marker names `<ns>.md`, `<ns>-architecture.md` or
`<ns>-design-<area>.md` under `specs/`, where `<ns>` names a rewrite folder
`rewrites/<ns>/` with an `assignment.md`. They change nothing for other
PRs. Assume the change is wrong until you have tried to break it.

### Read first

- Read the rewrite's `rewrites/<ns>/assignment.md` from the tracker's
  default branch. It pins the rewrite guide's commit, the legacy SDK
  commit, the platform floor and the authorizations. The rewrite guide is the checkout that the `REWRITE_GUIDE` environment
  variable names; read each guide file at the pinned commit with
  `git -C "$REWRITE_GUIDE" show <commit>:<path>`. Without it, stop and
  say so: never guess the guide's location.
- From the guide at that commit, read the task's section of
  `skills/rewrite-sdk/references/stages.md`.
- For a code PR, also read the approved architecture spec, the component
  design spec the task belongs to and the design sections the task cites,
  and `smithy-runtime-contracts.md`, `smithy-java-translation.md` and
  `major-component-contracts.md` under `skills/rewrite-sdk/references/` at
  the guide commit. Read the repository's contributor and style guides,
  linters and formatters.

### Every rewrite PR

- Fail a change to a test, expectation, threshold or fixture made only to
  pass, and any edit to `.github/rewrite/check_rewrite_docs.py` or
  `.github/workflows/rewrite-docs.yml` in a task PR.
- Fail work outside the task's acceptance, and a design choice that the
  approved architecture or design specs don't make. The fix for either is a
  spec PR, not this one.
- Fail live AWS calls, cost-bearing benchmarks, developer credentials or
  publication that `assignment.md` doesn't authorize.
- Read the head's CI results. Run a suite yourself only to reproduce a
  failure you report. An acceptance line that a command proves is unmet
  on a head with no passing result for that command.

### Reports

For a PR that adds or changes a report under `rewrites/`: a diagnosis,
a breaking-change report, a validation report or a gate proposal. Assume each
claim is overstated until you check its source.

- Each claim cites a repository path at a pinned commit, a stable evidence
  ID, a command with its literal output, or an artifact in the PR. Open a
  sample of at least five citations and confirm they say what the report
  says.
- Observations are separate from hypotheses, and each open question names
  the evidence that would settle it.
- Results keep their original meaning. A behavioral `PASS`, `XFAIL`,
  `UNSUPPORTED`, `FAIL`, `XPASS` or `ERROR` stays as recorded. An SCP exit
  code of 0 is not conformance. An unavailable environment or a skipped
  command is not a pass.
- A focused check, benchmark or fixture isn't generalized beyond what it
  measured.
- Validation reports name the exact commit they checked. A gate proposal refuses `advance` when two reports validated
  different code; run `git diff --stat A B` between the named commits and
  ignore only `rewrites/` and `specs/`.
- A gate proposal evaluates each required criterion separately. An optional
  success doesn't offset a failed required criterion, and a limitation that
  could change a required criterion makes the disposition `blocked`.
- A validation or gate report records a failed SDK command as a result. Fail
  a report PR that edits SDK code.

### Code

For a PR that changes SDK code.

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
- Treat a performance claim without a reproducible measurement as unproven.

#### Architecture conformance

Trace every public surface, generated output, cross-component contract
and dependency edge the PR adds to the design that defines it. Private
helper files, private symbols and their boundaries, and test files and
test names are the builder's, and never fail for being unnamed. Fail:

- a public surface, generated output, cross-component contract or
  dependency edge that no design names, and design symbols the task
  should deliver but doesn't;
- a change to a stub's signature that no merged spec revision made, and
  an `unimplemented:` body naming this task that the PR leaves;
- dependency edges the architecture forbids, such as the generic runtime
  depending on a provider, a generated service or a compatibility facade;
- a second capability model: generated, dynamic, sync or async paths with
  their own protocol, retry, auth, endpoint or error semantics;
- bypassed pipeline phases, reused attempt state, hidden transport retries,
  signing before final endpoint resolution, request-time external config
  reads, leaked implementation exceptions and high-cardinality telemetry;
- serde or HTTP binding metadata cached outside schema extensions, a single
  combined HTTP binding extension, or HTTP routing inside a body codec;
- serde or binding metadata that loaded and generated schemas reach through
  different extension keys, providers or lookups;
- endpoint rules for generated clients compiled other than ruleset to CFG
  to optimized BDD to deterministic, versioned bytecode for the bounded
  stack VM; a VM that skips version, section-bounds, register, constant,
  function, opcode or stack checks; provider branches inside the generic
  evaluator; evaluator pooling without a bounded, measured, reset-safe
  design; or a dynamic path without the decision-tree fallback, or one that
  needs runtime code generation;
- invented names for established Smithy concepts; and
- a selected major component area reduced to a marker interface or missing
  its failure, lifecycle or performance tests.

Report each finding with the file, line, the failing input or the contract
it violates, and the smallest correction. A design gap the task can't
resolve is a finding that names the spec to revise.
