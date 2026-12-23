# Smithy Nupp rewrite: credential chain design

The modular credential chain, its slots and assembly, the AWS credentials identity, the profile file the chain reads, and the environment, profile key and process sources, in `smithy.credentials`. It answers AR6.1 of `smithy-nupp-rewrite-architecture` and the guide's modular credential chain requirements, `MCC1` to `MCC19`.

## Requirements
### Requirement CC1: One chain per identity type, assembled once
1. `IdentityChain` SHALL assemble its providers once, at construction, in the frozen slot order of `StandardProvider`, with each relative provider placed just before or after the slot it names, and SHALL be one long-lived resolver a client holds and closes (MCC2, MCC5, MCC7, MCC18).
2. Construction SHALL fail on two providers with one name or two providers claiming one standard slot, and on a resolver whose identity type isn't the chain's (MCC8).
3. A provider SHALL join the chain by being passed to `IdentityChain.create` beside this package's own, never by an SDK change or by re-listing the chain; a source package SHALL export `providers()`, the list an application passes (MCC1, MCC3).
### Requirement CC2: Resolution
1. Resolution SHALL try each resolver in order and return the first identity; with none it SHALL fail with one message naming each provider tried with its reason and each detected source whose module is missing, and hand the same parts to a diagnostics sink on the request context (MCC11, MCC12).
2. A terminal registration SHALL end assembly: no later provider joins (MCC9).
3. The winning provider's feature IDs SHALL be added to the request's `FEATURE_IDS`, the `smithy.auth` key the client's `CallContext` shares (MCC13).
4. Invalidation SHALL reach the resolver that produced the rejected identity, which passes it to its type-compatible children (MCC14).
5. No error text SHALL carry an access key, secret key, session token or process output (AR12.3).
### Requirement CC3: Setup and configuration
1. Assembly SHALL share one `ChainSetup`: the environment, the profile file parsed once, the explicit profile name, the region and the request properties; a resolver SHALL NOT keep the setup (MCC10).
2. An explicit profile name SHALL win over `AWS_PROFILE`, and an explicit profile that doesn't exist SHALL fail assembly where an ambient one is skipped (MCC16).
3. Each canonical-named source SHALL be addressable by name for another source, such as a role source's `source_profile` or `credential_source` (MCC4), and a profile's assume-role path SHALL be built and checked at assembly as a finite linear path with no cycle (MCC15).
4. Each standard slot SHALL have a cheap detection signal with no network or file read beyond the parsed profile, and a module suggestion for a missing module (MCC6).
### Requirement CC4: Sources and the identity
1. `AwsCredentialsIdentity` SHALL hold the access key, secret key, optional session token, expiration and account ID, and SHALL show no secret in its text (AR6.1, AR12.3).
2. The environment, profile static key, profile session key and `credential_process` sources SHALL resolve as Smithy-Java's `EnvironmentVariableIdentityResolver`, `StaticKeysHandler`, `SessionKeysHandler` and `CredentialProcessHandler` do (AR6.1).
3. A source whose failure needs action outside the SDK SHALL raise `NonRecoverableIdentityException`, which a caching resolver passes on with no refresh backoff (AR6.1).
4. The chain SHALL pass the modular credential chain suite, run from shared data by a runner this package supplies, before any credential provider task lands (MCC19).

## Scope
This design owns the `identity-credentials` area of the architecture's `## Major component contracts`, the `Credential chain` rows of `## Components` and `## Runtime roles`, the Smithy-Java reference mapping for `IdentityChain.java`, the `Modular credential chain suite` oracle row, the credential SEP case row, and the `SC6` and `MCC1`–`MCC19` coverage rows. Its package is `smithy.credentials` at level 3, shared, which imports `smithy.auth`, `smithy.http`, `smithy.retry` and `smithy.schema`. It builds on the `smithy.auth` contracts of `smithy-nupp-rewrite-design-contracts` and redefines none of them.

It moves `AwsCredentialsIdentity` from `packages/smithy-aws/src/smithy/aws/sigv4.nupp` into `smithy.credentials` with Smithy-Java's members, and adds `NonRecoverableIdentityException` to `smithy.auth`, beside the cache that catches it, as Smithy-Java's `auth-api` holds it.

