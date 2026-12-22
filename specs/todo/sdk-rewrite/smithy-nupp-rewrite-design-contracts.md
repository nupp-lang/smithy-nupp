# Smithy Nupp rewrite: auth contracts design

The identity, resolver, signer, auth scheme and identity cache contracts in `smithy.auth`, which the client pipeline, the signers and the credential sources share. It answers AR2.2 and AR3.2 of `smithy-nupp-rewrite-architecture`.

## Requirements
### Requirement I1: Shared contracts
1. `smithy.auth` SHALL hold `Identity`, `IdentityResult`, `IdentityResolver`, `Signer`, `SignResult`, `AuthException`, `AuthScheme`, `AuthSchemeOption`, `AuthSchemeResolverParams` and `AuthSchemeResolver`, and SHALL import no client package, so shared signers and credential sources implement them without the client (AR2.2).
2. Each public name SHALL be Smithy-Java's, as a function where Smithy-Java has a static member of an interface, and this spec SHALL record each place it differs (AR2.2).
### Requirement I2: Choosing auth
1. An `AuthSchemeResolver` SHALL order a call's auth options, and `smithy.api#noAuth` SHALL be a scheme like any other, with a resolver that always succeeds and a signer that changes nothing, so the attempt loop that D4 holds to these contracts has one path for every option (AR3.2).
### Requirement I3: Identity cache
1. `CachingIdentityResolver` SHALL keep a resolved identity until its refresh windows, refresh it on the call that needs it, and keep returning an unexpired cached identity when a refresh fails (AR3.2).

## Scope
This design owns the `auth-signing` area of the architecture's `## Major component contracts` up to the provider schemes: scheme options, the identity, resolver and signer contracts and per-attempt signing. It owns the `Auth contracts` row of `## Components`, the `Auth scheme, identity resolver, caching, signer contracts` row of `## Runtime roles` and the Smithy-Java reference mapping for `auth-api/src/main/java/software/amazon/smithy/java/auth/api/identity/IdentityResolver.java`. Its package is `smithy.auth` at level 2, which imports `smithy.http`, `smithy.model` and `smithy.schema`. It builds on the `smithy.schema` stubs of `smithy-nupp-rewrite-design-core-schema`, `Context` and `ApiOperation` among them, and on `HttpRequest` of `smithy-nupp-rewrite-design-http`, and redefines none of their symbols.

The landed contracts move from `smithy.client` to `smithy.auth`, as the architecture's D9 says, and keep their shapes. This design adds `AuthSchemeOption`, `AuthSchemeResolverParams`, `AuthSchemeResolver`, the resolver chain, the null signer, the no-auth scheme, the two shared scheme resolvers and `CachingIdentityResolver`. It adds `expirationTime` to `Identity` and `invalidate` to `IdentityResolver`.

Out of scope: the SigV4, SigV4a and S3 Express schemes and signers, which `smithy-nupp-rewrite-build-sigv4` builds; the credential chain and its sources, which `smithy-nupp-rewrite-design-credential-chain` designs; Smithy-Java's `AuthSchemeFactory`, a service-loader hook, since a client gets its schemes from its configuration; the cache's proactive refresh on a background executor, since calls are blocking and the SDK starts no thread.

Not designed here: the event signer of an auth scheme, Smithy-Java's `AuthScheme.eventSigner`, which `smithy-nupp-rewrite-design-streaming` designs with event streams; a non-recoverable identity failure, Smithy-Java's `NonRecoverableIdentityException`, which `smithy-nupp-rewrite-design-credential-chain` designs with the sources that raise it.

