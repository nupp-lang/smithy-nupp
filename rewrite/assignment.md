# Smithy Nupp rewrite assignment

This file is the rewrite's reviewed input. The spec PR that adds it is the
authorization for everything below. The guide's setup command fills each
value; the `rewrite-docs` check fails while a placeholder remains.

## Guide

- Commit: `877ff720d090f94adaeb77e965380d9cd2e41535`
- Entry point: `skills/rewrite-sdk/SKILL.md`
- Location: the checkout that each session's `REWRITE_GUIDE` environment variable names
- Avoozl skills: `mtdowling/avoozl` at commit `6442541299ce1c23cb05fcb59345462380164a8c`

## Scope

- Namespace: `smithy-nupp-rewrite` (the prefix of every rewrite spec and task ID)
- Language: Nupp
- Major version: `v1`
- Invocation model: blocking only, on synchronous calls; the current language runtime exposes no async or coroutine call form (the language's row in the guide's `rules.md` "Invocation model" table; the rewrite never chooses it)
- SDK: Smithy Nupp
- Planning mode: existing-target
- Tracker: `nupp-lang/smithy-nupp`, CI checks `Smithy Nupp`
- Rewrite documents: `rewrite/`
- Session cap: 2 (work-loop sessions at once; the ARM64 host has four cores and 16 GiB of memory, and `headroom.py` still gates each helper)
- Helper cap: 2 (helpers at once in one phase, never two on one package; each starts only when `.github/rewrite/headroom.py` finds room)
- Shared case suites: commit `7dcea731f5927d0bfa954cae8edc9744e20f0d82`, read at run time from the checkout the `REWRITE_CASES` environment variable names in each session and on each self-hosted CI runner; the local check fails without it, and a CI runner without it reports each case `not-run`
- Assessment baseline: none (Nupp has no prior SDK assessment; the final assessment evaluates this greenfield implementation)
- Hosted minutes cap: 3000 (GitHub-hosted Actions minutes for this take; `.github/rewrite/hosted_minutes.py` warns at 80%)
- Legacy SDK: none

What the first release delivers, one `SC<n>` line each. Each line is a
release commitment that the architecture's coverage record gives an
owner, a task and an acceptance, and it decides, with the instrument's
own rules, which assessment clauses and annex items apply, as the
guide's `rules.md` "Scope and applicability" says. The owner edits this
list in the spec PR that adds this file. After that, a take cuts or
narrows a scope item only through an entry in the architecture's
`## Open decisions` that the owner signs off.

- `SC1` The dynamic client, public and supported, to the guide's Dynamic Client specification
- `SC2` Generated clients for every protocol the architecture names, with paginators, waiters and the trimmed client (C2)
- `SC3` Data streams and event streams through the one `ClientPipeline`: a generated client sends and receives an event stream, with its initial request and response
- `SC4` The mock plugin
- `SC5` SigV4, SigV4a and S3 Express signing, and the AWS endpoint functions
- `SC6` The modular credential chain to `MCC1`–`MCC19`, with every credential and token source the `smithy-nupp-rewrite-build-credential-sources` row loads
- `SC7` Flexible checksums, with `aws-chunked` framing of a streaming body and its trailing checksum
- `SC8` The shared config file and environment settings other than credentials: retry mode and max attempts, FIPS, dual-stack, account-ID endpoint mode, auth scheme preference and clock skew correction

Not in scope: transfer managers, encryption clients, endpoint discovery,
S3 Access Grants, the Cognito credential provider and other high-level
features the guide keeps outside a minimum runtime. Each fails clearly
when a model or a configuration needs it.

## Platform floor

Take each value from the first source that supplies it: a current assessment
of the legacy SDK, the target repository's build configuration and published
support policy (in `existing-target` mode), or the owners' decision citing the language's support policy.
Record the source beside each value.

| Item | Minimum | Source |
| --- | --- | --- |
| Language standard | Nupp `core-dev` at commit `6fd533a0bd2ab333ea1b4122627714e64002135b` | `nupp.pin.json` at cutover baseline `1a390fa649c0578b3f5927bf69d2464198e01d01` |
| Floor policy (`fixed`, `rolling` or `reset-at-major`) | rolling, with the compiler pinned for each milestone and moved only by a reviewed spec change followed by the full conformance suite | The accepted pre-cutover architecture and the repository's compiler-pin guard |
| Toolchain: Nupp compiler | `core-dev` commit `6fd533a0bd2ab333ea1b4122627714e64002135b` | `nupp.pin.json`, `bin/nupp`, and `packages/smithy-compat` at the cutover baseline |
| Platform: ARM64 hosts | Ubuntu 24.04 ARM64 in CI; macOS ARM64 for the pinned local toolchain | `.github/workflows/smithy-nupp.yml` and `nupp.pin.json` at the cutover baseline |

## Authorizations

Each line is `yes` or `no`. A worker treats anything not listed as `no`.

- Live AWS calls in validation: no
- Cost-bearing benchmarks: no
- External usage search (code search for callers) for the breaking-change report: yes
- Package publication: no (the `smithy-nupp-rewrite-release` sign-off authorizes the preview)