Out of scope: system properties, since Nupp has none, so the chain has no `JAVA_SYSTEM_PROPERTIES` slot; a background refresh executor, since calls are blocking and the SDK starts no thread, so the chain takes none.

Not designed here: the web identity, assume role, SSO, login, container and instance metadata sources, which `smithy-nupp-rewrite-build-credential-sources` builds in `smithy.awscreds`, registering through `ChainIdentityProvider`; the shared config settings other than credentials and the config file SEP's parser cases, which `smithy-nupp-rewrite-design-aws-shared` designs over the profile file this package parses, as Open items 2 says; the client's configured identity resolvers, which replace the chain for one client and keep invalidation (MCC17), which `smithy-nupp-rewrite-design-core-client` designs with the configuration, as Open items 3 says.

## Files
Package: `smithy.credentials` at `packages/smithy-credentials/`. These changes land in this PR:
- `AwsCredentialsIdentity` moves to `packages/smithy-credentials/src/smithy/credentials/identity.nupp`, and `packages/smithy-aws/src/smithy/aws/sigv4.nupp` imports it from there. `packages/smithy-aws/surface.json` drops it.
- `NonRecoverableIdentityException` is added in `packages/smithy-auth/src/smithy/auth/nonrecoverable.nupp`, a file of its own beside the contract files the contracts' tasks fill, and exported from `packages/smithy-auth/src/smithy/auth/init.nupp`, with `packages/smithy-auth/surface.json`.
- `scripts/bootstrap.sh`, `scripts/check-all.sh` and `scripts/test-bootstrap.sh` add `smithy-credentials` after `smithy-auth`, and give `smithy-aws` its root.

| Path | Holds | Lands with |
| --- | --- | --- |
| `packages/smithy-credentials/src/smithy/credentials/identity.nupp` | stub | spec |
| `packages/smithy-credentials/src/smithy/credentials/chain.nupp` | stub | spec |
| `packages/smithy-credentials/src/smithy/credentials/profile.nupp` | stub | spec |
| `packages/smithy-credentials/src/smithy/credentials/sources.nupp` | stub | spec |
| `packages/smithy-credentials/src/smithy/credentials/init.nupp` | build | spec |
| `packages/smithy-credentials/tests/contracttest.nupp` | build | spec |
| `scripts/depcheck/rules/smithy-credentials.txt` | build | spec |

- `packages/smithy-credentials/nupp.lua` and `packages/smithy-credentials/surface.json` are generated.
- `contracttest` checks the frozen slot order and the contract's records, calling no stub.

## Symbols and signatures
The stubs give every signature; this section says what they can't.

