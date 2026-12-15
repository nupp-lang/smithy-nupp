# Smithy Nupp architecture

This is the public architecture and scheduling record for the Smithy Nupp
rewrite. It supersedes the retired private controller as the source workers
and reviewers use. The code landed through destination PR #23 remains valid
implementation evidence, but no private plan or machine-local build artifact
is normative after this spec merges.

## Requirements

### Requirement AR1: Keep Smithy as the canonical model

1. The runtime SHALL represent Smithy models with one model, schema, trait,
   value, and document system shared by loaded and generated clients (A1, A4).
2. Generated source SHALL add language-native values and direct access paths
   without creating a second semantic model (A5, A10).

### Requirement AR2: Use a Nupp-native implementation

1. The runtime and authoritative generator SHALL be written in Nupp, and the
   generator SHALL emit Nupp (A2).
2. Smithy-Java SHALL be the structural reference, never a JVM build or runtime
   dependency.

### Requirement AR3: Use one operation capability model

1. Dynamic and generated operations SHALL enter through
   `ClientPipeline.execute` and share protocol, binding, endpoint, retry, auth,
   transport, error, and telemetry semantics (A3, A5, A6).
2. Invocation-scoped state SHALL be distinct from attempt-scoped state, and
   each attempt SHALL resolve and sign the request actually transmitted.

### Requirement AR4: Keep metadata and provider boundaries explicit

1. Schema-derived serde and HTTP binding metadata SHALL live in typed schema
   extensions shared by loaded and generated schemas (A4, A7).
2. Generic packages SHALL expose endpoint, auth, identity, retry, and
   transport contracts without depending on AWS packages, generated services,
   or provider-specific configuration (A2, A5).

### Requirement AR5: Prove a bounded dynamic segment first

1. The first new implementation segment SHALL load `example.slice`, invoke
   `GetItem` through `DynamicClient` and the shared pipeline, and use only the
   contracts that operation exercises.
2. Broad generation, native transport hardening, provider breadth, pagination,
   waiters, and release work SHALL begin only after the segment checkpoint
   passes.

### Requirement AR6: Make lifecycle and failure behavior deterministic

1. Bodies, responses, transports, attempts, clients, identities, retry tokens,
   and generated artifacts SHALL have named owners and bounded lifetimes
   (A8, A11, A12).
2. Cancellation, abandonment, malformed input, saturation, redaction, and
   repeated close SHALL be testable outcomes rather than implicit behavior.

### Requirement AR7: Preserve a reviewable compatibility boundary

1. Pre-GA public surfaces SHALL still have named versioning units, dependency
   ranges, addition mechanisms, and executable compatibility checks (A13).
2. Any later incompatible change SHALL revise the owning design and record its
   migration effect before implementation.

### Requirement AR8: Keep the rewrite reproducible

1. Every task SHALL use Nupp compiler commit
   `6fd533a0bd2ab333ea1b4122627714e64002135b` until a reviewed spec changes it.
2. Each implementation task SHALL land through its own reviewed pull request,
   pass its owned commands and `Smithy Nupp`, and leave generated output
   reproducible from checked-in inputs.

## Scope

This is an existing-target rewrite in `nupp-lang/smithy-nupp`, which is both
the tracker and destination. Destination PRs #2, #4, #7, #8, #15, #17, #19,
and #23 landed the repository foundation, model, schema, value, endpoint
foundations, HTTP primitives, JSON codec, and restJson1 protocol through commit
`cbaaad53bf59fb791eac32e0d473d7fd24f3eaa3`. The public workflow audits those
contracts in the core design before building the remaining dynamic segment.

The first preview supports the checked-in `example.slice` service and the
restJson1 path. Event streams, HTTP/2, trailer checksums, proxy authentication
beyond user/password, adaptive retries, and live AWS validation remain outside
the preview unless a later spec adds them.

## Implementation language

All runtime, model, schema, codec, binding, client, endpoint, provider,
transport, conformance, and generator code is Nupp. The generator emits Nupp.
Shell is limited to repository build orchestration. Smithy-Java supplies the
reference responsibilities and invariants; Nupp records, protocols, modules,
suspendable functions, and explicit cleanup express them without Java class
hierarchies, service loading, builders, Gradle, or a JVM host.

## Platform floor

| Floor | Minimum | Host | Required command |
| --- | --- | --- | --- |
| Compiler | Nupp `core-dev` at `6fd533a0bd2ab333ea1b4122627714e64002135b` | macOS arm64 and Ubuntu arm64 | `sh scripts/test-wrapper.sh` |
| CI platform | Ubuntu 24.04 arm64 | `Smithy Nupp` runner | `sh scripts/check-all.sh` |
| Local platform | macOS arm64 | pinned local toolchain | `NUPP_TEST_JOBS=2 sh scripts/check-all.sh` |
| Shell | POSIX `sh` | CI and local | `sh -n scripts/*.sh && sh scripts/test-bootstrap.sh && sh scripts/test-pkg.sh && sh scripts/test-wrapper.sh` |

`nupp.pin.json`, `bin/nupp`, and `packages/smithy-compat` enforce the compiler
pin. A floor raise is a reviewed architecture change, not an implementation
choice.

## Compatibility policy

Smithy Nupp is pre-GA and has no legacy SDK. Pre-GA permits deliberate change,
but it does not permit accidental divergence between generated and dynamic
clients or between independently published packages.

| Versioning unit | Scheme and break carrier | Independent release | Dependency policy |
| --- | --- | --- | --- |
| Shared runtime (`smithy.model` through `smithy.aws`) | `0.y.z`; a breaking contract moves the next minor and is recorded in the owning design | Packages publish together for the first preview | All runtime packages require the same `0.y` line |
| Generated service clients | `0.y.z`; generated API breaks move the client minor | Yes, once publication is enabled | Generated clients require shared runtime `>=0.y.0,<0.(y+1).0` |
| Code generator | `0.y.z`; output-format breaks move the generator minor and regenerate fixtures | Yes | The manifest records exact generator and runtime schema format versions |
| Plugin SPI | Carried by the shared-runtime minor | No for the first preview | New optional capability protocols or extension keys are additive; required methods need a new SPI version |