## Files
Package: `smithy.auth` at `packages/smithy-auth/`. These changes land in this PR:
- The auth contracts move from the client's `packages/smithy-client/src/smithy/client/auth.nupp` to `packages/smithy-auth/src/smithy/auth/`, split into `identity.nupp`, `signer.nupp` and `scheme.nupp` beside the new `cache.nupp`, with `init.nupp` exporting them. `smithy.client` stops exporting the auth names. The client's `auth.nupp` keeps the client's own auth choice, `selectAuth`, which moves there from `pipeline.nupp` and isn't exported; it keeps its rule and takes the operation, the client's schemes and its resolvers in place of the whole call. The users of the contracts, `pipeline.nupp` and the tests of `smithy-client`, `smithy.aws`'s `sigv4.nupp`, `smithy.dynamic`'s `client.nupp` and its `stubtest`, and the conformance invoker, import them from `smithy.auth`.
- `Identity.expirationTime` and `IdentityResolver.invalidate` are members every implementor writes, so the landed identities and resolvers gain them: `AwsCredentialsIdentity` and the test identities return nil, and the fixed resolver and the test resolver do nothing on `invalidate`. The landed `StaticIdentityResolver` record becomes internal, as Smithy-Java's package-private `StaticIdentityResolver` is, and `identityResolverOf` builds it, as Smithy-Java's `IdentityResolver.of` does; its users call `identityResolverOf`.
- `scripts/bootstrap.sh`, `scripts/check-all.sh` and `scripts/test-bootstrap.sh` add `smithy-auth` after `smithy-schema`, and give it and every package that imports the client its root. `bootstrap.sh` regenerates the manifests.

| Path | Holds | Lands with |
| --- | --- | --- |
| `packages/smithy-auth/src/smithy/auth/identity.nupp` | stub | spec |
| `packages/smithy-auth/src/smithy/auth/signer.nupp` | stub | spec |
| `packages/smithy-auth/src/smithy/auth/scheme.nupp` | stub | spec |
| `packages/smithy-auth/src/smithy/auth/cache.nupp` | stub | spec |
| `packages/smithy-auth/src/smithy/auth/init.nupp` | build | spec |
| `scripts/depcheck/rules/smithy-auth.txt` | build | spec |
| `packages/smithy-auth/tests/contracttest.nupp` | build | spec |

- `packages/smithy-auth/surface.json` records the new surface, and `packages/smithy-client/surface.json` drops the auth names.
- `packages/smithy-auth/tests/contracttest.nupp` checks the contract's values, `SignResult`'s and `CachingIdentityResolver`'s defaults and the fixed resolver of `identityResolverOf` without calling a stub, so the package's test step runs before the stubs are filled.

## Symbols and signatures
The stubs give every signature; this section says what they can't.

- `Identity` (`identity.nupp`): Smithy-Java's `Identity`. `expirationTime` returns epoch seconds, or nil for an identity that doesn't expire. Smithy-Java gives it a default body; here every identity writes it, as every member of the landed interfaces is written by its implementor.
- `IdentityResult` (`identity.nupp`): Smithy-Java's `IdentityResult`, as a record with `identity`, `error` and `resolver`. An error text and a resolver name hold no secret. Smithy-Java's `unwrap` is left out: a caller reads `identity` and `error`, since errors are values.
- `IdentityResolver` (`identity.nupp`): Smithy-Java's `IdentityResolver`. `identityType` is a text, such as `"aws.credentials"`, because Nupp has no class identity. `invalidate` is written by every resolver; one that keeps no identity does nothing.
- `identityResolverOf` (`identity.nupp`): Smithy-Java's `IdentityResolver.of(identityType, identity)`, as a function, because a Nupp interface holds no function. It returns the landed fixed resolver, now an internal record, as Smithy-Java's `StaticIdentityResolver` is package-private. It isn't a stub: the landed record already does what it returns.
- `chainIdentityResolvers` (`identity.nupp`): Smithy-Java's `IdentityResolver.chain`, as a function, because a Nupp interface holds no function. D1 gives its rules.
- `Signer`, `SignResult` and `AuthException` (`signer.nupp`): Smithy-Java's types of the same names, moved unchanged, except that `SignResult.signature` defaults to `""`, as Smithy-Java's one-argument constructor does. `Signer` has no `close`: no signer holds a resource.
- `nullSigner` (`signer.nupp`): Smithy-Java's `Signer.nullSigner`, as a function.
- `AuthScheme` (`scheme.nupp`): Smithy-Java's `AuthScheme`, moved unchanged. `identityResolver` takes the client's resolvers as a list and picks one, where Smithy-Java looks one up by class in `IdentityResolvers`; so there is no `requestClass`, `identityClass` or `IdentityResolvers`. Every request is an `HttpRequest`.
- `AuthSchemeOption` and `AuthSchemeResolverParams` (`scheme.nupp`): Smithy-Java's records of the same names. A nil override is Smithy-Java's empty `Context`.
- `AuthSchemeResolver` (`scheme.nupp`): Smithy-Java's `AuthSchemeResolver`. `defaultAuthSchemeResolver` and `noAuthSchemeResolver` are its `DEFAULT` and `NO_AUTH`, as functions, so no package-level value calls a stub.
- `noAuthAuthScheme` (`scheme.nupp`): Smithy-Java's `AuthScheme.noAuthAuthScheme`. Its resolver is internal, its `identityType` is `"smithy.api#noAuth"`, and it never fails.
- `CachingIdentityResolver` (`cache.nupp`): Smithy-Java's `CachingIdentityResolver`, built with named fields in place of its builder: `delegate`, `prefetchBuffer`, `mandatoryRefreshWindow`, `allowExpiredCredentials`, `refreshBackoffMin`, `refreshBackoffMax` and `clock`, with Smithy-Java's defaults. Durations are seconds. Smithy-Java's `staleRefreshDelay` is the backoff pair. Its `executor`, `proactiveRefresh` and `closeDelegate` are left out, since no refresh runs in the background, and so is `identityMatcher`: `invalidate` matches the cached identity itself. Its settings are readable fields, where Smithy-Java's builder only sets them, since the named fields are the builder. D3 gives the rules.

