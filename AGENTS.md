# Agent instructions

Use a task worktree. Preserve other work and active sessions. Commit as the
owner's normal Git identity with a short imperative message and no added
attribution. Name the remote and branch in every push, and never rebase or
force push: merge the base into a branch instead. Land PRs by squash merge
once `Smithy Nupp` and `review` pass. Keep a PR a draft until it
is ready, because CI runs only on ready PRs.


## Nothing internal

Every file, spec, PR title and body, comment, commit message and
report you write names no internal host, tool, team, path, user name,
project or other internal system. This holds even though the repository
may be private: it can be published or mirrored later. When a problem
can't be described without one of them, describe it in general terms. The
`hygiene` check fails a PR that matches a term in the repository's
secrets; fix the text, never the check or its workflow.

## SDK rewrites

Each SDK rewrite is a spec under `specs/todo/sdk-rewrite/` with its
reports in `rewrite/`. A task of one follows these rules on top
of its acceptance:

- Read `rewrite/assignment.md` first. It pins the rewrite
  guide's commit, the legacy SDK commit, the platform floor and the
  authorizations. Read the guide's `skills/rewrite-sdk/SKILL.md` and the
  task's section of `skills/rewrite-sdk/references/stages.md` at that
  commit. The rewrite guide is the checkout that the `REWRITE_GUIDE` environment
  variable names; read each guide file at the pinned commit with
  `git -C "$REWRITE_GUIDE" show <commit>:<path>`. Without it, stop and
  say so: never guess the guide's location.
- Start work-loop sessions as the work-loop skill says, one per spec with
  an open phase, but never more than the session cap in `assignment.md`.
  Start each with the guide's `skills/rewrite-sdk/prompt.md` as its first
  message. A phase runs at most the helper cap in `assignment.md` at
  once, never two helpers on one package, and starts each helper only
  when `python3 .github/rewrite/headroom.py` exits 0: free memory at
  or over its floor and the 1-minute load below the cores. On exit 1
  wait and check again; on exit 2 run one helper at a time. Run the
  full suite and each fuzz run as `python3 .github/rewrite/headroom.py
  --heavy -- <command>`, so heavy steps and benchmarks run one at a
  time on the machine. The rewrite is PR-tracked: the specs are the plan, each
  `(**PHASE**)` lands as one draft PR on a `phase/` branch, and there are
  no task issues.
- The pinned, locked issue titled `Spec status tracking issue` shows
  where each spec stands and what needs a person. The `Spec status`
  workflow, `.github/workflows/spec-status.yml`, rebuilds it after each
  merge, when `hold` changes and every hour. Never edit the issue or
  the workflow; comment on the phase PRs instead.
- The epic's spec PR lands by auto-merge, like a task PR, once its
  required checks and `review` pass; no person merges it, and its merge
  authorizes the rewrite. The session that merged it then claims the
  first phase, which opens its draft PR.
- Stay inside the task's acceptance. A design gap, or work outside the
  task, is a proposed edit to the spec that owns it, as Avoozl's
  `rules.md` says under "Sort a follow-up first", never a decision in the
  PR.
- Each `SC<n>` scope item in `assignment.md`'s `## Scope` is a
  release commitment. The architecture's coverage record gives it one owner
  row, an acceptance a test can observe, the tasks that deliver it and
  the IDs of the acceptance tests that prove it, or the owner cuts it
  in `## Open decisions`. `run_coherence.py` runs each due row's tests
  alone at the checkpoints and in `smithy-nupp-rewrite-validate-tests`, and a test
  that is missing, skipped or failing fails the check and the gate. Each criterion
  `AR<n>.<m>` is named in a task's `- Implements:` bullet, and that
  task's acceptance proves it on the path a user takes: an event stream
  sent and received through the one `ClientPipeline`, not only its
  frames.
