# Smithy Nupp rewrite: core client design

The client every generated and dynamic client is: its configuration and their precedence, the one pipeline with its interceptors and attempt loop, the plugins, the error type and the protocol and transport contracts, in `smithy.client`. It answers AR3.1 and AR12.1 of `smithy-nupp-rewrite-architecture`.

## Requirements
### Requirement CL1: Configuration
1. A client's configuration SHALL be one snapshot taken at construction, which no call changes and no request reads from an external source (AR3.1).
2. Each value SHALL resolve by one precedence, a call's override over the client's explicit setting over a plugin's value over the default, and SHALL report which of these it came from (AR3.1, C10).
3. Plugins SHALL apply once each, in phase order, with child plugins after their parent, and a plugin SHALL change behavior only through what it registers, so a client without it is unchanged (AR3.1, A5).
4. Identity resolvers the client sets SHALL replace every default resolver of their identity type and keep its invalidation (AR3.1, MCC17).
### Requirement CL2: The pipeline
1. Every call SHALL run through `ClientPipeline.execute`: serialize once, then attempts until success or a final failure, then complete once (AR3.1, A3, A6).
2. Each attempt SHALL resolve the endpoint, pick the auth scheme, resolve the identity and sign the request it sends, as D4 of `smithy-nupp-rewrite-design-contracts` says (AR3.1, A6, C5).
3. A failed attempt SHALL retry only when the retry strategy grants a token and `canReplay` allows the body, waiting the token's delay (AR3.1).
4. The interceptors SHALL run at each hook in Smithy-Java's order, the read hooks seeing and the modify hooks replacing the value of that phase (AR3.1).
5. A pipeline SHALL take only an HTTP protocol and an HTTP transport, which its types hold, as Smithy-Java's `validateProtocolAndTransport` checks (AR3.1).
### Requirement CL3: Errors
1. Every failure SHALL be an `SdkError` with its category, the operation, and the status, code and request ID a response gave, and SHALL carry no body, header, credential or signature in its text (AR12.1, AR12.3).
2. An `SdkError` SHALL say how it may be retried, as a `RetryInfo`: a modeled error by its traits, a throttle or a transient status by Smithy-Java's rules, a transport failure by its transfer state (AR12.1).
### Requirement CL4: Plugins the core ships
1. `EndpointRulesPlugin` SHALL install the endpoint rules resolver of the service's `smithy.rules#endpointBdd` trait when the client sets no resolver (AR3.1).
2. `HttpChecksumPlugin` and `RequestCompressionPlugin` SHALL read the `httpChecksum` and `requestCompression` traits and apply the `smithy.http` checksum and compression policies, and the flexible checksum, chunky checksum and request compression SEP cases SHALL pass through a client call (AR3.1).
3. `OperationMetricsPlugin` SHALL record the call, attempt, serialization, deserialization, endpoint, identity and signing durations and the attempt and error counts, each with attributes that keep `smithy.telemetry`'s allow list (AR12.3).

## Scope
This design owns the `client-configuration`, `client-execution-pipeline` and `error-handling` areas of the architecture's `## Major component contracts`, the `Client core` rows of `## Components` and `## Runtime roles`, the Smithy-Java reference mapping for `ClientPipeline.java`, the configuration precedence and the checksum and compression SEP case rows, and the `A3`, `A5`, `A6`, `A13` and `C10` coverage rows. Its package is `smithy.client` at level 3, client side, which imports `smithy.auth`, `smithy.endpoints`, `smithy.http`, `smithy.model`, `smithy.retry`, `smithy.schema` and `smithy.telemetry`.

It audits the landed `smithy.client`. It keeps `ClientConfig`, `ClientCall`, `ClientPipeline`, `ClientProtocol`, `HttpClientProtocol`, `ProtocolRegistry`, `SdkError` and the error helpers of `http.nupp`. `ClientPipeline` and `ClientCall` stay internal, as in Smithy-Java. It adds `Client`, `RequestOverrideConfig`, the plugin and interceptor contracts, the call and client context keys and the plugins the core ships.