| Chapter 12 behavior | Commitment | Mechanism and executable check |
| --- | --- | --- |
| Defaults and configuration precedence | Committed for documented keys | Immutable construction snapshot; adjacent-source precedence matrix in `smithy.client` tests |
| Retries and timeouts | Committed for standard mode | One pipeline retry strategy, deterministic fake clock, token-lifecycle and deadline tests |
| Endpoint precedence | Committed | One context builder and endpoint result; ruleset vectors plus tree/bytecode differential tests |
| Credential sources | Committed only for the sources the provider design lists | Provider chain order and redaction tests; unlisted sources fail as unsupported |
| Streams | Committed for bounded request/response body streaming; event streams not committed | Body ownership and cancellation tests; unsupported event-stream detection before send |
| Pagination | Committed after its design lands | Generated metadata plus shared runtime; token-loop and cancellation fixtures |
| Checksums | Committed for header-based algorithms the transport supports; trailers not committed | Modeled policy and byte fixtures; unsupported trailer capability fails before send |
| Request metadata | Committed | Stable invocation ID, bounded user agent, and low-cardinality telemetry assertions |
| Protocol selection | Committed for registered protocols | Schema traits and explicit registry; unknown or ambiguous protocol fails at client creation |
| Document coercion | Committed | Schema-backed documents preserve Smithy values; loaded/generated parity fixtures |

| Future addition | Non-breaking mechanism |
| --- | --- |
| Operation | Add a generated method and operation descriptor; dynamic lookup remains open by shape ID |
| Optional member | Preserve absence separately from a value and ignore unknown response members |
| Modeled error | Add a registered modeled error while retaining the unmodeled service-error fallback |
| Enum value | Preserve an unknown string value alongside known conveniences |
| Union variant | Preserve unknown member name and value instead of failing closed |
| Extension-point method | Add a new optional capability protocol or versioned SPI, never a required method on the old protocol |

`smithy.compat` owns compiler-pin, public-surface, schema-format, manifest, and
dependency-boundary checks. Each design adds behavior checks for the surfaces
it introduces.

## Breaking changes from previous version

None. There is no previous Smithy Nupp SDK.

## Repositories and packages

The single repository contains `smithy.model`, `smithy.schema`,
`smithy.http`, `smithy.codec`, `smithy.binding`, `smithy.endpoints`,
`smithy.client`, `smithy.dynamic`, `smithy.transport`, `smithy.aws`,
`smithy.endpointcompiler`, `smithy.codegen`, `smithy.compat`,
`smithy.conformance`, and the generated `example.slice` service. Repository
scripts compose package include roots without hiding cross-package imports.

## Components

| Component | Package and path | Public responsibility | Lifecycle | Forbidden dependencies |
| --- | --- | --- | --- | --- |
| Model and schemas | `packages/smithy-model`, `packages/smithy-schema` | Model loading from Smithy JSON AST (the IDL is not a preview input), shape identity, traits, schemas, values, documents, extensions | Registry/client scoped; immutable after construction | Client, provider, generated service |
| HTTP and codecs | `packages/smithy-http`, `packages/smithy-codec`, `packages/smithy-binding` | Messages, bodies, JSON, HTTP binding extensions and wrappers, `HttpBindingClientProtocol` | Body/response ownership is explicit | Provider, generated service, client policy; `smithy.binding` imports only the client's protocol contracts; `smithy.codec` imports no HTTP or client package |
| Client runtime | `packages/smithy-client` | `ClientCall`, `ClientPipeline`, `ClientProtocol`, `ProtocolRegistry`, `HttpClientProtocol`, `HttpErrorDeserializer`, configuration, retry, auth interfaces, errors, telemetry | Client owns configuration and retry state; call owns invocation/attempt state | `smithy.binding`, AWS implementation (the `X-Amzn-Errortype` header extractor `AmznErrorHeaderExtractor` is not one: Smithy-Java keeps it in the generic `client-http` module, and it reads a header without provider configuration), native transport implementation, generated types |
| Endpoint runtime | `packages/smithy-endpoints`, `packages/smithy-endpointcompiler` | Decision tree, deterministic bytecode, validator, bounded evaluator | Programs immutable; evaluator state per resolve | AWS branches in generic evaluator, generated service |
| Native transport | `packages/smithy-transport` | Contained `io.http` adapter, admission, pooling, cancellation, disposal | Client-owned transport; response/body close returns capacity | Retry policy, protocol codecs, provider config |
| AWS provider | `packages/smithy-aws` | Credentials, SigV4, AWS endpoint functions, defaults, AWS plugins, `RestJsonClientProtocol` | Provider caches client scoped; secrets redacted and released | Generated types, generic evaluator branches |
| Dynamic client | `packages/smithy-dynamic` | Runtime model/service selection and document invocation | Client owns loaded registries and shared runtime leases | Dynamic-only protocol, retry, endpoint, auth, or error path |
| Generator and generated clients | `packages/smithy-codegen`, `services/slice` | Deterministic symbols, schemas, values, descriptors, clients, pagination, waiters | Generator process scoped; generated artifacts reproducible | Runtime feature logic duplicated into generated source |

## Dependency direction

Every edge reads `A -> B`: B imports A. The left side of an arrow is
exactly the source roots `scripts/bootstrap.sh` gives package B
(`src_roots`): B's transitive runtime dependencies, any of which B's
runtime modules may import.
Test roots (`test_roots`) are not runtime edges and are listed after the
block. The block is the graph `smithy-nupp-rewrite-core-protocol-move`
landed, and it matches today's roots.

```text
smithy.model -> smithy.schema
smithy.model, smithy.schema -> smithy.codec
smithy.http -> smithy.transport
smithy.model, smithy.schema, smithy.http -> smithy.endpoints
smithy.model, smithy.schema, smithy.http -> smithy.conformance
smithy.model, smithy.schema, smithy.http, smithy.endpoints, smithy.codec -> smithy.client
smithy.model, smithy.schema, smithy.http, smithy.endpoints, smithy.codec, smithy.client -> smithy.binding
smithy.model, smithy.schema, smithy.http, smithy.endpoints, smithy.codec, smithy.client -> smithy.dynamic
smithy.model, smithy.schema, smithy.http, smithy.endpoints, smithy.codec, smithy.binding, smithy.client -> smithy.aws
smithy.model, smithy.schema, smithy.http, smithy.endpoints -> smithy.endpointcompiler
smithy.model, smithy.schema, smithy.http, smithy.endpoints, smithy.endpointcompiler -> smithy.codegen
smithy.model, smithy.schema, smithy.http, smithy.codec, smithy.endpoints, smithy.client, smithy.binding, smithy.aws, smithy.dynamic -> services/slice
```