- A handoff, a line that starts `Not designed here:` or an item under
  a design's `## Open items`, names in backticks, for each behavior it
  hands off, one per `;`-separated part, the task that delivers it: an
  open task, or the landed task that delivered that behavior. Work no
  task does by decision goes on an `Out of scope:` line instead. A design
  that finds a handoff it doesn't deliver, or one to a landed task that
  didn't deliver it, changes the receiving task's acceptance or adds a
  follow-up task in a spec PR. A design note's `## Tests` has a
  `- Covers` line for each coverage row its row owns, naming the task
  and the test. The `rewrite-docs` check fails a handoff or `- Covers`
  line that names no task of the rewrite, a behavior handed around a
  loop of designs, and a scope item, invariant, capability or criterion no row or
  task covers.
- Turn the commit hook on in every checkout and worktree with
  `git config core.hooksPath .githooks`. It runs
  `.github/rewrite/commit_check.py`, the steps of `rewrite/check.json`,
  on every commit and refuses a red one. Fix or revert a red commit
  next, and never skip the hook. Set a step's command once the code it
  runs exists.
- A small fix that no task covers and that changes no spec's design goes
  on a `fix/<slug>` branch, as Avoozl's `rules.md` says under "No-issue
  fixes". Its size and area bar only routes work, choosing a `fix/`
  branch over a spec: a review never fails a PR on its size or the
  number of areas it changes, and notes a big one under **Minor**.
- Never run live AWS calls or cost-bearing benchmarks, use developer
  credentials, or publish unless `assignment.md` authorizes it.
- Before a spec or report PR is ready, run the `rewrite-docs` check:
  `python3 .github/rewrite/check_rewrite_docs.py rewrite --specs specs`.
  Before a spec PR is ready, also walk `.github/review.md` as a checklist
  against the spec and fix each item that fails; the review still
  decides. Give each task a `- Uses:` bullet, or `- Uses: none`, name
  every file it writes in its `Adds`, `Changes`, `Replaces`, `Removes`,
  `Deletes` or `Moves` bullets, give a task that adds a public package
  or module a `- Door: one-way: <why>` bullet and its dependency rules
  line, and put requirement IDs, each architecture criterion as
  `AR<n>.<m>`, in its `- Implements:` bullet, never its title. Tasks
  that can run at the same time never write one file.
- The new SDK lives at the repository root, for good, and the
  rewrite's documents in `rewrite/`, with no folder inside for a
  namespace or language. No folder is named for a major version, such
  as `v3/`: the major version is the assignment's `- Major version:`
  line, and in Go only the root `go.mod`'s module path carries it. The
  `rewrite-docs` check fails a `rewrites/` folder and a root `v<N>/`
  folder that holds files.
- A design spec states each rule's contract and a table of its cases,
  with `Input` and `Expected` columns, under `## Contracts`. Leave the
  algorithm to code and its tests; write no pseudocode. Each stub's
  doc comment states the same contract.
- Before you write a spec or build an area, read what its row's `Reads`
  cell in the architecture's `## Component specs` names: the
  architecture headings, the Smithy-Java modules and the classes and
  interfaces it names by path, the oracle suites, and the parent specs
  with their landed code. Read each class at the commit `## Smithy-Java
  reference mappings` pins, such as with `git show <commit>:<path>` in a
  clone of `https://github.com/smithy-lang/smithy-java`. Study it and
  translate its design into the target language's idiom; never copy or
  transpile it. Where your design differs from a class it reads, record
  why in the spec.
- Any PR that changes a spec file draws the spec's task graph into its
  body, as `spec-to-prs` says for a spec PR body, and `graph` accepts the
  spec at the PR head before the PR is ready.
- A design spec PR carries the public surface it designs as stub source,
  in the files its `## Files` table lands with the spec, with bodies that
  only fail with a plain `unimplemented`, and any test model as a
  `.smithy` file. No package-level value calls a stub, so the package's
  tests still load. Before it is ready, build the stubs and validate the
  models with its `## Commands`, and quote their output in the PR body.
- A code PR replaces the stub bodies its task's `- Replaces` bullet
  names and keeps each stub
  signature; a signature change takes a spec revision first. A note
  row's task lands its code with a short design note in the package's
  own doc, reviewed once with the code; it reads as the package's own
  description and names no row, level or task. A build task implements its
  parent specs' contracts to its oracle's cases and names each export
  it adds in its `Door:` bullet.
