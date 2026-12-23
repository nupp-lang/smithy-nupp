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
- `ClientConfig` gains `interceptors` and `retryStrategy`, and `ClientCall` the same as private fields, in `packages/smithy-client/src/smithy/client/pipeline.nupp`, each an optional constructor parameter, so the landed callers keep compiling.
- The interceptor contracts, `RequestOverrideConfig`, `CallHook`, the hook records, `ClientInterceptor` and `chainInterceptors`, are added to `packages/smithy-client/src/smithy/client/pipeline.nupp` beside `ClientConfig`, since `ClientConfig` holds interceptors and `CallHook` holds a `ClientConfig`.
- `packages/smithy-client/src/smithy/client/init.nupp` exports the new names, with `packages/smithy-client/surface.json`.

| Path | Holds | Lands with |
| --- | --- | --- |
| `packages/smithy-client/src/smithy/client/client.nupp` | stub | spec |
| `packages/smithy-client/src/smithy/client/plugin.nupp` | stub | spec |
| `packages/smithy-client/src/smithy/client/keys.nupp` | build | spec |
| `packages/smithy-client/src/smithy/client/plugins.nupp` | stub | spec |
| `packages/smithy-client/tests/clienttest.nupp` | build | spec |
| `packages/smithy-client/tests/fixtures/staticowner/probe.nupp.in` | build | spec |
| `packages/smithy-client/tests/fixtures/defaultoverride/probeiface.nupp.in` | build | spec |
| `packages/smithy-client/tests/fixtures/defaultoverride/probeimpl.nupp.in` | build | spec |
| `packages/smithy-client/tests/fixtures/defaultoverride/probesame.nupp.in` | build | spec |
| `packages/smithy-client/tests/fixtures/stubowner/constructor.nupp.in` | build | spec |
| `packages/smithy-client/tests/fixtures/stubowner/method.nupp.in` | build | spec |

- `clienttest/staticOwnerProbe`, `clienttest/interfaceDefaultProbe` and `clienttest/stubOwnerProbe` run with the package tests in CI at the pin, as D6, D8 and D9 say.

## Symbols and signatures
The stubs give every signature; this section says what they can't.

- `Client` (`client.nupp`): Smithy-Java's `Client`: built from a `ClientConfig` and plugins, it holds the config, the plugins, the interceptors and the retry strategy, as Smithy-Java's `Client` fields do, owns its pipeline and closes it once. `call(operation, input, override)` runs one call, as Smithy-Java's protected `call`. The stub constructor borrows the config: a stub whose body only raises can't take an owner (NUPP2603, D9). `smithy-nupp-rewrite-client-config` makes it take the config and return the client as the transport's owner; a caller that passes an owned config compiles against both.
- `ClientConfig` and `ClientCall` (`pipeline.nupp`): gain `interceptors`, in the order added, and `retryStrategy`, as Smithy-Java's `ClientConfig` and `ClientCall` carry them; a nil `retryStrategy` lets the client choose its default. `ClientCall`'s stay private, as its other fields are.
- `ConfigValue` and `ConfigSource` (`plugin.nupp`): this SDK's records for C10, a value with the source it came from, highest first `"override"`, `"client"`, `"environment"`, `"profile"`, `"plugin"` and `"default"`; `smithy.client` writes all but `"environment"` and `"profile"`, which an AWS client's settings write.
- `ClientSetting` and `ClientConfigBuilder` (`plugin.nupp`): `ClientSetting` is Smithy-Java's mixin interface, `putConfig` and `putConfigIfAbsent`; `ClientConfigBuilder` is Smithy-Java's `ClientConfig.Builder`, which a plugin's `configureClient` receives, with `addInterceptor`, `addIdentityResolver`, `putSupportedAuthSchemes`, `retryStrategy`, `endpointResolver` and `addPlugin`, and `get`, this SDK's, which returns a key's `ConfigValue`. A builder writes under its own source, so a plugin's builder can't replace the client's values. `build(transport)` is Smithy-Java's `ClientConfig.Builder.build`, with the transport passed at build where Smithy-Java's builder takes `transport(...)`, as the architecture's D16 records; the stub borrows the transport for D9's reason, and `smithy-nupp-rewrite-client-config` makes it take it.
- `RequestOverrideConfig` (`pipeline.nupp`): Smithy-Java's, the per-call settings: interceptors, identity resolvers, auth schemes, the retry strategy and a context over the client's.
- `ClientPlugin` and `ClientPluginPhase` (`plugin.nupp`): Smithy-Java's `ClientPlugin` and `ClientPlugin.Phase` (`"FIRST"`, `"BEFORE_DEFAULTS"`, `"DEFAULTS"`, `"AFTER_DEFAULTS"`, `"BEFORE_APPLY"`, `"APPLY"`, `"AFTER_APPLY"`, `"LAST"`). `childPlugins` and `pluginPhase` are required where Smithy-Java defaults them to none and `"APPLY"`, since a cross-module override of an interface default whose body can't suspend is refused at the pin (NUPP2118, D8). `name` is this SDK's member: a client applies each name once, where Smithy-Java skips a plugin class it applied, since Nupp has no class identity. `orderPlugins` gives the order D2 states.
- `ClientInterceptor` and `CallHook` (`pipeline.nupp`): Smithy-Java's interceptor as a record of optional hook functions, one field per hook, nil where Smithy-Java's no-op default would run, for D8's reason; `InputHook`, `RequestHook`, `ResponseHook`, `OutputHook` and `CallHook` are Smithy-Java's hook records. `modifyBeforeCall` returns a `RequestOverrideConfig`, or nil, where Smithy-Java's returns a new `ClientConfig`: a Nupp `ClientConfig` owns its transport and can't be copied. `interceptCall` is kept; a set `interceptCall` is Smithy-Java's `interceptCalls()` returning true. `chainInterceptors(list)` is `ClientInterceptor.chain`; its `modifyBeforeCall` applies each interceptor's result in order, as D3 says.
- `CallContext` and `ClientContext` (`keys.nupp`): Smithy-Java's key holders as tables of `ContextKey`, a subset: `CallContext` leaves out Smithy-Java's `ENDPOINT_RESOLVER`, `IDENTITY_RESOLVER` and `IDEMPOTENCY_TOKEN`, which no task here reads. The keys are `ENDPOINT`, `IDENTITY`, `RESPONSE_ERROR_CODE`, `RETRY_ATTEMPT`, `RETRY_MAX`, `RETRY_TOKEN` and `FEATURE_IDS`, which is `smithy.auth`'s key so the credential chain writes the same set, and `APPLICATION_ID`, `API_CALL_TIMEOUT` and `API_CALL_ATTEMPT_TIMEOUT`.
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
| An interceptor whose `modifyBeforeCall` returns nil | the call runs under the client's settings and the call's override, unchanged |
| Two interceptors whose `modifyBeforeCall` return retry strategies A, then B | B: each result applies over the last in order, as Smithy-Java's chain passes each interceptor the config the one before made |
| A `modifyBeforeCall` result with an interceptor list, identity resolvers or auth schemes | each is added after the call's, as Smithy-Java's `applyOverrides` adds them; a set retry strategy or context replaces the call's |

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
`ClientPipeline` keeps its constructor, not Smithy-Java's static `of`: a static function can't return an owner whose cleanup is a method. `clienttest/staticOwnerProbe` compiles that form with the pinned compiler in CI and asserts NUPP2131, the evidence beside the architecture's D3.