Out of scope: a tracing interceptor, which Smithy-Java has none of; a background refresh or an executor, since calls are blocking and the SDK starts no thread.

Not designed here: the AWS default credential chain plugin and the shared settings' precedence over the environment and the profile file, which `smithy-nupp-rewrite-design-aws-shared` designs over this precedence, as Open items 1 says; the dynamic client's half of `clienttest/parity`, which `smithy-nupp-rewrite-design-dynamic-client` designs; the generated client's dependency range and its additions, `compattest/rangeAndAdditions`, which `smithy-nupp-rewrite-build-test-services` checks, as Open items 2 says.

## Files
Package: `smithy.client` at `packages/smithy-client/`. These changes land in this PR:
- `SdkError` gains the `RetryInfo` members `isRetrySafe`, `isThrottle` and `retryAfterMs` in `packages/smithy-client/src/smithy/client/pipeline.nupp`, as stubs.
- `packages/smithy-client/src/smithy/client/init.nupp` exports the new names, with `packages/smithy-client/surface.json`.

| Path | Holds | Lands with |
| --- | --- | --- |
| `packages/smithy-client/src/smithy/client/client.nupp` | stub | spec |
| `packages/smithy-client/src/smithy/client/plugin.nupp` | stub | spec |
| `packages/smithy-client/src/smithy/client/interceptor.nupp` | stub | spec |
| `packages/smithy-client/src/smithy/client/keys.nupp` | build | spec |
| `packages/smithy-client/src/smithy/client/plugins.nupp` | stub | spec |
| `packages/smithy-client/tests/clienttest.nupp` | build | spec |
| `packages/smithy-client/tests/fixtures/staticowner/probe.nupp.in` | build | spec |

- `clienttest/staticOwnerProbe` runs with the package tests in CI, as D6 says.

## Symbols and signatures
The stubs give every signature; this section says what they can't.

- `Client` (`client.nupp`): Smithy-Java's `Client`: built from a `ClientConfig` and plugins, it owns its pipeline and closes it once. `call(operation, input, override)` runs one call, as Smithy-Java's protected `call`.
- `ConfigValue` and `ConfigSource` (`plugin.nupp`): this SDK's records for C10, a value with the source it came from, `"override"`, `"client"`, `"plugin"` or `"default"`; `smithy-nupp-rewrite-design-aws-shared` adds `"environment"` and `"profile"` between `"client"` and `"plugin"`.
- `ClientSetting` (`plugin.nupp`): Smithy-Java's `ClientSetting`, as a record, with `putConfig` and `putConfigIfAbsent`, over a `Context`, keeping each key's `ConfigValue`; it sits beside `ClientPlugin`, which configures it, so `client.nupp` imports both with no cycle.
- `RequestOverrideConfig` (`client.nupp`): Smithy-Java's, the per-call settings: interceptors, identity resolvers, auth schemes, the retry strategy and a context over the client's.
- `ClientPlugin` and `ClientPluginPhase` (`plugin.nupp`): Smithy-Java's `ClientPlugin` and `ClientPlugin.Phase` (`"FIRST"`, `"BEFORE_DEFAULTS"`, `"DEFAULTS"`, `"AFTER_DEFAULTS"`, `"BEFORE_APPLY"`, `"APPLY"`, `"AFTER_APPLY"`, `"LAST"`); `configureClient`, `childPlugins` and `pluginPhase` are required members, not defaults, and `name` is this SDK's member: a client applies each name once, where Smithy-Java skips a plugin class it applied, since Nupp has no class identity. `orderPlugins` gives the order D2 states.
- `ClientInterceptor` (`interceptor.nupp`): Smithy-Java's interceptor as a record of optional hook functions, one field per hook, since an interface default can't be overridden across modules at the pin; `InputHook`, `RequestHook`, `ResponseHook` and `OutputHook` are Smithy-Java's hook records. `chainInterceptors(list)` is `ClientInterceptor.chain`. The hooks are Smithy-Java's twenty, `modifyBeforeCall` to `readAfterExecution`; Smithy-Java's `interceptCall`, which wraps a whole call, is left out, since no shipped plugin uses it.
- `CallContext` and `ClientContext` (`keys.nupp`): Smithy-Java's key holders as tables of `ContextKey`: `ENDPOINT`, `IDENTITY`, `RETRY_ATTEMPT`, `RETRY_MAX`, `RETRY_TOKEN`, `IDEMPOTENCY_TOKEN`, `FEATURE_IDS`, and `APPLICATION_ID`, `API_CALL_TIMEOUT`, `API_CALL_ATTEMPT_TIMEOUT`.
- `ClientTransport` (`client.nupp`): `http.HttpTransport`, the type that holds D5's check.
- `EndpointRulesPlugin`, `HttpChecksumPlugin`, `RequestCompressionPlugin`, `ApplyModelRetryInfoPlugin` and `OperationMetricsPlugin` (`plugins.nupp`): Smithy-Java's. `MetricsRecorder` is this SDK's interface the metrics plugin records to, in place of OpenTelemetry's `Meter`: `recordDuration(name, seconds, attributes)` and `addCount(name, count, attributes)`.