## Contracts
### D1: Identity resolution
A resolver returns an `IdentityResult` with an identity or an error, and a chain returns the first success.

| Input | Expected |
| --- | --- |
| `identityResolverOf("aws.credentials", i):resolveIdentity(c)`, twice | `identity` is `i` both times; `identityType()` is `"aws.credentials"` |
| `chainIdentityResolvers({a, b})` where `a` fails with `"none"` and `b` returns `i` | `identity` is `i`; `b` is asked after `a` |
| `chainIdentityResolvers({a, b})` where `a` returns `i` | `identity` is `i`; `b` is not asked |
| `chainIdentityResolvers({a, b})` where both fail, with `"x"` and `"y"` | `identity` is nil; `error` names `"x"` then `"y"`; `resolver` is `"IdentityResolverChain"` |
| `chainIdentityResolvers({a, b}):identityType()` | `a:identityType()` |
| `chainIdentityResolvers({a, b}):invalidate(i)` | `a` and `b` are each told `i` |
| `chainIdentityResolvers({})` | Raises |

### D2: Schemes and scheme resolvers
The no-auth scheme and the two shared resolvers.

| Input | Expected |
| --- | --- |
| `noAuthAuthScheme():schemeId()` | `smithy.api#noAuth` |
| `noAuthAuthScheme():identityResolver({})` and `identityResolver({r})` | A resolver both times, whose result has an identity and no error |
| `noAuthAuthScheme():signer():sign(req, i, c)` | `SignResult` with `signedRequest` `req` and `signature` `""`; no failure |
| `nullSigner():sign(req, i, c)` | The same |
| `noAuthAuthScheme():getSignerProperties(c)` and `getIdentityProperties(c)` | Empty contexts |
| `defaultAuthSchemeResolver()` for an operation whose `effectiveAuthSchemes` is `aws.auth#sigv4`, `smithy.api#httpBearerAuth` | Two options in that order, with nil overrides |
| `defaultAuthSchemeResolver()` for an operation with no `effectiveAuthSchemes` | No option |
| `noAuthSchemeResolver()` for any params | One option, `smithy.api#noAuth` |

### D3: Identity cache
`CachingIdentityResolver` returns its cached identity until a refresh window and refreshes on the call that needs it. Times are seconds from the identity's resolution at `t`, with a fake `clock`.

| Input | Expected |
| --- | --- |
| Two calls, the delegate's identity has no expiry | One delegate call; the same identity |
| Expiry at `t + 3600`, so a 60-minute lifetime and a 15-minute advisory window, a call at `t + 2699` | The cached identity; no delegate call |
| The same, a call at `t + 2700`, the advisory time, and the delegate returns a new identity | The new identity |
| The same, a call at `t + 2700`, and the delegate fails | The cached identity |
| Expiry at `t + 3600`, a call at `t + 3540`, the mandatory time, and the delegate fails | The cached identity, which is still unexpired |
| Expiry at `t + 600`, a lifetime of 10 minutes, a call at `t + 300` | A delegate call, as the advisory window is 5 minutes |
| A lifetime of 20 minutes, of 89 minutes and of 90 minutes | Advisory windows of 5, 15 and 60 minutes |
| `prefetchBuffer = 120`, expiry at `t + 3600`, a call at `t + 3480` | A delegate call |
| `mandatoryRefreshWindow = 600` with an advisory window of 300 | A mandatory window of 300 |
| An expired cached identity and a failing delegate | The delegate's failure |
| The same with `allowExpiredCredentials = true` | The expired identity |
| A failed refresh with a cached identity, then a call 299 seconds later, with backoff 300 to 300 | No delegate call; the cached identity |
| The same, a call 300 seconds later | A delegate call |
| No cached identity and a failing delegate, twice | Two delegate calls, each failure returned; no backoff |
| `invalidate(i)` of the cached `i`, then a call | A delegate call |
| `invalidate(j)` of another identity, then a call | The cached identity; no delegate call |
| `identityType()` | The delegate's |