`smithy.model`, `smithy.http` and `smithy.compat` import no other runtime
package. `services/slice` is the generated service that `smithy.codegen`
writes; its roots also hold its generated source and the client test
helpers.

Test roots, which only a package's own tests import: `smithy-client` and
`smithy-transport` use their own `tests/helpers`; `smithy-dynamic` uses
`smithy-client`'s helpers; `smithy-aws` tests use `smithy.transport` and
its helpers, so no runtime `smithy.aws` module imports `smithy.transport`;
`smithy-codegen` tests use `smithy.codec`, `smithy.binding`,
`smithy.client` and `smithy.aws` to compile generated output; and
`smithy-conformance` tests use `smithy.endpoints`, `smithy.codec`,
`smithy.client`, `smithy.binding` and `smithy.aws`, the restJson1 protocol
their test-only invoker builds on.

Generic runtime packages never depend on `smithy.aws`, `smithy.transport`,
`services/slice`, or generated types. Transport contracts (`HttpTransport`,
bodies and transfer state) live in `smithy.http`; the `smithy.transport`
adapter implements them and is handed to a client at construction. No edge
leads from `smithy.binding` into `smithy.client`: `smithy.client` never
depends on `smithy.binding`. The protocol modules follow Smithy-Java's
split: `ClientProtocol` and `HttpClientProtocol` live in `smithy.client`,
`HttpBindingClientProtocol` sits with the binding code because it extends
`HttpClientProtocol`, the AWS restJson1 protocol lives in `smithy.aws`, and
a generic client receives its protocol through a `ProtocolRegistry`. The
native transport does not retry. Generated and dynamic clients do not
bypass the shared pipeline.

## Runtime schemas

`smithy.model` owns `ShapeId`, whose IDs are equal when their texts are,
as Smithy-Java's are; schemas, not IDs, are interned. `smithy.schema` owns
interned compact simple, aggregate, member, and operation schemas, typed
traits, recursive references, `SchemaRegistry`, `TraitKey<T>`,
`SchemaExtensionKey<T>`, `Value`, and schema-backed `Document` values.
Loaded and generated schemas use the same identity, extension keys,
value construction, traversal, and validation. Unknown enum and union values
remain representable. Schema extension computation is single-publication and
bounded by the schema/client lifetime.

## Schema extensions and HTTP bindings

Each codec owns its typed schema extension. HTTP binding owns exactly two
extension families: member routes for structures and method/URI/literal-query/
status data for operations. `HttpBindingSerializer` and
`HttpBindingDeserializer` wrap the selected body codec, route labels, query,
query maps, headers, prefix headers, payloads, and status, and delegate
document-body and structured-payload content. There is no standalone binding
plan, client-owned schema cache, combined binding extension, or HTTP-aware
codec.

## Endpoint resolution

Generated clients compile rulesets to CFG, optimized BDD form, deterministic
versioned bytecode, and a bounded stack evaluator. Validation checks version,
sections, offsets, opcodes, registers, constants, functions, stack growth, and
result construction before execution. Dynamic clients retain the direct
decision-tree resolver. Both paths use the same parameter context, explicit
provider-function table, and endpoint result carrying URL, headers, and
properties. Official endpoint vectors and tree/bytecode differential cases
are the oracle; provider branches never enter the generic evaluator.

## Client pipeline and runtime roles

`ClientPipeline.execute` orders before-execution interceptors, serialization,
before-retry-loop work, per-attempt endpoint/auth/identity/signing, transport,
deserialization, attempt completion, retry decision, and execution completion.
`ClientCall` and `InvocationContext` live for one operation. A fresh
`AttemptContext`, endpoint, identity, signed request, response, and retry token
live for one attempt. Configuration is a construction-time immutable snapshot:
request overrides overlay explicit client configuration, environment, shared
configuration, provider defaults, then SDK defaults. Environment and shared
files are read only during construction; unknown or conflicting values fail
there. `smithy-nupp-rewrite-design-client` owns the typed keys and overlay
mechanics.

Auth resolution returns ordered options and selects the first option supported
by the request and registered identity resolvers; anonymous access is an
explicit no-auth scheme. Signer and identity properties merge in this order:
scheme defaults, resolver-option overrides, then endpoint overrides. An
endpoint-driven scheme replacement re-resolves identity. Identity and signing
run after final endpoint selection on every attempt.

The retry strategy acquires an initial token before attempt one. Before a
retry it invalidates the prior token and acquires or refreshes the next token;
success is recorded on the active token. Maximum attempts are enforced even
when quota remains, while a bounded token bucket keyed by the provider-selected
retry scope can stop retries before that limit. Retry classification combines
modeled traits, provider and HTTP metadata, transfer state, and bounded
`Retry-After` guidance; exponential full jitter is the default. A request whose
non-replayable body or trailers began transmission is never retried. The
transport exposes transfer-start and replayability state, and cancellation
interrupts both backoff and active transmission. The client, transport, and
provider designs own the algorithms and target-language signatures for these
decisions.

Errors retain modeled/service metadata while redacting bodies, headers,
credentials, signatures, and tokens. Attempt and execution completion each run
exactly once on success, failure, cancellation, or interceptor short circuit.
Telemetry allows service, operation, attempt, outcome, retry reason, and auth
scheme; full URLs, headers, bodies, credentials, and arbitrary error text are
banned.

## Cache and lifecycle decisions

| State | Key and owner | Lifetime and bound | Invalidation and concurrency | Design owner |
| --- | --- | --- | --- | --- |
| Schema extension | Schema identity, extension key, and bounded settings variant; schema owns it | Schema/registry lifetime; one value per key plus the design's finite variant bound | Immutable after single publication; concurrent readers share the same value | core or binding |
| Identity | Auth scheme, resolver/provider key, and explicit identity scope; client-scoped provider owns it | Earlier of client close, credential expiry, or configured bounded cache limit | Expiry, provider auth failure, explicit invalidation, or close; concurrent refresh coalesces and failures are not cached | provider |
| Retry quota | Provider-selected retry scope; client retry strategy owns it | Client lifetime; bounded token capacity and refill | Attempt outcome updates the active token atomically; close discards state | client and provider |
| Connection capacity | Origin, proxy, TLS, and protocol key; transport owns it | Client/transport lifetime; bounded total and per-key leases | Idle expiry, protocol failure, cancellation, response disposal, or close; admission is bounded and fair | transport |