| Input | Expected |
| --- | --- |
| The probe fixture: a static `of` returning `affine(Pipeline, Pipeline.close)` | refused with NUPP2131 at the pin; the test fails the day the compiler accepts it |
| `ClientPipeline(protocol = ..., transport = ...)` | an owner whose `close` closes the transport once |

### D7: Plugins the core ships
| Input | Expected |
| --- | --- |
| A service with `smithy.rules#endpointBdd` and no client resolver | `EndpointRulesPlugin` installs the rules resolver |
| The same and a client resolver | the client's resolver |
| `httpChecksum` with `requestAlgorithmMember` set to `CRC32` | the request carries `x-amz-checksum-crc32` |
| `httpChecksum` with `requestValidationModeMember` enabled and a response checksum | the response is validated before delivery, a chunked streaming one per chunk through `chunkedChecksumBody`; a whole-body checksum on an unbounded stream is not validated, as Smithy-Java does today, until the architecture's open decision |
| `requestCompression` with `gzip` and a body over the minimum size | a gzip body and `Content-Encoding: gzip` |
| `OperationMetricsPlugin` and one call of two attempts | one call duration, two attempt durations and an attempt count of 2, each with only allowed attributes |

### D8: Interface defaults
A record may override an interface default from another module only when the default's body may suspend; a default whose body can't suspend is refused with NUPP2118. So the client's interfaces make Smithy-Java's no-op defaults required members, and the interceptor is a record of optional hooks. `clienttest/interfaceDefaultProbe` compiles such an override with the pinned compiler in CI and asserts NUPP2118.

| Input | Expected |
| --- | --- |
| The probe: `Named.name` defaulted to `return "default"` in one module, overridden with `@override` in another | refused with NUPP2118 at the pin; the test fails the day the compiler accepts it |
| The control: the same default and override in one module | compiles |

### D9: Stubs that take an owner
A stub whose body only raises can't take an owner: the compiler refuses a constructor that takes a config owning its transport, and a method that takes a transport, with NUPP2603, since the body neither moves nor drops it. So `Client`'s constructor and `ClientConfigBuilder.build` borrow in the stub, and `smithy-nupp-rewrite-client-config` makes them take the value when their bodies move it. `clienttest/stubOwnerProbe` compiles both forms with the pinned compiler in CI.

