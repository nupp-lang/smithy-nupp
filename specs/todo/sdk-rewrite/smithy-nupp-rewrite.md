---
projected: true
---

# Smithy Nupp rewrite

Deliver a Smithy-native Nupp SDK whose runtime and code generator are
written in Nupp. The [assignment](../../../rewrites/smithy-nupp-rewrite/assignment.md)
records the scope, platform floor, authorizations and the AwsSdkOmniContext
guide commit. Every task follows the guide's `rewrite-sdk` skill at that
commit. Its stage guide, `skills/rewrite-sdk/references/stages.md`, says what
each stage writes, and `.github/review.md` defines the repository's unified
spec and implementation review.

The architecture and each component design are child specs, and each design
spec carries its component's implementation tasks. Reports live in
`rewrites/smithy-nupp-rewrite/`. Code lands in `nupp-lang/smithy-nupp`.

This projected spec cuts the active rewrite over from the retired private
tracker into the public implementation repository. Destination commit
`cbaaad53bf59fb791eac32e0d473d7fd24f3eaa3` records the landed foundation
through restJson1. The public architecture is now normative: it audits those
contracts in a core design, proves a bounded loaded-client segment, and only
then opens the full-area component designs.

## Tasks

- [x] `smithy-nupp-rewrite-diagnose` Diagnose the starting point (**PARALLEL**)
  - [x] `smithy-nupp-rewrite-diagnose-compatibility` Record the compatibility baseline
    - `rewrites/smithy-nupp-rewrite/diagnosis/compatibility.md` states that no legacy SDK exists, and records the language's support policy and the forward compatibility promises the first release can make.
    - Every claim cites a repository path at a pinned commit, a stable evidence ID or a command with its output.
  - [x] `smithy-nupp-rewrite-diagnose-runtime` Trace the runtime contracts the rewrite must keep
    - `rewrites/smithy-nupp-rewrite/diagnosis/runtime.md` traces the operation pipeline, retries, auth, identity, signing, endpoints, transport, configuration, errors and telemetry through ordered source paths in the target repositories and the language's established AWS and HTTP libraries.
    - It separates observations from hypotheses and names the evidence that would settle each open question.
  - [x] `smithy-nupp-rewrite-diagnose-codegen` Trace models, code generation and packaging
    - `rewrites/smithy-nupp-rewrite/diagnosis/codegen.md` traces how Smithy models reach generated clients, what is generated and what is handwritten, and how artifacts are built, packaged and released.
    - It records the target repositories' build tools, test harness, linters and CI checks, or their absence.
- [x] `smithy-nupp-rewrite-architecture` Establish the public target architecture and component workflow
  - Writes spec: `specs/todo/sdk-rewrite/smithy-nupp-rewrite-architecture.md`
  - The spec has `## Requirements`, every section the stage guide requires for an architecture, and `## Tasks`, and the `rewrite-docs` check passes on it.
  - It names concrete repositories, packages, paths, public types and signatures, with no placeholder.
  - The runtime and the code generator are written in Nupp and the generator emits Nupp. Smithy-Java is the reference implementation, never the host.
  - Every choice fits the platform floor in the assignment, or the spec records the floor raise as an open owner decision.
  - Each deviation from the opinionated defaults has a decision, rationale, rejected alternative, consequence and validation.
  - Its tasks write the core spec, then the bounded segment spec, run segment coherence and the segment checkpoint before the full-area designs, run final design coherence, and end with `smithy-nupp-rewrite-integration`. Each design task cites the requirements its spec implements, such as `(AR1, AR2)`, so every requirement has a design.
- [ ] `smithy-nupp-rewrite-validate` Validate the integrated rewrite (**PARALLEL**)
  - [ ] `smithy-nupp-rewrite-validate-tests` Run the full test and generated-source checks
    - Depends on spec: `smithy-nupp-rewrite-architecture`
    - `rewrites/smithy-nupp-rewrite/validation/tests.md` records each test, generated-source and codegen fixture command the design specs name, the exact commit of each SDK destination it ran against, and its literal result.
  - [ ] `smithy-nupp-rewrite-validate-compatibility` Run the compatibility checks
    - Depends on spec: `smithy-nupp-rewrite-architecture`
    - `rewrites/smithy-nupp-rewrite/validation/compatibility.md` records each executable check in the architecture's "Compatibility policy" section, the repository and commit it ran against, and its literal result, or `not-run` with the missing tool.
  - [ ] `smithy-nupp-rewrite-validate-floor` Build and test on every platform floor minimum
    - Depends on spec: `smithy-nupp-rewrite-architecture`
    - `rewrites/smithy-nupp-rewrite/validation/floor.md` records one build and test run for each toolchain and platform minimum in the assignment, or `not-run` with the missing prerequisite. No other version substitutes for a minimum.
  - [ ] `smithy-nupp-rewrite-validate-architecture` Run an architecture checkpoint
    - Depends on spec: `smithy-nupp-rewrite-architecture`
    - `rewrites/smithy-nupp-rewrite/validation/architecture.md` links an `assess-sdk-architecture` checkpoint of the integrated SDK and keeps its item states, scores and limitations as recorded.
  - [ ] `smithy-nupp-rewrite-validate-behavior` Run the behavioral assessment
    - Depends on spec: `smithy-nupp-rewrite-architecture`
    - `rewrites/smithy-nupp-rewrite/validation/behavior.md` links an `assess-sdk-behavior` report of the integrated SDK and keeps every `PASS`, `XFAIL`, `UNSUPPORTED`, `FAIL`, `XPASS` and `ERROR` as recorded.
  - [ ] `smithy-nupp-rewrite-validate-performance` Measure performance, memory and lifecycle
    - Depends on spec: `smithy-nupp-rewrite-architecture`
    - `rewrites/smithy-nupp-rewrite/validation/performance.md` records latency, allocation rate, retained memory, dependency growth and artifact size against the thresholds in the architecture's "Quality gates" section, with workload, environment and statistic, using only the authorized benchmark scopes.
  - [ ] `smithy-nupp-rewrite-validate-packaging` Install the packages cleanly
    - Depends on spec: `smithy-nupp-rewrite-architecture`
    - `rewrites/smithy-nupp-rewrite/validation/packaging.md` records an isolated clean install of each package, its dependency tree and its archive contents.
- [ ] `smithy-nupp-rewrite-gate` Propose the release gate disposition
  - `rewrites/smithy-nupp-rewrite/gate.md` evaluates each required criterion against the validation reports and states `Disposition: advance`, `Disposition: rework` or `Disposition: blocked`.
  - It proposes `blocked` when two validation reports validated different code in one SDK destination, or when a limitation could change a required criterion. Commits that differ only under `rewrites/` or `specs/` count as the same code.
  - Each unmet criterion names the smallest follow-up task for a spec PR.
- [ ] `smithy-nupp-rewrite-release` Approve the preview release (**MANUAL**)
  - Door: one-way: publishing the preview package or tag makes an external artifact that consumers may depend on.
  - A release owner accepts the gate proposal, records sign-off on this issue, publishes the preview and closes the issue.