## Transport

The first preview contains an adapter over Nupp `io.http`; the SDK still owns
admission, per-host and total limits, pooling policy, upload/download state,
timeouts, cancellation, proxy settings, redirect policy, streaming wrappers,
and response disposal. This is a deliberate temporary exception to owning the
HTTP engine because Nupp exposes a working client but not stable framing
primitives. A custom engine was rejected as premature. Revisit when HTTP/2 or
event streams are required, when measured adapter overhead exceeds its budget,
or when lower-level primitives stabilize. Tests cover cancellation during
head, upload, and body waits, abandonment, saturation, and double close.

## Invocation model

The primary API is Nupp-native and suspendable where I/O requires it. Bounded
concurrency uses Nupp coroutine scopes and explicit limits; cancellation
propagates to active attempts and releases their transport capacity. Generated
and dynamic clients create the same `ClientCall` and receive the same modeled
result or `SdkError`. No sync/async or generated/dynamic variant owns separate
protocol, retry, endpoint, auth, or error semantics.

## Code generation

The Nupp generator performs deterministic model validation, symbol and type
resolution, schema emission, records/unions/enums/errors, operation
descriptors, clients, configuration, pagination, waiters, and manifests.
Generated files change only through the generator. A clean run is byte
identical, a second run produces no diff, and manifests record input model,
compiler, generator, schema-format, and artifact digests. Generation adds
language-native types and direct access but no behavior unavailable to the
dynamic client.

## Major component contracts

Each area has exactly one full-area design owner. The segment design may use a
bounded slice of these areas but never becomes a second owner. An area's
owner is its design, not the package that holds its code: the protocol
modules in `smithy.client`, `smithy.binding` and `smithy.aws` stay with the
core design, and the client, binding and provider designs own only the
other modules of those packages.

| Design spec | Major component ownership |
| --- | --- |
| `smithy-nupp-rewrite-design-core` | `model-ingestion`, `runtime-schemas`, `runtime-values`, `http-message-primitives`, `codec-primitives`, `protocol-implementations` (its modules in `smithy.client`, `smithy.binding` and `smithy.aws` included), `testing-conformance` |
| `smithy-nupp-rewrite-design-binding` | `http-bindings-schema-extensions` |
| `smithy-nupp-rewrite-design-client` | `client-configuration`, `client-execution-pipeline`, `async-concurrency`, `retries-timeouts`, `error-handling`, `telemetry` |
| `smithy-nupp-rewrite-design-transport` | `streaming-event-streams-checksums`, `http-transport` |
| `smithy-nupp-rewrite-design-provider` | `identity-credentials`, `auth-signing`, `aws-shared-behavior`, `service-customizations` |
| `smithy-nupp-rewrite-design-endpoints` | `endpoint-resolution` |
| `smithy-nupp-rewrite-design-dynamic` | `dynamic-clients` |
| `smithy-nupp-rewrite-design-codegen` | `codegen-orchestration`, `symbol-type-dependency-resolution`, `generated-models-errors`, `generated-service-clients`, `pagination`, `waiters` |
| `smithy-nupp-rewrite-design-release` | `packaging-distribution`, `compatibility-migration` |

## Smithy-Java reference mappings