## Contracts
### D1: Precedence
| Input | Expected |
| --- | --- |
| A default retry strategy, a plugin's, the client's | the client's, source `"client"` |
| The same and a call's override | the override's, source `"override"`, for that call only |
| A plugin's `putConfigIfAbsent` after the client's `putConfig` | the client's |
| No setting | the default, source `"default"` |
| The `configuration-precedence-tests.json` cases this layer owns | each case's expected value and source |

### D2: Plugins
| Input | Expected |
| --- | --- |
| Plugins of phases `DEFAULTS` and `FIRST`, added in that order | `FIRST` applies first |
| One plugin added twice | it applies once |
| A plugin with two children | the parent, then the children in order |
| A client built with and without a plugin that adds one interceptor | the two differ only by that interceptor's effect |
| `identityResolvers` set on the client, and a plugin that adds a default resolver of the same type | only the client's resolver resolves, and its `invalidate` runs on a rejection |

### D3: Hooks and attempts
| Input | Expected |
| --- | --- |
| One interceptor recording each hook, a call that succeeds first time | `modifyBeforeCall`, `readBeforeExecution`, `modifyBeforeSerialization`, `readBeforeSerialization`, `readAfterSerialization`, `modifyBeforeRetryLoop`, `readBeforeAttempt`, `modifyBeforeSigning`, `readBeforeSigning`, `readAfterSigning`, `modifyBeforeTransmit`, `readBeforeTransmit`, `readAfterTransmit`, `modifyBeforeDeserialization`, `readBeforeDeserialization`, `readAfterDeserialization`, `modifyBeforeAttemptCompletion`, `readAfterAttempt`, `modifyBeforeCompletion`, `readAfterExecution`, once each |
| A throttle, then success, on a byte body | two attempts, each with its own endpoint, identity and signature, the strategy's delay between them, `readAfterExecution` once |
| A transport failure after a stream body's first byte | one attempt, and the transport's `SdkError` |
| Three throttles with a 3-attempt strategy | three attempts and the last throttle's `SdkError` |
| An interceptor that raises in `readBeforeAttempt` | the call fails with that error, `readAfterExecution` still runs once |

### D4: Errors
| Input | Expected |
| --- | --- |
| A modeled error with `@retryable(throttling: true)` | `isRetrySafe` `"yes"`, `isThrottle` true |
| Status 503 with no modeled error | retry safe, not a throttle |
| Status 429, or code `ThrottlingException` | a throttle |
| `Retry-After: 2` | `retryAfterMs` 2000 |
| A transport failure before any byte was sent | retry safe |
| Any `SdkError` with a request carrying a key and a token | no body, header, key or token in its text |

### D5: Protocol and transport
The pipeline takes a `ClientProtocol`, which builds and reads only `http.HttpRequest` and `http.HttpResponse`, and an `http.HttpTransport`, so no other pair type-checks. The architecture's D3 records it: this is the case of Smithy-Java's `validateProtocolAndTransport`.