- `AwsCredentialsIdentity` (`identity.nupp`): Smithy-Java's `AwsCredentialsIdentity`, of the identity type `AWS_CREDENTIALS`, `"aws.credentials"`. `AwsCredentialsIdentity.create` takes the access key, the secret key and an `AwsCredentialsOptions` of `sessionToken`, `expirationTime` (epoch seconds) and `accountId`, this SDK's record for Smithy-Java's overloads of `create`; `secretAccessKey()`, `sessionToken()`, `accountId()` and `expirationTime()` read them. The secret and the token sit in private closures, so a field dump shows no secret.
- `NonRecoverableIdentityException` (`smithy.auth`): Smithy-Java's, a record with `message` and an optional `cause`, raised with `error`.
- `StandardProvider` (`chain.nupp`): Smithy-Java's enum as a string union of the slot names in order, `"ENVIRONMENT"`, `"WEB_IDENTITY_TOKEN_ENV"`, `"SHARED_CONFIG"`, `"PROFILE_SESSION_KEYS"`, `"PROFILE_STATIC_KEYS"`, `"PROFILE_ASSUME_ROLE"`, `"PROFILE_WEB_IDENTITY"`, `"PROFILE_SSO_SESSION"`, `"PROFILE_LEGACY_SSO"`, `"PROFILE_LOGIN"`, `"PROFILE_CREDENTIAL_PROCESS"`, `"ECS_CONTAINER"`, `"EC2_INSTANCE_METADATA"`, with `STANDARD_PROVIDERS` the frozen ordered list, and `isDetected(slot, environment)` and `moduleSuggestion(slot)` for the enum's methods, since an interface holds no function.
- `OrderingConstraint` (`chain.nupp`): Smithy-Java's sealed interface of `Standard`, `Before` and `After`, as one record with `kind` and `slot`, made by `standardSlot(slot)`, `beforeSlot(slot)` and `afterSlot(slot)`.
- `ChainIdentityProvider` (`chain.nupp`): Smithy-Java's interface: `name()`, `ordering()`, `featureIds()` and `setup(identityType, setup)`. `featureIds` is required where Smithy-Java defaults it to none: a cross-module override of an interface default whose body can't suspend is refused at the pin (NUPP2118), as `clienttest/interfaceDefaultProbe` checks. A source package exports `providers(): {ChainIdentityProvider}`, the list an application passes in `IdentityChainOptions.providers`.
- `ChainSetup` and `NamedResolver` (`chain.nupp`): Smithy-Java's, with `environment`, `profileNameOverride`, `regionOverride`, `properties` (a `Context`), `profileFile()` and `profile()`, `markDetected`, `isDetected`, `addResolver`, `addTerminalResolver`, `isTerminal` and `resolvers`, and `sourceResolver(name)`, which MCC4 adds.
- `IdentityChain` (`chain.nupp`): Smithy-Java's, an `IdentityResolver`: `IdentityChain.create` takes the identity type and an `IdentityChainOptions` of `providers`, `environment`, `profileNameOverride`, `regionOverride` and `profileFile`, this SDK's record for Smithy-Java's overloads of `create`; `resolveIdentity`, `identityType`, `invalidate`, `providerNames` and `close`. `IDENTITY_CHAIN_DIAGNOSTICS` is the `Context` key of the diagnostics sink, Smithy-Java's `IdentityChain.DIAGNOSTICS`, a module constant since a Nupp record has no static field.
- `ChainResolutionDiagnostics` and `CredentialFeatureId` (`chain.nupp`): Smithy-Java's records; `CredentialFeatureId` is a `FeatureId` of `smithy.auth`, whose `FEATURE_IDS` key is Smithy-Java's `CallContext.FEATURE_IDS`, moved down so the chain, which may not import `smithy.client`, and the client write one set.
- `AwsProfileFile` and `AwsProfile` (`profile.nupp`): Smithy-Java's `aws-config` records: `AwsProfileFile.loadSilently(environment)`, `profile(name)`, `activeProfile(environment)`, and a profile's `property(name)` and `credentialSources()`, which returns the source property names where Smithy-Java returns its `AwsConfigCredentialSource` values. `ChainSetup`'s `isDetected` and `isTerminal` are public here, where Smithy-Java keeps `isTerminal` package-private, since a Nupp record has no package scope.
- `EnvironmentVariableIdentityResolver`, `EnvironmentCredentialProvider`, `SharedConfigProvider`, `StaticKeysHandler`, `SessionKeysHandler` and `CredentialProcessHandler` (`sources.nupp`): Smithy-Java's, with Smithy-Java's provider names and feature IDs (`Environment` `g`, `SharedConfig`, `ProfileSessionKeys` `n`, `ProfileStaticKeys` `n`, `ProfileCredentialProcess` `v` and `w`), each a `ChainIdentityProvider` except the environment resolver, an `IdentityResolver` that `EnvironmentCredentialProvider` registers.

## Contracts
### D1: Assembly
`IdentityChain.create` collects the providers, the ones this package holds and every provider in `options.providers`. It fails on a duplicate name or a second claim of one slot, sorts by slot order with each `beforeSlot` provider just before its slot and each `afterSlot` provider just after, in input order among themselves, then calls each provider's `setup` in order until one registers terminally.

| Input | Expected |
| --- | --- |
| Providers for `ENVIRONMENT`, `SHARED_CONFIG` and `ECS_CONTAINER`, passed in reverse | `providerNames()` in slot order |
| A provider `beforeSlot("ENVIRONMENT")` and one `afterSlot("ENVIRONMENT")` | before, environment, after |
| Two providers named `custom` | construction fails, naming `custom` |
| Two providers claiming `ENVIRONMENT` | construction fails, naming the slot |
| `PROFILE_CREDENTIAL_PROCESS` registers terminally | no later provider's `setup` runs |
| A resolver of `"aws.token"` in a chain of `"aws.credentials"` | construction fails, naming the provider and both types |
| `sourceResolver("profilestatickeys")` after `ProfileStaticKeys` registered | that resolver, matched without case; nil for a name no provider registered |
| Two providers in one assembly, the first calling `setProfileFile(file)` and the second `profileFile()` | the second gets that `file`, and no provider parses the files again in that assembly (CC3.1) |