| ID | Smithy-Java source and symbol | Responsibility and invariant | Smithy-PHP portability evidence | Nupp target and idiom | Rejected literal mechanism | Design and validation owner |
| --- | --- | --- | --- | --- | --- | --- |
| R1 | `core/.../schema/Schema.java`, `core/.../schema/ApiOperation.java`, `dynamic-schemas` | One runtime schema/trait/operation graph for loaded and generated shapes | `src/Core/Serde/Schema.php`, `src/Client/Dynamic/DynamicOperation.php` | `smithy.schema`; interned records, typed keys, immutable registries | Java builders and class identity | core; parity, recursion, and registry cases |
| R2 | `core/.../serde/ShapeSerializer.java`, `ShapeDeserializer.java`, `SerializableStruct.java` | Schema-driven serde shared by dynamic and generated values | `src/Core/Serde/ShapeSerializerInterface.php`, `ShapeDeserializerInterface.php`, `SerializableStructInterface.php` | `smithy.codec`; protocols plus Nupp records/documents | Per-shape per-protocol serializers | core; codec/model oracles |
| R3 | `client/client-http-binding/.../HttpBindingClientProtocol.java`, `http/http-binding/.../HttpBinding.java`, `HttpBindingSerializer.java`, `HttpBindingDeserializer.java`; `aws/client/aws-client-restjson/.../RestJsonClientProtocol.java` | HTTP routing wraps rather than contaminates body codecs; the binding protocol lives with the binding code | `src/Protocol/HttpBindingSerializer.php`, `src/Protocol/HttpBindingDeserializer.php` | `smithy.binding` for the two extension families, wrapper serializers and `HttpBindingClientProtocol`; `smithy.aws` for `RestJsonClientProtocol` | Standalone binding-plan cache or HTTP-aware JSON codec | segment and binding; modeled-protocol cases |
| R4 | `client/client-core/.../ClientPipeline.java`, `ClientCall.java`, `ClientConfig.java` | One invocation path, fresh attempt state, immutable construction snapshot, exact completion | `src/Client/ClientPipeline.php`, `ClientConfig.php`, `RequestOverrideConfig.php` | `smithy.client`; explicit contexts and suspendable functions | Class hierarchy or generated-only pipeline | segment and client; phase, retry, configuration, and completion cases |
| R5 | `retries-api/.../RetryStrategy.java`, `retries/.../StandardRetryStrategy.java` | Token lifecycle, bounded quota, retry classification, backoff, and attempt limits | `src/Client/Retry/RetryStrategyInterface.php`, `RetryState.php`; `aws-sdk-php/src/Core/Retry/TokenBucket.php` | `smithy.client` contracts plus provider retry registrations | Transport retries or an unscoped global quota | client and provider; quota, replay, and fake-clock cases |
| R6 | `client/client-auth-api/.../AuthSchemeResolver.java`, `AuthSchemeOption.java`; `auth-api/.../IdentityResolver.java`, `Signer.java`; `aws/aws-sigv4/.../SigV4Signer.java` | First-supported auth selection, per-attempt identity/signing, endpoint override precedence, invalidation | `src/Client/Auth/AuthSchemeResolverInterface.php`, `src/Auth/IdentityResolverInterface.php`, `SignerInterface.php`, `Aws/SigV4Signer.php` | `smithy.client` contracts and `smithy.aws` implementations; protocols and explicit result records | Null-as-no-auth, cached failure, or signing before endpoint resolution | segment and provider; signing, expiry, invalidation, and redaction cases |
| R7 | `rulesengine/.../Bytecode.java`, `BytecodeCompiler.java`, `BytecodeEvaluator.java`, `BytecodeEndpointResolver.java`, `DecisionTreeEndpointResolver.java` | One endpoint value, deterministic validated bytecode for generated clients, direct tree fallback for loaded models | `src/Client/Endpoint/Bytecode/Bytecode.php`, `Evaluator.php`, `BytecodeEndpointResolver.php`, `Compiler/BddCompiler.php` | `smithy.endpoints`, `smithy.endpointcompiler`; immutable records and bounded evaluator | Generated conditionals, provider branches in evaluator, or runtime code generation | endpoints; official vectors, differential, malformed-program, and bound cases |
| R8 | `client/client-core/.../ClientTransport.java`; `http/http-client/.../DefaultHttpClient.java`, `HttpConnectionPool.java`, `H1ConnectionManager.java`, `H2ConnectionManager.java` | Explicit message, transfer, cancellation, admission, pool, and disposal ownership | `src/Core/Transport/TransportInterface.php`, `src/Http/Client/HttpClientTransport.php`, `CurlClient.php`, `Connection/FifoConnectionPool.php` | `smithy.http`, `smithy.transport`; body handles, leases, and explicit close | Hidden retries, unbounded pools, or transport-owned operation policy | transport; cancellation, saturation, timeout, proxy, and disposal cases |
| R9 | `client/dynamic-client/.../DynamicClient.java`, `DynamicOperation.java`; `client/client-core/.../ClientPipeline.java` | Runtime model/service lookup and schema-backed invocation use the same operation capability model as generated clients | `src/Client/Dynamic/DynamicClient.php`, `DynamicService.php`, `DynamicOperation.php` | `smithy.dynamic`; loaded registries and document values adapt to `ClientCall` | Dynamic-only protocol, endpoint, auth, retry, or error path | segment and dynamic; loaded/generated parity |
| R10 | `codegen/codegen-core/.../JavaCodegenIntegration.java`, `JavaWriter.java`; `codegen/codegen-plugin/.../DirectedJavaCodegen.java`, `JavaCodegenPlugin.java` | Direct model input, deterministic phases, one artifact owner, ordered integrations, reproducible manifests | `src/Codegen/CodeGenerator.php`, `CodegenContext.php`, `Integration/CodegenIntegrationInterface.php`, `CodegenIntegrationSorter.php` | `smithy.codegen`; Nupp-native symbols, writers, integrations, formatting, and manifest records | JVM generator, Java service loading, or hand-edited generated output | codegen; clean generation, collision, integration-order, and artifact cases |
| R11 | `client/client-core/.../ClientProtocol.java`, `ClientProtocolFactory.java`; `client/client-http/.../HttpClientProtocol.java`, `HttpErrorDeserializer.java`, `AmznErrorHeaderExtractor.java` | One protocol contract per wire protocol, with HTTP endpoint and error handling shared by every HTTP protocol | None recorded | `smithy.client`; `ClientProtocol` and `HttpClientProtocol` protocols, and `ProtocolRegistry`, an explicit table that replaces `ClientProtocolFactory` and its service loading and has no Smithy-Java class of its own | Service-loader discovery, or protocols in a codec package | core; restJson1 protocol cases and registry selection |

## Idiom profile

Nupp modules use path-derived names, records for immutable data, protocols for
public capabilities, explicit result/error types, suspendable functions for
I/O, and explicit `close`/lease ownership. Construction snapshots environment
and shared configuration. Mutable client state changes without suspension and
is bounded. Root scripts use strict POSIX shell; generated Lua manifests use
StyLua. Public names retain Smithy vocabulary such as `ClientPipeline`,
`BytecodeCompiler`, `BytecodeEvaluator`, `BytecodeEndpointResolver`,
`DecisionTreeEndpointResolver`, and `EndpointResolverParams`.

## Flows

```text
operation: DynamicClient/SliceClient -> ClientCall -> ClientPipeline.execute
  -> binding/codec -> endpoint -> auth/identity/signing -> transport
  -> binding/codec -> modeled result or SdkError

model/codegen: Smithy model -> ModelLoader -> SchemaRegistry -> symbols/types
  -> Nupp source + manifest -> generated client -> shared runtime

lifecycle: client owns config/retry/provider/transport leases
  -> invocation owns serialization and completion
  -> attempt owns endpoint/identity/signed request/response
  -> completion or cancellation closes each owned resource exactly once

migration: architecture -> core design -> bounded segment design
  -> segment coherence -> implemented dynamic segment -> checkpoint
  -> area designs/implementation -> final coherence -> integration/validation
```

## Decisions