| Input | Expected |
| --- | --- |
| An HTTP protocol over an HTTP transport | the pipeline builds |
| Any other pair | doesn't compile; no run-time check is needed |

### D6: The pipeline's constructor
`ClientPipeline` keeps its constructor, not Smithy-Java's static `of`: a static function can't return an owner whose cleanup is a method. At compiler `343b2c5` the probe fails with NUPP2131; `clienttest/staticOwnerProbe` checks it at the pin in CI with the package tests, and its result sits beside the architecture's D3.

| Input | Expected |
| --- | --- |
| The probe fixture: a static `of` returning `affine(Pipeline, Pipeline.close)` | refused with NUPP2131, as at `343b2c5`; `clienttest/staticOwnerProbe` fails the day the pinned compiler accepts it |
| `ClientPipeline(protocol = ..., transport = ...)` | an owner whose `close` closes the transport once |

### D7: Plugins the core ships
| Input | Expected |
| --- | --- |
| A service with `smithy.rules#endpointBdd` and no client resolver | `EndpointRulesPlugin` installs the rules resolver |
| The same and a client resolver | the client's resolver |
| `httpChecksum` with `requestAlgorithmMember` set to `CRC32` | the request carries `x-amz-checksum-crc32` |
| `httpChecksum` with `requestValidationModeMember` enabled and a response checksum | the response is validated before delivery, a streaming one through `streamChecksumBody` or `chunkedChecksumBody` |
| `requestCompression` with `gzip` and a body over the minimum size | a gzip body and `Content-Encoding: gzip` |
| `OperationMetricsPlugin` and one call of two attempts | one call duration, two attempt durations and an attempt count of 2, each with only allowed attributes |

## Lifecycle and failure
A client owns its pipeline, the pipeline its transport, and `close` closes each once. A call's attempt owns its response and closes it before the next attempt or the return. Completion runs once on every path, a raise included. A retry strategy is claimed by its client, so a second client refuses it.

## Integration
- Generated and dynamic clients build a `Client` and call through it.
- `smithy-nupp-rewrite-design-aws-shared` adds the AWS default credential chain as a plugin whose resolvers a client's own replace, and the environment and profile sources of D1.
- `smithy-nupp-rewrite-build-protocols-binding` implements `HttpClientProtocol` over `smithy.clientbinding`.
- `smithy-nupp-rewrite-design-streaming`'s `canReplay` and stream checksum bodies are what D3 and D7 call.

## Tests
- `clienttest/staticOwnerProbe`: D6, in `packages/smithy-client/tests/clienttest.nupp`.
- `clienttest/precedenceCases`: D1, with the configuration precedence SEP cases this layer owns on the pass list.
- `clienttest/pluginIsolation`: D2.
- `clienttest/configuredIdentityResolver`: D2's identity resolver case.
- `clienttest/attemptState`, `clienttest/completionOnce` and `clienttest/hookOrder`: D3.
- `clienttest/errors`: D4.
- `authtest/perAttempt` and `authtest/noSecretInFailures`: D4 of `smithy-nupp-rewrite-design-contracts` through the attempt loop, in `packages/smithy-client/tests/authtest.nupp`.
- `plugintest/shippedPlugins`: D7, and every flexible checksum, chunky checksum and request compression SEP case on the pass list through a client call on a recording transport, in `packages/smithy-client/tests/plugintest.nupp`.
- `clienttest/parity`: a call through `Client` and the same call built by hand run the same `ClientPipeline.execute` with equal results.
- Covers `A3`: `smithy-nupp-rewrite-client-attempt-loop`, `clienttest/parity`.
- Covers `A5`: `smithy-nupp-rewrite-client-config`, `clienttest/pluginIsolation`.
- Covers `A6`: `smithy-nupp-rewrite-client-attempt-loop`, `clienttest/attemptState`.
- Covers `A13`: `smithy-nupp-rewrite-build-test-services`, `compattest/rangeAndAdditions`, as Open items 2 says.
- Covers `C10`: `smithy-nupp-rewrite-client-config`, `clienttest/precedenceCases`.
- Covers `C5`: `smithy-nupp-rewrite-client-attempt-loop`, `authtest/perAttempt`.