- The rewrite builds level by level, as the architecture's `## Levels`
  table states them. A design spec is written on the stubs of the
  levels below it and never waits on code or a checkpoint: its task has
  no `Depends on spec:` bullet. Code waits on code: a build, note or
  design spec's first task names each design parent it builds on in
  `Depends on spec:`. A new import between rewrite packages needs its
  `Imports` cell in `## Levels` first, since the dependency check reads
  that table. A level move is a decision in a spec fix PR on the
  architecture, never a row fix, and so is a row fix the commit hook
  doesn't print.
- Each package of `## Levels` has a `Side`: `shared`, `client`,
  `server` or `mock`. A client package never imports a server package
  and a server package never imports a client package; a shared
  package imports only shared ones; only a mock package imports both,
  and no package outside the mock side imports one, though
  applications and tests do. Both the `rewrite-docs` check and
  the dependency check fail an import that breaks this.
- Each client protocol gets a server protocol for the same protocol
  shape ID, built in the client protocol's finish band, at the level
  its own imports give, to the protocol tests
  that apply to servers. It deserializes requests and serializes
  outputs and modeled errors for an operation its caller names. The
  mock plugin turns a queued output or modeled error into a real HTTP
  response through it, and the client's own protocol parses that.
  Keep these sides to the fewest exports: the server-protocol contract,
  the mock's entry point and the provider's one function that hands
  the mock its server protocols are public, and every server protocol,
  their shared base and request deserialization are internal, such as
  under Go's `internal/`. Each public package name there is a one-way
  door.
- Build no service framework: no listener, transport server or
  Netty-like runtime,
  orchestrator, handler or operation-implementation API, routing,
  server codegen of service stubs, validation framework or server
  middleware, and no hook, option, export or package for one. A future
  framework builds on the server-protocol packages.
- Smithy-Java's modules only show what can be built before what. They
  never set the target's packages. A package exists only when users
  import it without its neighbors, or it carries its own dependency,
  feature, or client or server side. A level number is never a reason
  to split, and neither is a Java module. Otherwise fold the code in
  or make it internal. The shape ID, schema, serde interfaces,
  document, errors, typed properties and data stream are one package
  at the module root; keep a split the legacy SDK has, such as
  `traits`. Event stream types and the frame codec are generic; only
  AWS-only parts, such as SigV4 frame signing, sit under an AWS path.
  Module, package and public type names
  name the capability a user sees, never the algorithm behind it: the
  endpoint rules resolver is `endpoints/rules`, not `endpointbdd`; the
  trait keeps its name, `smithy.rules#endpointBdd`. A public package
  never takes a standard library package name, such as Go's `io` or
  `http`. Code
  moved from the legacy SDK as an implementation detail stays
  internal, and two packages never hold the same type. List every
  public package in `## One-way doors`. The `rewrite-docs` check fails
  a standard library name, a package path with an algorithm word,
  such as `bdd`, in it, a public package whose only importer is in its own row,
  a public package whose importers all import another public package
  of its row too, a `## Decisions` row that argues for a package with
  a level number, and an unlisted public package.
- Write code for a reader who never saw the rewrite. Code, comments,
  doc comments, test names, error and log messages and generated output
  never name a rewrite-process thing: a level, phase, stage, spec or
  design note, a task or phase ID, an `AR<n>`, criterion, `§D<n>`,
  decision or clause ID, a guide rule ID such as `CG28`, a take, a gate,
  a checkpoint, the guide or Avoozl. A comment says what the code does
  and why; not "It sits at level 1 and imports only `retry`". Specs,
  task acceptance, PR bodies, reports and test-ID tables keep the
  traceability, and a check of the process lives under
  `.github/rewrite/`, never in an SDK package. The `rewrite-docs` check
  fails what it can match in the SDK's source, as the guide's `rules.md`
  "No process in code" says.