| Decision | Rationale | Rejected alternative | Consequence | Validation |
| --- | --- | --- | --- | --- |
| D1 Nupp-native runtime and generator | Keeps build/runtime semantics native and inspectable | JVM generator or Java wrapper | Nupp must supply deterministic generation utilities | compiler-pin and clean-generation gates |
| D2 Dynamic-first bounded segment | Proves contracts describe Smithy rather than generated layout | Generate broad APIs before runtime-loaded invocation | First segment exposes only symbols `GetItem` calls | segment checkpoint and loaded invocation |
| D3 One `ClientPipeline` | Prevents retry/auth/protocol divergence | Separate generated and dynamic executors | All clients adapt to `ClientCall` | phase trace and byte-identical request parity |
| D4 Schema-owned extensions | Gives loaded/generated metadata one identity and lifetime | Client cache or combined binding plan | Extension keys are public cross-component contracts | extension identity/concurrency tests |
| D5 Binding wraps codecs | Keeps wire body format separate from HTTP routing | HTTP-aware JSON codec | Binding owns request/response routing and delegates bodies | modeled protocol request/response cases |
| D6 Bytecode plus decision-tree endpoints | Generated speed without removing runtime loading | Generated conditionals or runtime code generation | Two evaluators must be semantically identical | official vectors, differential and malformed programs |
| D7 Contained `io.http` adapter | Uses available Nupp networking while SDK owns policy/lifecycle | Immediate custom HTTP engine | HTTP/2/event streams wait for capability or revisit trigger | adapter overhead and lifecycle suites |
| D8 Split component designs | Keeps contracts reviewable and changes independently steerable | One monolithic implementation plan | Cross-design dependencies must be explicit | coherence reports and integration graph |
| D9 `HttpBindingFactory` seam before binding code | Missing feature: no binding code exists before the segment | Build Smithy-Java's `HttpBinding` in the core | The segment replaces the seam with the binding area's `HttpBinding` | core oracle runner and protocol tests |
| D10 `ClientProtocol` without `Context` | Missing feature: the client design owns the invocation context | Invent a context in the core | The client design may add `Context` as a revision of the contract | core protocol tests |
| D11 `queryParams` allows extra parameters | A bug in Smithy-Java against the Smithy compliance-test spec | Require query-set equality as Smithy-Java does | Stricter cases use `forbidQueryParams` and `requireQueryParams` | conformance comparator tests |
| D12 Document builder `errorCorrection` fills required members | Missing feature: Smithy-Java's is a `TODO` no-op | Leave missing required members absent | Loaded and generated outputs agree on corrected members | document-builder tests |
| D13 Document builder keeps an unknown union member under `$unknown` | A bug: Smithy-Java's dynamic builder drops it while its generated unions keep it | Drop the member and fail `build` | Loaded and generated union values agree | document-builder tests |
| D14 `ClientPipeline` is built by its constructor, with no static `of` | A form the language needs: at the pinned compiler a static function cannot return an owner whose cleanup is a method (NUPP2131), and a plain return is not an owner | Smithy-Java's static `ClientPipeline.of(protocol, transport)` | The constructor takes the same `(protocol, transport)`, and callers write `ClientPipeline(protocol = ..., transport = ...)`; Smithy-Java's compatibility check between them is not needed while both are HTTP-only, since a mismatched `ClientProtocol` and `HttpTransport` do not type-check | pipeline tests |
| D15 `ClientConfig` is built by its constructor, which returns `affine(ClientConfig, ClientConfig.close)`, and has a `close` | A form the language needs: at the pinned compiler a record built from its fields is typed by its transport's concrete cleanup, so no `ClientConfig` parameter accepts one that holds a concrete transport, such as a test transport, and `own.adopt` and a type alias cannot name the config's cleanup | Smithy-Java's `ClientConfig.builder()` and a config with no `close` | Callers write `ClientConfig(transport = ..., ...)`; `DynamicClient.create` and later clients take `affine(ClientConfig, ClientConfig.close)`; `ClientConfig.closeTransport` leaves the public surface for a module-private cleanup | pipeline and dynamic client tests |

## Quality gates

| Gate | Workload and threshold | Evidence |
| --- | --- | --- |
| Correctness and conformance | Every named unit, modeled protocol, signing, endpoint, and generated/loaded parity case passes; no required case is skipped | `Smithy Nupp` case list and package results |
| Model provenance | Generated manifests name model, compiler, generator, schema format, and digest; clean generation twice is byte-identical | manifest check and zero diff |
| Dependency architecture | No generic package imports AWS or generated services; no dynamic/generated bypass of the shared pipeline | boundary checker and import graph |
| Lifecycle | Cancellation at head/upload/body, abandonment, saturation at limits 1/8/64, double close, and one million settled bounded-concurrency children leave zero live responses and zero retained pool capacity | lifecycle suites and retained-state counters |
| Performance | JSON codec median stays within 2.0x the bare `serde.json` reference; later codec baselines use margin 5 and other baselines margin 10 with at least ten forks; regressed, inconclusive, or withheld verdicts fail; retained heap/RSS may grow at most 10 percent | pinned-host benchmark JSON with checksums |
| Packaging | Every package installs from a clean checkout with only declared dependencies; generated slice compiles from regenerated output | clean package and generated-slice build logs |
| Security | No credential, signature, token, sensitive member, full URL, header, or body appears in errors, telemetry, manifests, or retained test artifacts | redaction scans and hostile-input tests |
| Release | All validation reports name one integrated commit and no required criterion is failed, blocked, or measured against another commit | gate report and manual preview issue |

## Migration increments

The landed t01–t08b code is not replayed. The core design audits its public
contracts, assigns them to the current architecture, and creates correction
tasks only for real gaps. The bounded segment then adds only the binding,
pipeline, direct endpoint selection, and dynamic invocation needed for loaded
`GetItem` over `InMemoryTransport`. The checkpoint runs before full-area
transport, provider, endpoint compiler, dynamic breadth, code generation, or
release work. Later component specs preserve one implementation PR per
reviewable task and may reuse landed code without claiming it was newly built.

## Segment

The segment loads `services/slice/model/slice.json`, selects
`example.slice#Slice`, accepts a document input for `GetItem`, expands the
`/items/{id}` label plus optional query/header bindings, serializes and
deserializes restJson1, resolves a deterministic endpoint through the direct
decision tree, selects the modeled SigV4 scheme, resolves a fixed in-memory
test identity, signs with a fixed clock after endpoint selection, executes one
shared `ClientPipeline` over `InMemoryTransport`, projects `ItemNotFound`, and
closes every body and call exactly once. The scripted exchange asserts the
canonical request, signed headers, authorization value, and response bytes;
the fixed credentials are test fixtures and never a credential source.

The segment design may name only symbols that this operation calls. Its first
implementation leaf must contain
`Depends on spec: smithy-nupp-rewrite-design-core`, so it cannot build on an
unimplemented core contract. Before its binding, signer, and endpoint
implementation leaves, the segment binds the core oracle runner's injected
operation invoker to `DynamicClient` over `ClientPipeline.execute` and runs the
`segment.*` scopes through that binding. It implements only the SigV4 signer
and in-memory identity slice exercised by this request; credential files,
provider chain breadth, native networking, endpoint bytecode, broad generated
clients, pagination, waiters, and publication remain out of scope. The
coherence report must show each exchanged type, extension key, error, and
ownership edge agrees between the core and segment designs before the
checkpoint can complete.

The checkpoint requires:

- the loaded operation traverses `DynamicClient` and
  `ClientPipeline.execute` with the expected phase trace;