## Oracles
The configuration precedence SEP cases this layer owns, `shared/configuration-values/configuration-precedence-tests.json`, and the checksum and compression SEP rows of `## Quality gates`, each from a pass list. The reference is Smithy-Java at `98f5aad`: `client/client-core/src/main/java/software/amazon/smithy/java/client/core/`, `client/client-http/src/main/java/software/amazon/smithy/java/client/http/plugins/`, `client/client-rulesengine/src/main/java/software/amazon/smithy/java/client/rulesengine/EndpointRulesPlugin.java` and `client/client-metrics-otel/src/main/java/software/amazon/smithy/java/client/metrics/otel/OperationMetricsInterceptor.java`.

## Commands
- `sh scripts/pkg.sh smithy-client check` and `sh scripts/pkg.sh smithy-client test`
- `sh scripts/depcheck/run.sh`

## Decisions implemented
- `ClientInterceptor` is a record of optional hook functions, not an interface of defaults: an interface default can't be overridden across modules at the pin, and an interceptor writes only the hooks it needs, as in Smithy-Java.
- `ConfigValue` records each value's source, which Smithy-Java's `Context` doesn't, since C10 asks a value to report it.
- `MetricsRecorder` stands in for OpenTelemetry's `Meter`: Nupp has no OpenTelemetry library, and the plugin records the same instruments by name.

## Task order
The configuration lands first, then the attempt loop, then the shipped plugins: each adds cases to `clienttest`, and the plugins' SEP cases run through a client call.

## Breaking changes from previous version
None. The packages are pre-release, and the landed exports stay.

## Open items
1. The AWS default credential chain plugin and the environment and profile sources of D1: `smithy-nupp-rewrite-design-aws-shared`.
2. A generated client's dependency range and its additions, `compattest/rangeAndAdditions`: `smithy-nupp-rewrite-build-test-services`.

<!-- task-graph -->
```mermaid
graph TD
  subgraph phase_smithy_nupp_rewrite_client_config_level_3["smithy-nupp-rewrite-client-config-level-3 Build the configuration"]
    smithy_nupp_rewrite_client_config["smithy-nupp-rewrite-client-config Build the client, its settings and their precedence, and the plugins' application"]
  end
  subgraph phase_smithy_nupp_rewrite_client_attempt_level_3["smithy-nupp-rewrite-client-attempt-level-3 Build the attempt loop"]
    smithy_nupp_rewrite_client_attempt_loop["smithy-nupp-rewrite-client-attempt-loop Build the attempt loop, the interceptor hooks and the error's retry rules"]
  end
  subgraph phase_smithy_nupp_rewrite_client_plugins_level_3["smithy-nupp-rewrite-client-plugins-level-3 Build the plugins the core ships"]
    smithy_nupp_rewrite_client_plugins["smithy-nupp-rewrite-client-plugins Build the endpoint rules, checksum, compression, retry info and metrics plugins"]
  end
  spec_smithy_nupp_rewrite_design_contracts[["spec smithy-nupp-rewrite-design-contracts"]]
  spec_smithy_nupp_rewrite_design_streaming[["spec smithy-nupp-rewrite-design-streaming"]]
  spec_smithy_nupp_rewrite_design_http[["spec smithy-nupp-rewrite-design-http"]]
  spec_smithy_nupp_rewrite_design_endpoints[["spec smithy-nupp-rewrite-design-endpoints"]]
  smithy_nupp_rewrite_client_config --> smithy_nupp_rewrite_client_attempt_loop
  smithy_nupp_rewrite_client_attempt_loop --> smithy_nupp_rewrite_client_plugins
  spec_smithy_nupp_rewrite_design_contracts --> smithy_nupp_rewrite_client_config
  spec_smithy_nupp_rewrite_design_contracts --> smithy_nupp_rewrite_client_attempt_loop
  spec_smithy_nupp_rewrite_design_streaming --> smithy_nupp_rewrite_client_attempt_loop
  spec_smithy_nupp_rewrite_design_http --> smithy_nupp_rewrite_client_plugins
  spec_smithy_nupp_rewrite_design_endpoints --> smithy_nupp_rewrite_client_plugins
```
<!-- /task-graph -->