- A coherence check, the last task of each finish iteration, runs
  `python3 .github/rewrite/run_coherence.py rewrite <task>`
  and keeps its output as written. Then one fresh reviewer, a session
  or subagent that worked on no task of those levels, reads only the
  public interfaces those levels landed against the architecture and
  writes `## Revisions`. Each revision becomes a spec-fix or refactor
  task; the report itself gets no content review. The two coherence
  checks are `smithy-nupp-rewrite-segment-checkpoint`, over levels 0 to 4, and
  `smithy-nupp-rewrite-aws-slice-checkpoint`, over levels 5 and 6. After level 7,
  `smithy-nupp-rewrite-validate-tests` runs the same script with its own task ID,
  once over every level, and `smithy-nupp-rewrite-validate-review` the fresh
  reviewer, side by side with the other validation tasks.
- The segment and AWS slice checks also run a split review
  wave, as the guide's `rules.md` says under "Split reviews": sections of
  about 10,000 changed lines, pure moves left out, one fresh reviewer
  each and at most 4 at once, then one aggregate reviewer of the seams,
  each capped at 3 rounds. After a cap only crashes, wrong wire results
  and security holes block; every other finding becomes a next-phase
  task. Record it in `rewrite/validation/<report>-review/`,
  which the `rewrite-docs` check holds to those caps.
  `smithy-nupp-rewrite-validate-review` runs the last wave over the whole rewrite
  with one round per section and no fixes, recorded in
  `rewrite/validation/review/`; `smithy-nupp-rewrite-validate-gate`,
  after the checks, turns each finding
  into rework or a follow-up. Any other review of more than about
  10,000 changed lines splits the same way.
- The rest of a `keep` move gets one light review, a note row's code
  and note one review together, and every other code PR the full
  review. No PR whose code merges skips its review, unless the owner
  names it in chat and says to merge it with no review: then post
  `review` success on the head it had then, and only that head, as
  Avoozl's work-loop "Owner waiver" says. Never skip one on your own
  judgment or on a waiver another session relays.
- A design that two or more build tasks use, by their `- Uses:`
  bullets naming a package its `- Adds:` bullet adds, is a component
  design spec that a writer band of the architecture writes with its
  stubs, at most one level ahead of its builds, and each task that uses
  its packages waits on it through `Depends on spec:`; any other design
  folds into its level's phase with its code, as the guide's
  `rules.md` "Design fold" says.
- Checks run in four tiers, with the exact commands the architecture's
  `## Quality gates` section lists. Before a code PR is ready, run the
  local tier: build, lint and tests of the changed targets under one
  sanitizer setup or the race detector, the dependency check and the
  oracle cases the task names. On a failure, take only its failing lines,
  fix its cause and run them again, at most 10 times. Then stop: keep the
  PR in draft and post a stop comment quoting the last failing output.
- When you fix a review finding, before you push, reread the
  Smithy-Java class that the spec's `Reads` cell names for the rule you
  changed, and every section of the spec that names that rule, the
  decisions summary and the stub doc comments among them. Make each
  agree with the fix, and add the finding's case to the rule's table.
- When a review finding names a bug, fix every case of it before you ask
  for the next round:
  - name the kind of bug, such as "a moved file imports the legacy
    module path";
  - search the whole PR for every other case of that kind, with a check
    where one exists, such as `check_moved_imports.py`;
  - fix them all; and
  - list in the fix commit message or a PR comment the kind, what you
    searched and each case you found.
- PR, merge queue and push CI run on Linux and Windows only. macOS runs
  the full suite in the nightly workflow (a schedule plus
  `workflow_dispatch`), is never a required check, and a nightly macOS
  failure opens or updates an issue and blocks no PR. Only a component
  whose code is macOS-specific adds a macOS PR leg, for its own paths.
  `smithy-nupp-rewrite-release` puts macOS back on PR CI.
- PR CI runs, under every sanitizer setup, the tests of the changed
  packages and every package that depends on them, from the language's
  package graph, or everything when a shared input such as the module
  files, the toolchain pin or CI changes.