### D2: Resolution and failure
| Input | Expected |
| --- | --- |
| Two resolvers, the first fails and the second returns an identity | the second's identity, and its feature IDs added to the request's |
| Every resolver fails | an error naming each provider and its reason in order, with no key or token in it |
| `AWS_CONTAINER_CREDENTIALS_FULL_URI` set and no `ECS_CONTAINER` provider | the error adds the slot's module suggestion; the diagnostics sink gets the providers tried and the suggestion |
| No resolver at all | an error that no credential provider was found |

### D3: Invalidation
The chain records which resolver returned each identity it hands out, keyed weakly by the identity, and invalidates that one; the resolver passes it to its children of a compatible type.

| Input | Expected |
| --- | --- |
| `invalidate` of an identity the second of two resolvers returned | only the second resolver's `invalidate` runs |
| `invalidate` of an identity the chain didn't hand out | every resolver of its type is invalidated, as Smithy-Java's `invalidate` does |
| `invalidate` of an identity of another type | no resolver is invalidated |

### D4: Profile selection and source paths
`SharedConfigProvider` takes the profile file from the setup or loads it once, picks the profile and records it on the setup, marks the profile slots it configures, and walks a role profile's `source_profile` chain, failing on a loop; the role source then finds its source through `ChainSetup.sourceResolver`.

| Input | Expected |
| --- | --- |
| `profileNameOverride = "work"` and `AWS_PROFILE=home` | the `work` profile |
| No override, `AWS_PROFILE=home` | the `home` profile |
| Neither | the `default` profile |
| `profileNameOverride = "missing"` | assembly fails, naming the profile |
| `AWS_PROFILE=missing` | the profile slots are skipped, and assembly goes on |
| `a` with `role_arn` and `source_profile = b`, `b` with static keys | the path `a` then `b` is built at assembly through `sourceResolver` |
| `a` sourcing `b` and `b` sourcing `a` | assembly fails, naming the loop |

### D5: Sources
The process source registers terminally: once a profile names `credential_process`, the chain stops there, as Smithy-Java's does.

| Input | Expected |
| --- | --- |
| `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_SESSION_TOKEN` and `AWS_ACCOUNT_ID` set | credentials with the token and the account ID |
| `AWS_ACCESS_KEY_ID` alone | a failure naming the two variables |
| A profile with `aws_access_key_id`, `aws_secret_access_key` and `aws_account_id` | static credentials with the account ID |
| The same with `aws_session_token` | session credentials, from the `PROFILE_SESSION_KEYS` slot |
| Half a key pair in a profile | a failure naming the profile |
| `credential_process` printing `Version` 1 with `AccessKeyId`, `SecretAccessKey`, `SessionToken`, `Expiration` and `AccountId` | those credentials, expiring at `Expiration` |
| A process that exits 2 with standard error `denied` | a failure that says `denied`, and never the process output |
| A process that runs past 60 seconds or prints more than 64 KiB | a failure naming the limit |
| `Version` 2 | a failure naming the version |

## Lifecycle and failure
A chain is built once per client or shared by clients, and `close` closes each resolver once, even when two names share one. A failed construction closes the resolvers it made. No resolver keeps the setup. A non-recoverable failure passes through the cache to the caller with no backoff; a recoverable one is an `IdentityResult` error.

### D6: The profile file
| Input | Expected |
| --- | --- |
| `[profile work]` in the config file and `[work]` in the credentials file | one `work` profile with both files' properties, the credentials file's winning a clash |
| `[default]` in either file | the `default` profile |
| `AWS_CONFIG_FILE` and `AWS_SHARED_CREDENTIALS_FILE` set | those files instead of `~/.aws/config` and `~/.aws/credentials` |
| Neither file exists | `loadSilently` returns nil |
| `aws_access_key_id` asked as `AWS_ACCESS_KEY_ID` | its value, matched without case |
| `activeProfile` with `AWS_PROFILE=home` | the `home` profile, else `default` |

