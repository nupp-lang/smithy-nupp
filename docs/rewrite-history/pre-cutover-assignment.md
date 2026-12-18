# Smithy Nupp rewrite assignment

This file is the rewrite's reviewed input. The spec PR that adds it is the
authorization for everything below. Replace every `TBD` before you open the
spec PR; the `rewrite-docs` check fails while one remains.

## Guide

- Repository: private rewrite guide
- Commit: `956ea3b41e06e562b56edad8e1673423ca441612`
- Entry point: `skills/rewrite-sdk/SKILL.md`
- Avoozl skills: `mtdowling/avoozl` at commit `dc555062eaa9b3b2a8f86c056e5e4fb7151b5c38` (tag `v0.6.0`)

## Scope

- Language: Nupp
- SDK: Smithy Nupp
- Planning mode: existing-target
- Topology: single-repo
- Tracker: `nupp-lang/smithy-nupp`
- Rewrite documents: `rewrites/smithy-nupp-rewrite/`
- Destination: `nupp-lang/smithy-nupp`, CI checks `Smithy Nupp`
- Legacy SDK: none

## Platform floor

Take each value from the first source that supplies it: a current assessment
of the legacy SDK, the target repository's build configuration and published
support policy, or the owners' decision citing the language's support policy.
Record the source beside each value.

| Item | Minimum | Source |
| --- | --- | --- |
| Language standard | Nupp `core-dev` at commit `6fd533a0bd2ab333ea1b4122627714e64002135b` | `nupp-lang/smithy-nupp@nupp.pin.json` on destination commit `cbaaad53bf59fb791eac32e0d473d7fd24f3eaa3` |
| Floor policy (`fixed`, `rolling` or `reset-at-major`) | rolling, with the compiler pinned for each milestone and moved only by a reviewed spec change followed by the full conformance suite | Accepted r2 architecture and the destination compiler-pin guard |
| Toolchain: Nupp compiler | `core-dev` commit `6fd533a0bd2ab333ea1b4122627714e64002135b` | `nupp.pin.json`, `bin/nupp`, and `packages/smithy-compat` on destination commit `cbaaad53bf59fb791eac32e0d473d7fd24f3eaa3` |
| Platform: arm64 hosts | Ubuntu 24.04 arm64 in CI; macOS arm64 for the pinned local toolchain | `.github/workflows/smithy-nupp.yml` and `nupp.pin.json` on destination commit `cbaaad53bf59fb791eac32e0d473d7fd24f3eaa3` |

## Authorizations

Each line is `yes` or `no`. A worker treats anything not listed as `no`.

- Live AWS calls in validation: no
- Cost-bearing benchmarks: no
- External usage search (GitHub and internal code search) for the breaking-change report: yes
- Task text in destination PRs (`share: true` in a design spec): yes
- Package publication: no (the `smithy-nupp-rewrite-release` sign-off authorizes the preview)