## Tasks
- [ ] `smithy-nupp-rewrite-client-config-level-3` Build the configuration (**PHASE**)
  - [ ] `smithy-nupp-rewrite-client-config` Build the client, its settings and their precedence, and the plugins' application
    - Depends on spec: `smithy-nupp-rewrite-design-contracts`
    - Implements: CL1.1, CL1.2, CL1.3, CL1.4, §D1, §D2
    - Replaces every stub body in `packages/smithy-client/src/smithy/client/client.nupp` and `packages/smithy-client/src/smithy/client/plugin.nupp`, keeping each stub signature.
    - Uses: `smithy.client`, `smithy.schema`, `smithy.auth`, `smithy.retry`
    - Adds `packages/smithy-conformance/passlists/client-precedence.txt`.
    - Changes `packages/smithy-client/tests/clienttest.nupp`: adds its cases.
    - `clienttest/precedenceCases`, `clienttest/pluginIsolation` and `clienttest/configuredIdentityResolver` prove D1 and D2; the pre-ready checks pass.
    - Rollback: revert the PR; the stubs stay and still build.
- [ ] `smithy-nupp-rewrite-client-attempt-level-3` Build the attempt loop (**PHASE**)
  - [ ] `smithy-nupp-rewrite-client-attempt-loop` Build the attempt loop, the interceptor hooks and the error's retry rules
    - Depends on spec: `smithy-nupp-rewrite-design-contracts`
    - Depends on spec: `smithy-nupp-rewrite-design-streaming`
    - Implements: CL2.1, CL2.2, CL2.3, CL2.4, CL2.5, CL3.1, CL3.2, §D3, §D4, §D5
    - Replaces every stub body in `packages/smithy-client/src/smithy/client/interceptor.nupp` and `SdkError`'s retry members in `packages/smithy-client/src/smithy/client/pipeline.nupp`, and changes `ClientConfig`, `ClientCall` and `ClientPipeline.execute` there, keeping their signatures.
    - Uses: `smithy.client`, `smithy.retry`, `smithy.auth`, `smithy.http`, `smithy.endpoints`, `smithy.schema`
    - Adds `packages/smithy-client/tests/authtest.nupp`.
    - Changes `packages/smithy-client/tests/clienttest.nupp`: adds its cases.
    - `clienttest/attemptState`, `clienttest/completionOnce`, `clienttest/hookOrder`, `clienttest/errors`, `clienttest/parity`, `authtest/perAttempt` and `authtest/noSecretInFailures` prove D3 and D4; the pre-ready checks pass.
    - Rollback: revert the PR; the stubs stay and still build.
- [ ] `smithy-nupp-rewrite-client-plugins-level-3` Build the plugins the core ships (**PHASE**)
  - [ ] `smithy-nupp-rewrite-client-plugins` Build the endpoint rules, checksum, compression, retry info and metrics plugins
    - Depends on spec: `smithy-nupp-rewrite-design-http`
    - Depends on spec: `smithy-nupp-rewrite-design-endpoints`
    - Implements: CL4.1, CL4.2, CL4.3, §D7
    - Replaces every stub body in `packages/smithy-client/src/smithy/client/plugins.nupp`, keeping each stub signature.
    - Uses: `smithy.client`, `smithy.http`, `smithy.endpoints`, `smithy.telemetry`, `smithy.schema`
    - Adds `packages/smithy-client/tests/plugintest.nupp` and `packages/smithy-conformance/passlists/client-checksums.txt`.
    - `plugintest/shippedPlugins` proves D7, and every flexible checksum, chunky checksum and request compression SEP case joins the pass list through a client call on a recording transport; the pre-ready checks pass.
    - Rollback: revert the PR; the stubs stay and still build.