## Integration
- `smithy-nupp-rewrite-design-aws-shared` gives each AWS client a default `IdentityChain` per identity type its schemes need, as a plugin, since `smithy.client` doesn't import this package; `smithy-nupp-rewrite-design-core-client` lets a resolver the client sets replace it.
- `smithy-nupp-rewrite-build-credential-sources` registers its sources through `ChainIdentityProvider`, each in its slot, with its feature IDs.
- `smithy-nupp-rewrite-build-sigv4` signs with `AwsCredentialsIdentity` from this package.
- `smithy-nupp-rewrite-contracts-identity-cache` passes `NonRecoverableIdentityException` on from `CachingIdentityResolver` with no backoff, as Open items 1 says.

## Tests
- `contracttest/slotsKeepTheirOrderAndRecords`: `STANDARD_PROVIDERS`' order and the contract's records, in `packages/smithy-credentials/tests/contracttest.nupp`.
- `credentialstest/chainSuite`: every case of the modular credential chain suite on the pass list, through `IdentityChain`, in `packages/smithy-credentials/tests/credentialstest.nupp`.
- `chaintest/assembly`, `chaintest/resolution` and `chaintest/invalidation`: D1, D2 and D3, in `packages/smithy-credentials/tests/chaintest.nupp`.
- `profiletest/parsing`: D6, in `packages/smithy-credentials/tests/profiletest.nupp`.
- `sourcestest/profilesAndPaths`: D4, in `packages/smithy-credentials/tests/sourcestest.nupp`.
- `sourcestest/sources`: D5, with a process fixture.
- `sourcestest/noSecretInText`: prints each identity and each failure under every format verb, `tostring`, `string.format` with `%s` and `%q`, concatenation and an assertion's failure text, and finds no secret key, session token or process output.
- Covers `MCC1`: `smithy-nupp-rewrite-credentials-chain`, `chaintest/assembly`.
- Covers `MCC2`: `smithy-nupp-rewrite-credentials-chain`, `chaintest/assembly`.
- Covers `MCC3`: `smithy-nupp-rewrite-credentials-chain`, `chaintest/assembly`.
- Covers `MCC4`: `smithy-nupp-rewrite-credentials-chain`, `chaintest/assembly`.
- Covers `MCC5`: `smithy-nupp-rewrite-credentials-chain`, `chaintest/assembly`.
- Covers `MCC6`: `smithy-nupp-rewrite-credentials-chain`, `chaintest/resolution`.
- Covers `MCC7`: `smithy-nupp-rewrite-credentials-chain`, `chaintest/assembly`.
- Covers `MCC8`: `smithy-nupp-rewrite-credentials-chain`, `chaintest/assembly`.
- Covers `MCC9`: `smithy-nupp-rewrite-credentials-chain`, `chaintest/assembly`.
- Covers `MCC10`: `smithy-nupp-rewrite-credentials-chain`, `chaintest/assembly`.
- Covers `MCC11`: `smithy-nupp-rewrite-credentials-chain`, `chaintest/resolution`.
- Covers `MCC12`: `smithy-nupp-rewrite-credentials-chain`, `chaintest/resolution`.
- Covers `MCC13`: `smithy-nupp-rewrite-credentials-chain`, `chaintest/resolution`.
- Covers `MCC14`: `smithy-nupp-rewrite-credentials-chain`, `chaintest/invalidation`.
- Covers `MCC15`: `smithy-nupp-rewrite-credentials-sources`, `sourcestest/profilesAndPaths`.
- Covers `MCC16`: `smithy-nupp-rewrite-credentials-sources`, `sourcestest/profilesAndPaths`.
- Covers `MCC17`: `smithy-nupp-rewrite-design-core-client`, `clienttest/configuredIdentityResolver`, as Open items 3 says.
- Covers `MCC18`: `smithy-nupp-rewrite-credentials-chain`, `chaintest/assembly`.
- Covers `MCC19`: `smithy-nupp-rewrite-credentials-suite`, `credentialstest/chainSuite`.
- Covers `SC6`: `smithy-nupp-rewrite-credentials-sources`, `credentialstest/chainSuite`.