- The `author-checks` workflow runs the author checks on each PR head
  before review: the PR text lint, `rewrite-docs`, the tables check, the
  wire differential and the PR fuzz, 60 seconds each with changed areas
  first, and test strength. The commit hook runs the fast ones. Each
  prints what to fix; fix it before you ask for review. Each check, its
  bound and its settings in `check.json`'s `"author"` block are in the
  guide's `rules.md` under "Author checks". A process start in a new
  test needs a `process-boundary: <why>` comment, a new test that
  passes on the base a `base-passes: <why>` line, and a count in a spec
  the `<!-- count: <command> -->N` form. The full suite runs nightly, in the checkpoint
  tasks and in `smithy-nupp-rewrite-validate-tests`, never per PR. A checkpoint
  fuzzes every target within 60 seconds in total, through the nightly
  workflow with `fuzz=checkpoint`, which skips the mutation leg; long
  fuzz runs and mutation testing run only nightly. A checkpoint never
  runs or waits for a nightly leg: it links the latest nightly run's
  long fuzz and mutation results as they are.
- When a nightly or checkpoint leg fails, rerun only the failed legs,
  never the whole run: `gh run rerun <run id> --failed` on the same
  commit, or after a fix commit `gh workflow run nightly.yml -f
  fuzz=checkpoint -f legs=<legs>` with the failed legs and each leg
  whose code the fix touches. `run_coherence.py <docs> <task> --legs
  <run id>...` writes the report's `## CI legs` from each leg's latest
  result, with its run ID and commit. It takes a run at the report's
  commit, a later one, or the squash merge of the report's PR that adds
  nothing outside `validation` to the report commit's code, and refuses
  any other.
- Every workflow skips drafts for its code jobs, reading the PR's live
  draft state at run time, never the event payload's, and runs on
  `ready_for_review`, cancels a PR's stale runs, sets `timeout-minutes`
  on each job, and skips the code suite on a text-only PR while its
  required checks still report. CI caches the build and the
  dependencies under the language's cache keys, prefers the tracker's
  self-hosted runners, and each coherence report records the take's
  hosted minutes against the assignment's cap. A crash they find,
  or a mutation score below the bar, becomes a fix task in a spec PR and
  blocks no unrelated PR.
- Generated code changes through its generator, never by hand, and
  fixtures are generated from the model.
- Never change a test, expectation, threshold, fixture or oracle pass list
  just to pass, and never edit the `rewrite-docs` check or its workflow to
  silence it.
- Each row of the architecture's `## Component specs` has a `keep`,
  `adapt` or `rewrite` verdict. Build a `keep` or `adapt` part from the
  legacy code its `Reads` names first: copy it from `legacy/`, keep its license
  header, and for `adapt` change it only where the target contract
  needs it. Smithy-Java stays the contract reference.
- With a legacy SDK, benchmarks run only at the performance
  milestones the guide's "Performance gate" names: the reuse
  diagnosis, a design trial, the coherence checks through
  `run_coherence.py` (Area done, and the Slice check in the AWS slice
  checkpoint) and `validate-performance`. Run
  `.github/rewrite/check_perf.py rewrite` with that
  milestone's selection, through the on-demand `perf` workflow or on
  the runner labels in `perf-gate.json`. It waits for a quiet machine
  and runs the legacy benchmarks first when no entry under
  `reuse/benchmarks/` matches the machine; commit the new entry it
  writes. Never edit or delete an entry, the margin, the run rules, the
  check or its workflow, and record a miss as a result.
- A PR that fixes a speed failure from a design trial, a checkpoint or
  validation starts its body with `<!-- perf-fix -->` and then a
  `## Perf fix` section, above the prose, holding the file that
  `.github/rewrite/check_perf.py rewrite --id <ID>...
  --before <failed run's --out> --summary <file>` writes, or the
  `perf-fix.md` the `perf` workflow uploads when its `before` input is
  set. Name each ID the PR fixes or touches, and for a design trial
  pass `--command` with the prototype's command. The before is the failed
  run's `--out` report: the `perf` workflow's `perf-results.json` (its
  run ID is the `before` input), a coherence check's
  `validation/<report>-perf-<n>.json`, `validate-performance`'s
  `validation/performance-perf.json`, or a design trial's failed
  `perf` run by its ID (for a local run on the gate's runner, its
  `perf.json` from the PR's earlier commit: `git show <sha>:<path> >
  before.json`, outside the checkout). The after is the fix's own run on the
  same runner. Paste the table; never put the numbers in prose or by
  hand. `check_pr.py` fails a marked body without it.