### D4: Auth per attempt
The pipeline resolves auth on each attempt, for the request it sends. The core client builds the attempt loop; this contract holds it to the auth contracts.

| Input | Expected |
| --- | --- |
| A call with options `a`, `b` from its `AuthSchemeResolver`, and a client that supports only `b` | `b`'s resolver and signer are used |
| A call whose first supported option's scheme finds no resolver | The next option is used |
| A call with no usable option | An `auth` failure before any request is sent |
| A call with option `smithy.api#noAuth` | The request is sent unsigned, and no identity resolver of the client is asked |
| A call retried once | The identity is resolved and the request signed once per attempt, after that attempt's endpoint is applied |
| A failed identity resolution | An `identity` failure naming no secret |

## Lifecycle and failure
An identity is immutable. A `CachingIdentityResolver` owns its cached identity and its refresh state, and is shared by the calls of one client; calls are blocking, so one refresh runs at a time, on the call that needs it. Nothing in `smithy.auth` holds a resource to close. A failure is a value: `IdentityResult.error` or `AuthException`, each with a fixed text that holds no identity, key or token. `chainIdentityResolvers` of an empty list raises, as a programming error.

## Integration
- `smithy-nupp-rewrite-design-core-client` builds the attempt loop on `AuthSchemeResolver`, `AuthScheme` and `IdentityResolver`, as D4 says, and holds the client's schemes and resolvers in its configuration.
- `smithy-nupp-rewrite-build-sigv4` implements `AuthScheme` and `Signer` for SigV4, SigV4a and S3 Express.
- `smithy-nupp-rewrite-design-credential-chain` implements `IdentityResolver` for its sources, moves `AwsCredentialsIdentity` into `smithy.credentials`, and caches through `CachingIdentityResolver`.
- `smithy-nupp-rewrite-design-streaming` adds the event signer of an auth scheme.
- `smithy-nupp-rewrite-design-dynamic-client` passes its configured schemes and resolvers to the pipeline.

## Tests
- `schemetest/chain`: the cases of D1, in `packages/smithy-auth/tests/schemetest.nupp`.
- `schemetest/schemes`: the cases of D2.
- `cachetest/windows`: the window cases of D3, with a fake clock, in `packages/smithy-auth/tests/cachetest.nupp`.
- `cachetest/failures`: the failure, backoff and invalidation cases of D3.
- `authtest/perAttempt`: the cases of D4, through the one pipeline, in `packages/smithy-client/tests/authtest.nupp`, which the core client's tasks add, as Open items 1 says.
- `contracttest/contractValuesKeepTheirFieldsAndDefaults`: the contract's values, the fixed resolver, `SignResult`'s `""` signature and `CachingIdentityResolver`'s defaults (a 60 second mandatory window, a 300 to 600 second backoff, no prefetch buffer, no expired credentials and the system clock), which run before the stubs are filled, in `packages/smithy-auth/tests/contracttest.nupp`.
- `authtest/noSecretInFailures`: an identity failure and a signing failure carry no identity, key or token in their text, in the same file.
- Covers `C5`: `smithy-nupp-rewrite-design-core-client`, `authtest/perAttempt`, as Open items 1 says

## Oracles
- The auth contracts, the no-auth scheme and the identity cache: no oracle covers them; `## Tests` carries them. The signing vectors and SEP cases belong to `smithy-nupp-rewrite-build-sigv4`, and the credential refresh cases to `smithy-nupp-rewrite-design-credential-chain`.
- The local case suites check is not run: there is no `REWRITE_CASES` checkout on this host.