- dynamic input, request bytes, response bytes, modeled error, and cleanup
  match the named target fixtures;
- the offline behavioral scope is exactly `segment.model-load`,
  `segment.schema-operation-lookup`, `segment.dynamic-input-coercion`,
  `segment.restjson1-success`, `segment.restjson1-modeled-error`,
  `segment.direct-endpoint`, `segment.sigv4-fixed-identity`,
  `segment.pipeline-phase-order`, and `segment.cleanup-close-cancel`; each leaf
  records the architecture IDs it covers;
- every claimed architecture item is satisfied and every other item is
  explicitly out of scope;
- the exact commit passes `Smithy Nupp` and an architecture checkpoint; and
- the approved offline behavioral scope reports no `FAIL`, `ERROR`, or
  `XPASS`, with each `XFAIL` or `UNSUPPORTED` explained. If the Nupp SCP
  backend or immutable assessment distribution is unavailable, the checkpoint
  remains open rather than substituting package tests.

## Component specs

| Spec | Purpose | Must follow |
| --- | --- | --- |
| `smithy-nupp-rewrite-design-core` | Audit and complete the landed model/schema/value/HTTP/codec/protocol/conformance foundation | This architecture |
| `smithy-nupp-rewrite-design-segment` | Design the one loaded `GetItem` vertical slice only | Architecture and core public contracts |
| `smithy-nupp-rewrite-design-binding` | Complete HTTP binding extension and wrapper behavior | Segment checkpoint and core/segment contracts, including the core's protocol contracts in `smithy.client` that `HttpBindingClientProtocol` extends |
| `smithy-nupp-rewrite-design-client` | Complete configuration, pipeline, concurrency, retry, errors, and telemetry | Segment checkpoint and core/segment contracts; it consumes no binding contract |
| `smithy-nupp-rewrite-design-transport` | Complete streaming/checksum policy and native transport | Segment checkpoint and the `HttpTransport` contract in `smithy.http` |
| `smithy-nupp-rewrite-design-provider` | Complete credentials, SigV4, AWS defaults/plugins, and service customizations | Segment checkpoint, client contracts, and the transport design's contracts in `smithy.http` |
| `smithy-nupp-rewrite-design-endpoints` | Complete bytecode compiler/evaluator and direct-resolver parity | Segment checkpoint and the provider's endpoint functions, which reach the evaluator through its generic function table and never through an import of `smithy.aws` |
| `smithy-nupp-rewrite-design-dynamic` | Complete dynamic-client breadth without a second capability path | Segment checkpoint and completed runtime contracts |
| `smithy-nupp-rewrite-design-codegen` | Complete generator, generated clients/models, pagination, and waiters | Segment checkpoint and dynamic/runtime contracts |
| `smithy-nupp-rewrite-design-release` | Complete packaging and compatibility migration | All public package and generated surfaces |

## Rollback

Each implementation task lands in one squash-merged PR and names the prior
passing command set. A task rolls back by reverting only its PR and rerunning
the previous task's gates. A design correction is a new spec PR; workers never
silently change an accepted public contract. Public cutover metadata may be
reverted without deleting landed SDK code or GitHub history.

## Open decisions

| ID | Decision needed | Owner and gate |
| --- | --- | --- |
| U1 | Acquire immutable official SigV4 and AWS partition inputs that may be published with the repository | Provider design; official-vector cases cannot be marked passed without them |
| U2 | Provide a reviewed Nupp SCP backend and immutable assessment distribution for the offline segment scope | Segment checkpoint; leave open if unavailable |
| U3 | Revisit the `io.http` adapter when HTTP/2, event streams, lower-level framing, or measured overhead requires an SDK-owned engine | Transport design and performance validation |

## Tasks

- [ ] `smithy-nupp-rewrite-design-core` Write the core design spec (AR1, AR2, AR4, AR6, AR7, AR8)
  - Writes spec: `specs/todo/sdk-rewrite/smithy-nupp-rewrite-design-core.md`
  - Door: one-way: any missing or revised exported core stubs are consumed by the segment and every later runtime or generator design.
  - The spec audits the landed t01–t08b code, owns exactly the core areas in `## Major component contracts`, and creates correction tasks only where the code and current architecture differ.
  - It lands complete public stubs only for missing or revised contracts, uses existing implemented source as evidence for unchanged contracts, and quotes passing build and model-validation output.
  - Its oracle runner takes the operation invoker as a function value and imports no client package; its only production invoker is `DynamicClient` over `ClientPipeline.execute`, which the segment binds. Oracle preparation (case corpus, loader, comparators, and runner) precedes any new protocol, codec, signer, or endpoint implementation task.
- [ ] `smithy-nupp-rewrite-design-segment` Write the bounded dynamic segment design spec (AR1, AR3, AR4, AR5, AR6, AR8)
  - Writes spec: `specs/todo/sdk-rewrite/smithy-nupp-rewrite-design-segment.md`
  - Door: one-way: its exported binding, client, endpoint, signing, and dynamic contracts are consumed by later runtime designs and generated clients.
  - The spec contains only the symbols and files the loaded `GetItem` segment calls, lands their public stubs and Smithy JSON AST model companions, and quotes passing stub-build and model-validation output.
  - Its first implementation leaf has `Depends on spec: smithy-nupp-rewrite-design-core`; it does not wait for the core build through this architecture task.
  - It binds the core oracle runner to `DynamicClient` and `ClientPipeline.execute` before its binding, signer, and endpoint tasks, and runs the `segment.*` scopes through that binding.
  - The segment includes only fixed-identity SigV4 signing for the modeled request; broad generation, native transport, provider-chain breadth, endpoint bytecode, pagination, waiters, and release work remain out of scope.
- [ ] `smithy-nupp-rewrite-design-coherence-segment` Check core and segment design coherence
  - `rewrites/smithy-nupp-rewrite/validation/design-coherence-segment.md` maps every exchanged type, extension key, error, ownership edge, oracle, and command between the core and segment specs and records no unresolved contradiction.
  - Any contradiction is corrected by a reviewed revision to the owning spec before this task closes.