## Oracles
The modular credential chain suite, `shared/modular-credential-chains/tests.json` of the SEP repository at `7dcea731f5927d0bfa954cae8edc9744e20f0d82`, vendored into `packages/smithy-credentials/tests/vectors/` with its manifest, as D5 of the foundation design note says, and run from a pass list. The credential SEP case row's `env-credentials.md § Test cases` and `credentials-provider-chain-search-precedence/tests.json` run here too; its credential refresh and source account ID cases belong to the sources that refresh and the AWS shared design. The reference is Smithy-Java at `98f5aad`: `aws/aws-credential-chain/src/main/java/software/amazon/smithy/java/aws/credentials/chain/`.

## Commands
- `sh scripts/pkg.sh smithy-credentials check` and `sh scripts/pkg.sh smithy-credentials test`
- `sh scripts/depcheck/run.sh`

## Decisions implemented
- A provider joins only by being passed in `options.providers`, explicit registration, which MCC3 accepts where automatic discovery is impossible. It is impossible at the pin: a computed `require` cannot add a module to the build, and a module the build didn't select is not found (`docs/learn/projects/build.md:62-65` of the compiler at `6fd533a`), so a source package's module must be imported to exist. A caller adds one provider without re-listing the chain, and a source package's `providers()` is that list.
- `EnvironmentCredentialProvider` and `EnvironmentVariableIdentityResolver` live here, where Smithy-Java keeps them in `aws-client-core`: a form the levels need, since `ChainIdentityProvider` is this package's and `smithy.aws`, at level 4, is above it.
- The profile file lives here, not in `smithy.aws`: Smithy-Java's chain module imports `aws-config` for it, and `smithy.aws`, at level 4, imports this package.
- `NonRecoverableIdentityException` lives in `smithy.auth`, where Smithy-Java's `auth-api` holds it, since `CachingIdentityResolver` catches it.
- Invalidation goes to the resolver that produced the identity, as MCC14 says; Smithy-Java invalidates every resolver of the type, which this keeps for an identity the chain didn't hand out.

## Task order
The suite's runner lands first, alone, so every chain and source task runs against it; then the chain and the profile file land side by side, in separate files; then the sources, whose profile selection and paths read parsed profiles.

## Breaking changes from previous version
None. The packages are pre-release; `AwsCredentialsIdentity` moves from `smithy.aws` with no released user.

## Open items
1. `NonRecoverableIdentityException` passed on with no backoff by `CachingIdentityResolver`: `smithy-nupp-rewrite-contracts-identity-cache`.
2. The shared config settings and the config file SEP's parser cases, over `AwsProfileFile`: `smithy-nupp-rewrite-design-aws-shared`.
3. A client's configured identity resolver replacing the chain and keeping invalidation (MCC17): `smithy-nupp-rewrite-design-core-client`.

<!-- task-graph -->
```mermaid
graph TD
  subgraph phase_smithy_nupp_rewrite_credentials_suite_level_3["smithy-nupp-rewrite-credentials-suite-level-3 Land the modular credential chain suite's runner"]
    smithy_nupp_rewrite_credentials_suite["smithy-nupp-rewrite-credentials-suite Vendor the suite and run it from a pass list"]
  end
  subgraph phase_smithy_nupp_rewrite_credentials_level_3["smithy-nupp-rewrite-credentials-level-3 Build the chain and the profile file"]
    smithy_nupp_rewrite_credentials_chain["smithy-nupp-rewrite-credentials-chain Build IdentityChain and its assembly"]
    smithy_nupp_rewrite_credentials_profile["smithy-nupp-rewrite-credentials-profile Parse the profile file and pick the profile"]
  end
  subgraph phase_smithy_nupp_rewrite_credentials_sources_level_3["smithy-nupp-rewrite-credentials-sources-level-3 Build the identity and the sources over the chain and the profile file"]
    smithy_nupp_rewrite_credentials_sources["smithy-nupp-rewrite-credentials-sources Build the identity and the environment, profile key and process sources"]
  end
  spec_smithy_nupp_rewrite_design_contracts[["spec smithy-nupp-rewrite-design-contracts"]]
  smithy_nupp_rewrite_credentials_suite --> smithy_nupp_rewrite_credentials_chain
  smithy_nupp_rewrite_credentials_suite --> smithy_nupp_rewrite_credentials_profile
  smithy_nupp_rewrite_credentials_chain --> smithy_nupp_rewrite_credentials_sources
  smithy_nupp_rewrite_credentials_profile --> smithy_nupp_rewrite_credentials_sources
  spec_smithy_nupp_rewrite_design_contracts --> smithy_nupp_rewrite_credentials_suite
  spec_smithy_nupp_rewrite_design_contracts --> smithy_nupp_rewrite_credentials_chain
  spec_smithy_nupp_rewrite_design_contracts --> smithy_nupp_rewrite_credentials_sources
```
<!-- /task-graph -->