| Input | Expected |
| --- | --- |
| The fixture `stubowner/constructor`: a constructor that takes a `ClientConfig` and only raises | refused with NUPP2603 at the pin |
| The fixture `stubowner/method`: a method that takes an `http.HttpTransport` and only raises | refused with NUPP2603 at the pin; the test fails the day the compiler accepts either |

## Lifecycle and failure
A client owns its pipeline, the pipeline its transport, and `close` closes each once. A call's attempt owns its response and closes it before the next attempt or the return. Completion runs once on every path, a raise included. A retry strategy is claimed by its client, so a second client refuses it.

## Integration
- Generated and dynamic clients build a `Client` and call through it.
- `smithy-nupp-rewrite-design-aws-shared` adds the AWS default credential chain as a plugin whose resolvers a client's own replace, and the environment and profile sources of D1.
- `smithy-nupp-rewrite-build-protocols-binding` implements `HttpClientProtocol` over `smithy.clientbinding`.
- `smithy-nupp-rewrite-design-streaming`'s `canReplay` and `chunkedChecksumBody` are what D3 and D7 call, and `smithy-nupp-rewrite-client-plugins` runs that design's `streamingtest/dataStreamRoundTrip`.

## Tests
- `clienttest/staticOwnerProbe`: D6, in `packages/smithy-client/tests/clienttest.nupp`.
- `clienttest/interfaceDefaultProbe`: D8, with its control.
- `clienttest/stubOwnerProbe`: D9.
- `clienttest/precedenceCases`: D1, with the configuration precedence SEP cases this layer owns on the pass list.
- `clienttest/pluginIsolation`: D2.
- `clienttest/configuredIdentityResolver`: D2's identity resolver case.
- `clienttest/attemptState`, `clienttest/completionOnce` and `clienttest/hookOrder`: D3.
- `clienttest/errors`: D4.
- `authtest/perAttempt` and `authtest/noSecretInFailures`: D4 of `smithy-nupp-rewrite-design-contracts` through the attempt loop, in `packages/smithy-client/tests/authtest.nupp`.
- `streamingtest/dataStreamRoundTrip`: a stream body sent and a stream response read through a client call on a recording transport, and the `streaming-operations.md § Tests` cases on the pass list, in `packages/smithy-client/tests/streamingtest.nupp`.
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
- `ClientInterceptor` is a record of optional hook functions, and `ClientPlugin`'s `childPlugins` and `pluginPhase` are required, where Smithy-Java has no-op interface defaults: a form the pinned compiler needs, since it refuses a cross-module override of a default that can't suspend (NUPP2118, D8).
- `modifyBeforeCall` returns a `RequestOverrideConfig` where Smithy-Java's returns a `ClientConfig`: a form Nupp's ownership needs, since a `ClientConfig` owns its transport. The architecture's D16 records it with the interceptor record and `build(transport)`.
- `ClientConfigBuilder.build` takes the transport where Smithy-Java's builder holds it: a builder holding an owned transport would make every plugin's builder an owner (architecture D16).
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
  spec_smithy_nupp_rewrite_design_streaming --> smithy_nupp_rewrite_client_plugins
  spec_smithy_nupp_rewrite_design_http --> smithy_nupp_rewrite_client_plugins
  spec_smithy_nupp_rewrite_design_endpoints --> smithy_nupp_rewrite_client_plugins
```
<!-- /task-graph -->

## Tasks
- [ ] `smithy-nupp-rewrite-client-config-level-3` Build the configuration (**PHASE**)
  - [ ] `smithy-nupp-rewrite-client-config` Build the client, its settings and their precedence, and the plugins' application
    - Depends on spec: `smithy-nupp-rewrite-design-contracts`
    - Implements: CL1.1, CL1.2, CL1.3, CL1.4, §D1, §D2, §D9
    - Replaces every stub body in `packages/smithy-client/src/smithy/client/client.nupp` and `packages/smithy-client/src/smithy/client/plugin.nupp`, keeping each stub signature but `Client`'s constructor, which takes the config and returns the client as the transport's owner, and `ClientConfigBuilder.build`, which takes the transport, as D9 says.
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
    - Replaces the interceptor stub bodies (`chainInterceptors`) and `SdkError`'s retry members in `packages/smithy-client/src/smithy/client/pipeline.nupp`, and changes `ClientConfig`, `ClientCall` and `ClientPipeline.execute` there, keeping their signatures.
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
    - Depends on spec: `smithy-nupp-rewrite-design-streaming`
    - Adds `packages/smithy-client/tests/plugintest.nupp`, `packages/smithy-client/tests/streamingtest.nupp` and `packages/smithy-conformance/passlists/client-checksums.txt`.
    - `plugintest/shippedPlugins` proves D7, and every flexible checksum, chunky checksum and request compression SEP case joins the pass list through a client call on a recording transport; `streamingtest/dataStreamRoundTrip` and the `streaming-operations.md § Tests` cases pass through a client call; the pre-ready checks pass.
    - Rollback: revert the PR; the stubs stay and still build.