- [ ] `smithy-nupp-rewrite-segment-checkpoint` Check the implemented dynamic segment
  - Depends on spec: `smithy-nupp-rewrite-design-core`
  - Depends on spec: `smithy-nupp-rewrite-design-segment`
  - `rewrites/smithy-nupp-rewrite/validation/segment.md` records the exact destination commit, its passing `Smithy Nupp` result, the architecture checkpoint, and every named offline behavioral leaf required by `## Segment`.
  - The report proves loaded `GetItem` traverses `DynamicClient`, `ClientPipeline.execute`, restJson1, direct endpoint resolution, and `InMemoryTransport`, with modeled success/error and deterministic cleanup.
- [ ] `smithy-nupp-rewrite-component-designs` Write the dependency-ordered full-area component designs
  - [ ] `smithy-nupp-rewrite-design-binding` Write the HTTP binding design (AR1, AR3, AR4, AR6, AR8)
    - Writes spec: `specs/todo/sdk-rewrite/smithy-nupp-rewrite-design-binding.md`
    - Door: one-way: its exported schema-extension and binding-wrapper contracts are consumed by the protocols that extend `HttpBindingClientProtocol`, such as `smithy.aws`'s restJson1 protocol, and by generated clients.
    - The spec owns `http-bindings-schema-extensions`, follows the checkpointed segment contracts, and names modeled protocol request and response oracle cases.
  - [ ] `smithy-nupp-rewrite-design-client` Write the client runtime design (AR3, AR4, AR6, AR7, AR8)
    - Writes spec: `specs/todo/sdk-rewrite/smithy-nupp-rewrite-design-client.md`
    - Door: one-way: its exported pipeline, configuration, retry, error, telemetry, and concurrency contracts are consumed by the dynamic client, the binding protocols, the provider, and generated clients.
    - The spec owns configuration, pipeline, concurrency, retry, errors, and telemetry and defines success, failure, cancellation, saturation, redaction, and phase-trace cases.
  - [ ] `smithy-nupp-rewrite-design-transport` Write the transport design (AR3, AR4, AR6, AR8)
    - Writes spec: `specs/todo/sdk-rewrite/smithy-nupp-rewrite-design-transport.md`
    - Door: one-way: its exported transport, body, lease, and streaming contracts in `smithy.http` are consumed by the client runtime and provider integrations, and its `smithy.transport` adapter is handed to a client at construction.
    - The spec owns streaming/checksum and native transport contracts and defines head/upload/body cancellation, abandonment, saturation, proxy, timeout, and disposal cases.
  - [ ] `smithy-nupp-rewrite-design-provider` Write the AWS provider design (AR3, AR4, AR6, AR7, AR8)
    - Writes spec: `specs/todo/sdk-rewrite/smithy-nupp-rewrite-design-provider.md`
    - Door: one-way: its exported identity, credential, signing, retry, endpoint-function, and provider-plugin contracts are consumed by AWS clients and services.
    - The spec owns credentials, SigV4, AWS defaults/plugins, and service customizations and names official signing and provider behavior oracles; unavailable official inputs remain a blocker.
  - [ ] `smithy-nupp-rewrite-design-endpoints` Write the endpoint compiler and runtime design (AR3, AR4, AR6, AR8)
    - Writes spec: `specs/todo/sdk-rewrite/smithy-nupp-rewrite-design-endpoints.md`
    - Door: one-way: its exported bytecode, compiler, evaluator, resolver, and parameter contracts are consumed by provider integrations and generated clients.
    - The spec owns endpoint resolution and names official vectors, direct/bytecode differential cases, malformed programs, bounds, and deterministic compilation assertions.
  - [ ] `smithy-nupp-rewrite-design-dynamic` Write the complete dynamic client design (AR1, AR3, AR5, AR6, AR8)
    - Writes spec: `specs/todo/sdk-rewrite/smithy-nupp-rewrite-design-dynamic.md`
    - Door: one-way: its exported loaded-model client, service, operation, and document-invocation contracts are consumed by users and parity tests.
    - The spec extends the checkpointed slice across the supported runtime surface without adding a dynamic-only protocol, retry, endpoint, auth, or error path.
  - [ ] `smithy-nupp-rewrite-design-codegen` Write the generator and generated-client design (AR1, AR2, AR3, AR5, AR7, AR8)
    - Writes spec: `specs/todo/sdk-rewrite/smithy-nupp-rewrite-design-codegen.md`
    - Door: one-way: its exported integration SPI, manifest, generated model, and generated client surfaces are consumed by codegen integrations, including the provider's, whose package the codegen design names, by service packages, and by users.
    - The spec owns generation, symbols/types, generated models/clients, pagination, and waiters and proves the generated projection consumes the already checkpointed dynamic/runtime contracts.
  - [ ] `smithy-nupp-rewrite-design-release` Write the packaging and compatibility design (AR6, AR7, AR8)
    - Writes spec: `specs/todo/sdk-rewrite/smithy-nupp-rewrite-design-release.md`
    - Door: one-way: its package names, dependency ranges, manifest compatibility, and preview release shape become contracts for generated services and downstream users.
    - The spec owns package publication shape, version ranges, compatibility checks, preview contents, and clean-install evidence; it does not authorize publication.
- [ ] `smithy-nupp-rewrite-design-coherence` Check full component-design coherence
  - `rewrites/smithy-nupp-rewrite/validation/design-coherence.md` maps every cross-design public type, dependency, lifecycle owner, oracle, command, and compatibility promise and records no unresolved contradiction or duplicate major-component owner.
  - Any gap is corrected in a reviewed revision to the owning architecture or design spec before this task closes.
- [ ] `smithy-nupp-rewrite-integration` Record the integrated destination commit
  - Depends on spec: `smithy-nupp-rewrite-design-core`
  - Depends on spec: `smithy-nupp-rewrite-design-segment`
  - Depends on spec: `smithy-nupp-rewrite-design-binding`
  - Depends on spec: `smithy-nupp-rewrite-design-client`
  - Depends on spec: `smithy-nupp-rewrite-design-transport`
  - Depends on spec: `smithy-nupp-rewrite-design-provider`
  - Depends on spec: `smithy-nupp-rewrite-design-endpoints`
  - Depends on spec: `smithy-nupp-rewrite-design-dynamic`
  - Depends on spec: `smithy-nupp-rewrite-design-codegen`
  - Depends on spec: `smithy-nupp-rewrite-design-release`
  - `rewrites/smithy-nupp-rewrite/validation/integration.md` records the final `nupp-lang/smithy-nupp` default-branch commit after every child spec task lands and that commit's `Smithy Nupp` result.