## Tasks
- [ ] `smithy-nupp-rewrite-credentials-suite-level-3` Land the modular credential chain suite's runner (**PHASE**)
  - [ ] `smithy-nupp-rewrite-credentials-suite` Vendor the suite and run it from a pass list
    - Depends on spec: `smithy-nupp-rewrite-design-contracts`
    - Implements: CC4.4
    - Adds `packages/smithy-credentials/tests/credentialstest.nupp`, `packages/smithy-credentials/tests/vectors/` and `packages/smithy-conformance/passlists/credential-chain.txt`.
    - Uses: `smithy.credentials`, `smithy.auth`, `smithy.conformance`
    - `credentialstest/chainSuite` runs every suite case through `IdentityChain`, with the cases the stubs can't pass off the pass list, which reports them and fails no build; the pre-ready checks pass.
    - Rollback: revert the PR; the stubs stay and still build.
- [ ] `smithy-nupp-rewrite-credentials-level-3` Build the chain and the profile file (**PARALLEL**) (**PHASE**)
  - [ ] `smithy-nupp-rewrite-credentials-chain` Build `IdentityChain` and its assembly
    - Depends on spec: `smithy-nupp-rewrite-design-contracts`
    - Implements: CC1.1, CC1.2, CC1.3, CC2.1, CC2.2, CC2.3, CC2.4, CC3.1, CC3.4, §D1, §D2, §D3
    - Replaces every stub body in `packages/smithy-credentials/src/smithy/credentials/chain.nupp`, keeping each stub signature.
    - Uses: `smithy.credentials`, `smithy.auth`, `smithy.schema`
    - Adds `packages/smithy-credentials/tests/chaintest.nupp`.
    - `chaintest/assembly`, `chaintest/resolution` and `chaintest/invalidation` prove D1 to D3 with test providers, and the suite's assembly and resolution cases join the pass list; the pre-ready checks pass.
    - Rollback: revert the PR; the stubs stay and still build.
  - [ ] `smithy-nupp-rewrite-credentials-profile` Parse the profile file and pick the profile
    - Implements: §D6
    - Replaces every stub body in `packages/smithy-credentials/src/smithy/credentials/profile.nupp`, keeping each stub signature.
    - Uses: `smithy.credentials`
    - Adds `packages/smithy-credentials/tests/profiletest.nupp`.
    - `profiletest/parsing` proves D6 on fixture files; the pre-ready checks pass.
    - Rollback: revert the PR; the stubs stay and still build.
- [ ] `smithy-nupp-rewrite-credentials-sources-level-3` Build the identity and the sources over the chain and the profile file (**PHASE**)
  - [ ] `smithy-nupp-rewrite-credentials-sources` Build the identity and the environment, profile key and process sources
    - Depends on spec: `smithy-nupp-rewrite-design-contracts`
    - Implements: CC2.5, CC3.2, CC3.3, CC4.1, CC4.2, CC4.3, §D4, §D5
    - Replaces every stub body in `packages/smithy-credentials/src/smithy/credentials/identity.nupp` and `packages/smithy-credentials/src/smithy/credentials/sources.nupp`, keeping each stub signature.
    - Uses: `smithy.credentials`, `smithy.auth`, `smithy.schema`
    - Adds `packages/smithy-credentials/tests/sourcestest.nupp` and `packages/smithy-credentials/tests/fixtures/`.
    - `sourcestest/sources`, `sourcestest/profilesAndPaths` and `sourcestest/noSecretInText` prove D4 and D5 over fixture profile files, each provider's `setup` called on a `ChainSetup` the test builds, and the suite's source cases and `env-credentials.md § Test cases` join the pass list; the pre-ready checks pass.
    - Rollback: revert the PR; the stubs stay and still build.