## Commands
- Stub build: `sh scripts/pkg.sh packages/smithy-auth check`.
- Tests: `sh scripts/pkg.sh packages/smithy-auth test` and `sh scripts/pkg.sh packages/smithy-client test`.
- Manifests: `sh scripts/bootstrap.sh --verify` and `sh scripts/test-bootstrap.sh`.
- Public surface: `nupp run src/smithy/compat/main.nupp surface --root ../..` from `packages/smithy-compat`.
- Spec checks: `python3 .github/rewrite/check_rewrite_docs.py rewrite --specs specs`.

## Decisions implemented
- AR2.2: `smithy.auth` is a public package and a one-way door.
- AR3.2: each attempt resolves its identity and signature for the request it sends.
- The architecture's D9: the auth contracts live in shared `smithy.auth`, and the AWS schemes on the client side.

## Task order
The contract helpers and the identity cache are level 2 and change different files, so they land side by side in one phase. The per-attempt test runs through the attempt loop, which the core client builds at level 3, so the core client's tasks add it.

## Breaking changes from previous version
None. The packages are pre-release, so moving the auth contracts out of `smithy.client` breaks no released API.

## Open items
1. The attempt loop that D4 holds to the auth contracts, with `authtest/perAttempt` and `authtest/noSecretInFailures`: `smithy-nupp-rewrite-design-core-client`.

<!-- task-graph -->
```mermaid
graph TD
  subgraph phase_smithy_nupp_rewrite_contracts_level_2["smithy-nupp-rewrite-contracts-level-2 Fill the auth contract stubs"]
    smithy_nupp_rewrite_contracts_schemes["smithy-nupp-rewrite-contracts-schemes Implement the resolver chain, the null signer, the no-auth scheme and the scheme resolvers"]
    smithy_nupp_rewrite_contracts_identity_cache["smithy-nupp-rewrite-contracts-identity-cache Implement CachingIdentityResolver"]
  end
  spec_smithy_nupp_rewrite_design_core_schema[["spec smithy-nupp-rewrite-design-core-schema"]]
  spec_smithy_nupp_rewrite_design_http[["spec smithy-nupp-rewrite-design-http"]]
  spec_smithy_nupp_rewrite_design_core_schema --> smithy_nupp_rewrite_contracts_schemes
  spec_smithy_nupp_rewrite_design_core_schema --> smithy_nupp_rewrite_contracts_identity_cache
  spec_smithy_nupp_rewrite_design_http --> smithy_nupp_rewrite_contracts_schemes
```
<!-- /task-graph -->

## Tasks
- [ ] `smithy-nupp-rewrite-contracts-level-2` Fill the auth contract stubs (**PARALLEL**) (**PHASE**)
  - [ ] `smithy-nupp-rewrite-contracts-schemes` Implement the resolver chain, the null signer, the no-auth scheme and the scheme resolvers
    - Depends on spec: `smithy-nupp-rewrite-design-core-schema`
    - Depends on spec: `smithy-nupp-rewrite-design-http`
    - Implements: I1.1, I1.2, I2.1, AR2.2, AR3.2, §D1, §D2
    - Replaces the body of `chainIdentityResolvers` in `packages/smithy-auth/src/smithy/auth/identity.nupp`, of `nullSigner` in `packages/smithy-auth/src/smithy/auth/signer.nupp`, and every stub body in `packages/smithy-auth/src/smithy/auth/scheme.nupp`, keeping each stub signature.
    - Uses: `smithy.auth`, `smithy.schema`, `smithy.model`, `smithy.http`
    - Adds `packages/smithy-auth/tests/schemetest.nupp`.
    - `schemetest/chain` and `schemetest/schemes` prove D1 and D2; the pre-ready checks pass.
    - Rollback: revert the PR; the stubs stay and still build.
  - [ ] `smithy-nupp-rewrite-contracts-identity-cache` Implement `CachingIdentityResolver`
    - Depends on spec: `smithy-nupp-rewrite-design-core-schema`
    - Implements: I3.1, AR3.2, §D3
    - Replaces every stub body in `packages/smithy-auth/src/smithy/auth/cache.nupp`, keeping each stub signature.
    - Uses: `smithy.auth`, `smithy.schema`
    - Adds `packages/smithy-auth/tests/cachetest.nupp`.
    - `cachetest/windows` and `cachetest/failures` prove D3 with a fake clock; the pre-ready checks pass.
    - Rollback: revert the PR; the stub stays and still builds.
