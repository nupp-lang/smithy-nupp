# Smithy Nupp architecture

The overall document for the Smithy Nupp rewrite. It records decisions, owners, coverage by ID and the order of the design specs. Signatures and each area's detail belong to the design that owns the area. The landed code through pull request 105 is the baseline each row audits; a landed file moves, folds or retires only through a task that names it, as `## Migration increments` lists.
## Requirements
### Requirement AR1: One model and schema system
1. The runtime and the generator SHALL read Smithy through one `ModelAssembler` and one shape-to-`Schema` converter, and generated clients SHALL carry schemas the generator emits, with no second loader (A1, A4, A9).
2. Loaded and generated schemas SHALL share identity, extension keys, value construction and traversal, and a program SHALL build only the schemas it uses (A4, A12).
### Requirement AR2: Nupp-native, small public surface
1. The runtime and the authoritative generator SHALL be written in Nupp and the generator SHALL emit Nupp, with Smithy-Java as the structural reference and never the host (A2).
2. Each public package SHALL be a one-way door listed in `## One-way doors`, and every other package SHALL be internal (A2, A11).
### Requirement AR3: One operation pipeline
1. Dynamic and generated clients SHALL enter through `ClientPipeline.execute` and share protocol, binding, endpoint, retry, auth, transport, error and telemetry behavior (A3, A5, A6).
2. Invocation state SHALL differ from attempt state, and each attempt SHALL resolve the endpoint, the identity and the signature for the request it sends (A6, C5).
3. Each operation SHALL be one blocking call, with no asynchronous API and no wrapper package (A3, C1).
### Requirement AR4: Protocols and bindings
1. Each codec SHALL own one schema extension, HTTP binding SHALL own two, and the binding serializer and deserializer SHALL wrap the body codec (A4, A7).
2. The SDK SHALL ship the client protocols restJson1, awsJson1_0, awsJson1_1, awsQuery, ec2Query, rpcv2Cbor and restXml, each selectable at run time by shape ID and passing its modeled protocol tests through the one pipeline (A7, C13).
### Requirement AR5: Endpoints
1. Endpoints SHALL resolve from the `smithy.rules#endpointBdd` trait through one front end, one resolver interface and one function library, with the BDD-trait resolver as the dynamic client's default (C4).
2. A generated resolver SHALL add no public type, SHALL fit the `Endpoint resolver size budget` and SHALL pass the endpoint tests and the differential test (C4, A12).
### Requirement AR6: Identity, signing and configuration
1. AWS credentials SHALL resolve through a modular credential chain that meets `MCC1`–`MCC19` (C5).
2. SigV4, SigV4a and S3 Express signing SHALL pass the signing vectors and the SEP cases through the one pipeline (C5).
3. Configuration SHALL be an immutable snapshot built once, with one precedence order for the settings of `SC8`, and the AWS endpoint functions SHALL resolve through the one function library (C10, C4).
### Requirement AR7: Streams, checksums and retries
1. Data streams and event streams SHALL pass through the one pipeline, a generated client sending and receiving an event stream with its initial request and response (C6).
2. Flexible checksums SHALL cover request and response bodies, with `aws-chunked` framing and a trailing checksum for a streaming body (C6).
3. Retries SHALL follow the standard and adaptive strategies of the retry SEP, with replay safety, tokens and bounded `Retry-After` (C6).
### Requirement AR8: Dynamic client
1. The dynamic client SHALL ship in the first release as a public, supported client that meets `DC-1`–`DC-58`, with endpoints from the `endpointBdd` trait (C1, A3).
### Requirement AR9: Generated clients
1. The generator SHALL be deterministic, SHALL change generated files only through itself and SHALL emit paginators, waiters and data types over the shared runtime (A10, C3, C7).
2. A trimmed client SHALL be built from a two-operation projection and checked in pull request CI (C2, A11).
### Requirement AR10: Client and server split
1. Each client protocol SHALL have a server protocol for its shape ID that serializes outputs and modeled errors for a named operation, and only the mock plugin SHALL import both sides (A2).
2. The mock plugin SHALL serve queued outputs and modeled errors through the server protocol and the client's own protocol, and the SDK SHALL build no service framework (A2, C13).
### Requirement AR11: Conformance and release
1. The oracle runner and its pass lists SHALL land before any protocol, codec, signer, endpoint or model task, and every case on a pass list SHALL pass in CI (C13).
2. Every task SHALL use the Nupp compiler at `6fd533a0bd2ab333ea1b4122627714e64002135b` until a reviewed spec changes it, and each release criterion SHALL be a row of `## Quality gates` (A12, C13).
### Requirement AR12: Compatibility and lifecycle
1. Each versioning unit SHALL have a scheme, a break carrier and a dependency range, and generated clients SHALL depend on the runtime by range (A13).
2. Bodies, responses, transports, attempts, clients, identities, retry tokens and generated artifacts SHALL have named owners, bounded lifetimes and testable cancellation, malformed input and repeated close (A8, A12).
3. Errors, logs and telemetry SHALL carry no body, header, credential, signature or full URL, and telemetry SHALL have bounded cardinality (A6, C6).
## Scope
This is an `existing-target` rewrite in `nupp-lang/smithy-nupp`, which is the tracker and the destination. The new SDK lives at the repository root as `packages/smithy-<name>/` and `services/<name>/`, the rewrite's documents in `rewrite/`, and this spec set in `specs/`. There is no legacy SDK (`Legacy SDK: none` in `rewrite/assignment.md`) and no WIP SDK. The first release delivers `SC1`–`SC8` of the assignment; the coverage record in `## Component specs` gives each an owner. Not in scope, as the assignment says: transfer managers, encryption clients, endpoint discovery, S3 Access Grants and the Cognito credential provider. Each fails with a clear error when a model needs it. Landed baseline (`rewrite/diagnosis/runtime.md`, `rewrite/diagnosis/codegen.md`): 11 packages with source, restJson1 only, JSON only, one attempt per call with no retry, a SigV4 stub, no generated client and no network transport. Each design row below audits its landed packages and records what it keeps, moves or replaces.
## Implementation language
All runtime, model, schema, codec, binding, client, endpoint, credential, transport, generator and conformance code is Nupp, and the generator emits Nupp. Shell is limited to build orchestration under `scripts/`. Smithy-Java supplies responsibilities and invariants; Nupp records, interfaces, refinements, affine ownership and suspension express them with no Java class hierarchy, service loader, builder, Gradle or JVM host.
## Platform floor
| Item | Minimum | Host | Build and test command |
| --- | --- | --- | --- |
| Compiler | Nupp `core-dev` `6fd533a0bd2ab333ea1b4122627714e64002135b` | `nupp.pin.json` | `sh scripts/pinned-compiler.sh` then `sh scripts/check-all.sh` |
| CI platform | Ubuntu 24.04 ARM64 | `ubuntu-24.04-arm` runner | `sh scripts/check-all.sh` |
| Local platform | macOS ARM64 | pinned local toolchain | `NUPP_TEST_JOBS=2 sh scripts/check-all.sh` |

Every library the SDK uses is the Nupp standard library at the pin: `nupp.io.http`, `nupp.digest` and TLS (`nupp.io.http` over libcurl). No third-party dependency enters the minimum install. The pin file's `host` field names `macos-arm64` only; the CI row above is read from `.github/workflows/smithy-nupp.yml`. A floor raise is an owner decision in `## Open decisions`.
## Compatibility policy
The basis is no legacy SDK (`rewrite/diagnosis/compatibility.md`). Maturity is `pre-ga`: deliberate change is allowed, accidental divergence between generated and dynamic clients or between packages is not.

| Versioning unit | Scheme and break carrier | Independent release | Dependency rule |
| --- | --- | --- | --- |
| Shared runtime, `smithy.*` packages other than the generator and generated clients | `0.y.z`; a break moves the minor | No, all runtime packages release together | One `0.y` line |
| Generated service clients a user generates with `scripts/codegen.sh` | `0.y.z`; a generated API break moves the client minor | Yes | `smithy.*` runtime `>=0.y.0,<0.(y+1).0`, never an exact pin (A13) |
| Code generator: the `scripts/codegen.sh` command and its manifest format, over the internal `smithy.codegen` and `smithy.clientgen` | `0.y.z`; an output format break moves the minor and regenerates fixtures | Yes | Manifest records generator and schema format versions |
| Plugin SPI, the plugin contracts of `smithy.client` | Carried by the runtime minor | No | A new optional capability is additive; a required method needs a new SPI version |

| Chapter 12 behavior | Commitment | Executable check |
| --- | --- | --- |
| Defaults and configuration precedence | Committed | `smithy.client` precedence tests over `configuration-precedence-tests.json` |
| Retries and timeouts | Committed for standard and adaptive | Retry SEP cases through the pipeline with a fake clock, in `conformancetest/retryCases` |
| Endpoint precedence | Committed | `endpointTests` through every resolver plus the differential test |
| Credential sources | Committed for the sources of `SC6` | Modular credential chain suite |
| Streams | Committed for data streams and event streams | `streaming-operations.md` cases and an event stream round trip |
| Pagination | Committed | Paginator tests over the `paginated` trait |
| Checksums | Committed | `flexible-checksums` fixtures |
| Request metadata and protocol selection | Committed for the seven shipped protocols | Protocol selection matrix; an unknown protocol fails at client creation |
| Document coercion | Committed | Loaded and generated parity fixtures |

| Future addition | Non-breaking mechanism |
| --- | --- |
| Operation | A generated method and an operation descriptor; dynamic lookup stays open by shape ID |
| Member or error | Absence kept apart from a value; unknown response members ignored; a registered modeled error with the unmodeled service error as fallback |
| Enum value or union variant | An unknown value or variant keeps its string or name and value |
| Extension-point method | A new optional capability interface, never a required method on an old one |

The public-surface check, the schema format check and the boundary check of `smithy.compat` guard each landed surface, and each design adds checks for the surfaces it introduces.
## Breaking changes from previous version
None. There is no legacy SDK.
## Repositories and packages
One repository. Every package is `packages/smithy-<name>/`; the internal generated test services are `services/<name>/`. The packages and their sides are in `## Levels`. Scripts compose include roots in `scripts/bootstrap.sh` from the `Imports` column; the manifests `nupp.lua` are generated and checked by `bootstrap.sh --verify`.
## Components
| Component | Package and path | Public types it exports | Forbidden dependencies | Owner |
| --- | --- | --- | --- | --- |
| Model library | `smithy.model`, `packages/smithy-model/` | `ShapeId`, `Node`, `ModelAssembler`, `Model`, `ValidationEvent`, `Validator`, `KnowledgeIndex`, `LoadLimits` | Every other rewrite package | `smithy-nupp-rewrite-design-core-model` |
| Schemas and values | `smithy.schema`, `packages/smithy-schema/` | `Schema`, `TraitKey`, `SchemaExtensionKey`, `SchemaRegistry`, `Value`, `Document`, `Context`, `ShapeSerializer`, `ShapeDeserializer` | Client, server, provider, generated code | `smithy-nupp-rewrite-design-core-schema` |
| Retry contract | `smithy.retry`, `packages/smithy-retry/` | `RetryStrategy`, `RetryToken`; `StandardRetryStrategy` and `AdaptiveRetryStrategy` are the `retries-timeouts` part `smithy-nupp-rewrite-build-retries` adds | Any other rewrite package | `smithy-nupp-rewrite-design-core-schema` |
| Telemetry | `smithy.telemetry`, `packages/smithy-telemetry/` | `InternalLogger`; metrics and tracing attach as `ClientInterceptor`s, as Smithy-Java's `OperationMetricsInterceptor` does | Any other rewrite package | `smithy-nupp-rewrite-design-telemetry` |
| HTTP messages and bodies | `smithy.http`, `packages/smithy-http/` | `HttpRequest`, `HttpResponse`, `HttpHeaders`, `HttpBody`, `HttpTransport`, `TransportOptions`, `TransferState` | Any other rewrite package | `smithy-nupp-rewrite-design-http` |
| Native transport | `smithy.transport`, `packages/smithy-transport/` | an `HttpTransport` over `nupp.io.http`, the counterpart of Smithy-Java's `JavaHttpClientTransport`, whose type name the HTTP design gives | Retry, protocols, provider configuration | `smithy-nupp-rewrite-design-http` |
| Auth contracts | `smithy.auth`, `packages/smithy-auth/` | `Identity`, `IdentityResolver`, `Signer`, `AuthScheme`, `AuthSchemeResolver` | Client, provider | `smithy-nupp-rewrite-design-contracts` |
| Endpoint rules | `smithy.endpoints`, `packages/smithy-endpoints/` | `EndpointResolver`, `EndpointResolverParams`, `Endpoint`, `RulesFunction`, `RulesExtension`; the BDD-trait resolver is internal and `EndpointRulesPlugin` in `smithy.client` installs it | Provider functions in the evaluator, client | `smithy-nupp-rewrite-design-endpoints` |
| Codecs | `smithy.codec`, `smithy.cbor`, `smithy.xml` | `JsonCodec`, `Rpcv2CborCodec`, `XmlCodec` | Client, HTTP | `smithy-nupp-rewrite-build-codecs` |
| Event streams | `smithy.eventstream`, `packages/smithy-eventstream/` | The frame codec `AwsEventFrame`, `AwsFrameEncoder`, `AwsFrameDecoder`; the contracts it implements, `EventStream`, `EventEncoder`, `EventDecoder`, `Frame`, `FrameEncoder`, `FrameDecoder` and `FrameProcessor`, sit in `smithy.schema`, as Smithy-Java's `core` holds them | Client, AWS | `smithy-nupp-rewrite-design-streaming` |
| HTTP bindings | `smithy.binding` | `HttpBinding`, `RequestSerializer`, `ResponseDeserializer`, `HttpBindingSchemaExtensions`; the binding serializer and deserializer are internal | Client and server packages | `smithy-nupp-rewrite-design-bindings` |
| Client core | `smithy.client`, `packages/smithy-client/` | `Client`, `ClientConfig`, `ClientProtocol`, `ClientTransport`, `HttpClientProtocol`, `ProtocolRegistry`, `ClientPlugin`, `ClientInterceptor`, `EndpointRulesPlugin`, `Paginator`, `SdkError`; `ClientPipeline` and `ClientCall` are internal, as in Smithy-Java | Provider, generated code, server | `smithy-nupp-rewrite-design-core-client` |
| Dynamic client | `smithy.dynamic` | `DynamicClient`, a `Client`, and `DynamicOperation` | Any second protocol, endpoint, retry or auth path | `smithy-nupp-rewrite-design-dynamic-client` |
| Server protocol contract | `smithy.serverprotocol` | `ServerProtocol` | Client | `smithy-nupp-rewrite-design-server-protocol` |
| Mock plugin | `smithy.mock`, `smithy.awsmock` | `MockPlugin`, `awsmock.serverProtocols` | Provider imports in the generic mock | `smithy-nupp-rewrite-design-mock` |
| Credential chain | `smithy.credentials` | `IdentityChain`, `ChainIdentityProvider`, `StandardProvider`, `CredentialProcessHandler`, `AwsCredentialsIdentity` | Client side parts | `smithy-nupp-rewrite-design-credential-chain` |
| SigV4 signers | `smithy.sigv4signer`, internal | internal: `SigV4Signer`, `SigV4aSigner`, `SigningParameters`, `SigningKey`, `SigningCache`, `SigV4EventSigner` | Client side parts | `smithy-nupp-rewrite-build-sigv4` |
| SigV4 auth schemes | `smithy.sigv4` | `SigV4AuthScheme`, `SigV4aAuthScheme`, `SigV4Settings`, `SigV4aSettings` | Server packages | `smithy-nupp-rewrite-build-sigv4` |
| AWS endpoint functions | `smithy.awsendpoints` | `AwsRulesExtension`; `AwsRulesFunction` and `AwsRulesBuiltin` are internal | Client side parts | `smithy-nupp-rewrite-build-aws-endpoints` |
| AWS shared settings | `smithy.aws` | `AwsProfileFile` and the shared settings sources | Client side parts | `smithy-nupp-rewrite-design-aws-shared` |
| Generator core | `smithy.codegen`, internal | internal: `CodeGenerationContext`, Smithy's `SymbolProvider` | Runtime feature logic | `smithy-nupp-rewrite-design-codegen` |
| Client generator | `smithy.clientgen`, internal | internal: `ClientInterfaceGenerator`; users run `scripts/codegen.sh` | Runtime feature logic copied into generated source | `smithy-nupp-rewrite-design-generated-clients` |
| Foundation tooling | `smithy.compat`, `smithy.conformance` | `SurfaceSnapshot`, `ImportBoundaryCheck`, `ProtocolTestRunner`, `ProtocolTestCorpus`, `TestFilter` | Client, server, provider | `smithy-nupp-rewrite-design-foundation` |
| JMESPath | `smithy.jmespath` | internal: no application imports it | Client | `smithy-nupp-rewrite-build-jmespath` |
| Server protocol base and protocols | `smithy.serverbase`, `smithy.serverprotocols`, `smithy.awsserver` | internal: no public export | Client side packages | `smithy-nupp-rewrite-build-server-protocols` |
| Waiters | `smithy.waiter` | `Waiter`; `Paginator` sits in `smithy.client`, as in Smithy-Java's client core, and this row adds it there | Provider, generated code | `smithy-nupp-rewrite-build-pagination-waiters` |
| Client protocols | `smithy.clientbinding`, `smithy.rpcv2`, `smithy.awsclient` | `HttpBindingClientProtocol`, `RpcV2CborProtocol`, `RestJsonClientProtocol`, `AwsJson1Protocol`, `AwsJson11Protocol`, `AwsQueryClientProtocol`, `Ec2QueryClientProtocol`, `RestXmlClientProtocol`, `RegionSetting` | Server packages | `smithy-nupp-rewrite-build-protocols` |
| S3 Express session auth | `smithy.s3express` | `S3ExpressPlugin`; `S3ExpressAuthScheme` is internal | Server packages | `smithy-nupp-rewrite-build-sigv4` |
| Credential and token sources | `smithy.awscreds` | `ImdsCredentialProvider`, `ProfileAssumeRoleProvider`, `ProfileWebIdentityProvider`, `EnvWebIdentityProvider`, and the SSO and login providers Smithy-Java lacks; the STS resolvers are internal | Server packages | `smithy-nupp-rewrite-build-credential-sources` |
| Test services | `services/slice/`, `services/awsslice/`, internal | internal: generated test clients | Hand-written runtime logic | `smithy-nupp-rewrite-build-test-services` |
## Dependency direction
Every edge reads `A -> B`: B imports A. The packages and their imports are the `## Levels` table, which the dependency check reads; each line of the diagram below is one level. In the diagram, `B <- A, C` means B imports A and C, with the `smithy.` prefix left off. It is drawn from the `Imports` column of `## Levels`.
- Dependency rules: `scripts/depcheck/rules/`

```text
L0: compat; http; model; retry; telemetry
L1: schema <- http, model; transport <- http
L2: auth <- http, model, schema; binding <- http, model, schema; codec <- model, schema; codegen <- model, schema; conformance <- http, model, schema; endpoints <- http, model, schema; jmespath <- schema; serverprotocol <- http, model, schema
L3: awsendpoints <- endpoints, schema; cbor <- codec, schema; client <- auth, endpoints, http, model, retry, schema, telemetry; credentials <- auth, http, retry, schema; eventstream <- codec, http, schema; serverbase <- binding, codec, http, model, schema, serverprotocol; xml <- codec, schema
L4: aws <- auth, credentials, endpoints, http, retry, schema; awsserver <- codec, eventstream, http, schema, serverbase, serverprotocol, xml; clientbinding <- binding, client, codec, http, schema; clientgen <- client, codegen, endpoints, schema; dynamic <- auth, client, codec, endpoints, http, model, schema; mock <- client, http, model, schema, serverprotocol; serverprotocols <- cbor, codec, http, schema, serverbase, serverprotocol; sigv4signer <- auth, credentials, http, schema; waiter <- client, jmespath, schema
L5: awsclient <- auth, aws, awsendpoints, client, clientbinding, codec, credentials, endpoints, eventstream, http, schema, xml; awsmock <- awsserver, mock, serverprotocol, serverprotocols; rpcv2 <- cbor, client, clientbinding, codec, eventstream, http, schema
L6: services/awsslice <- awsclient, client, codec, endpoints, http, schema; services/slice <- awsclient, client, clientbinding, codec, endpoints, http, schema; sigv4 <- auth, awsclient, client, credentials, http, schema, sigv4signer
L7: awscreds <- auth, aws, awsclient, client, credentials, dynamic, http, sigv4, transport; s3express <- auth, aws, awsclient, client, dynamic, sigv4
```

Generic runtime packages never import `smithy.awsclient`, `smithy.transport`, `services/*` or generated types. Transport contracts live in `smithy.http`; `smithy.transport` implements them and a client receives one at construction. A client package never imports a server package, a server package never imports a client package, and only a mock package imports both. The native transport never retries.
## Runtime schemas
`smithy.model` owns `ShapeId`, `Node`, the shape and trait types and the model library's eight parts: the `ModelAssembler` with one source shape that admits more kinds later (the first accepts Smithy JSON AST), shapes and traits with unknown traits kept as `Node` values, `Node`, `ValidationEvent` with a `Validator` contract, the structural checks the assembler always applies with a result that holds the `Model` and its events, `KnowledgeIndex`, and the minimum scope (no IDL parser, no selectors, no metadata validators, no value validators). `smithy.schema` owns the shape-to-`Schema` converter, the registry that interns `Schema` values, compact simple, aggregate, member and operation schemas, typed traits, recursive references, `TraitKey<T>`, `SchemaExtensionKey<T>`, `Value`, schema-backed `Document`, the typed `Context` and the serde interfaces, with the codec contract `Codec`, `MessageSerializer`, `MessageDeserializer` and `SerdeError`. There is one loader and one converter: model JSON to `ModelAssembler` to `Model` to the converter to schemas for the dynamic client, and generated schemas from `smithy.clientgen` with no run-time model loading for a generated client.

Generated schemas take the form Nupp lays out cheapest: one module per service that builds a schema on first use per shape, because the VM has no static data layout for a recursive graph; loading the SDK or one client builds none for an unused service or shape, and an eager whole-service build is a finding. Loaded and generated schemas use one identity, one set of extension keys and one traversal. Unknown enum and union values stay representable. Schema extensions publish once and are immutable. The design of `core-schema` gives the types and the startup, memory and lookup budgets.
## Schema extensions and HTTP bindings
Each codec owns one typed extension. HTTP binding owns exactly two: member routes for structures, and method, URI, literal query and status for operations. `HttpBindingSerializer` and `HttpBindingDeserializer` wrap the selected body codec, route labels, query, query maps, headers, prefix headers, payloads and status, and delegate document-body and structured-payload content to the codec. There is no standalone plan, no client-owned schema cache, no combined extension and no HTTP-aware codec. The server direction of binding is a request deserializer and a response serializer in `smithy.serverbase`, which reads the same two extensions.
## Endpoint resolution
One front end turns the `smithy.rules#endpointBdd` trait into one expression IR. The BDD-trait resolver (the tree back end, compiled on first use) is the dynamic client's default. A generated resolver is the codegen back end over the same IR; it adds no public type, is switched back to the BDD-trait resolver without a public API change, and ships only with speed evidence on the endpoint test suite. The `Endpoint resolver size budget` is 2: a generated resolver adds at most twice the byte size of each service's `endpointBdd` trait as compact JSON. There is one `EndpointResolver` interface and one shared function library of `RulesFunction` values; the AWS functions and partitions enter by explicit registration from `smithy.awsendpoints`, and no provider branch sits in a resolver. Context comes from client configuration, built-ins, static operation context, input and overrides, and the result is one URL, headers and properties. Tests: each service's `endpointTests` through every resolver, the S3 `endpoint-bdd` cases, and the differential test. `smithy-nupp-rewrite-design-endpoints` audits the landed resolvers: it keeps the landed function library, renaming `EndpointFunction` to Smithy-Java's `RulesFunction` and `FunctionTable` to `RulesExtension` in `surface.json`, and retires the bytecode evaluator and `smithy.endpointcompiler`, which nothing consumes once the codegen back end works from the IR (D6).
## Client pipeline and runtime roles
`ClientPipeline.execute` runs: before execution, serialization, before the retry loop, per attempt (endpoint, identity, auth, signing, transmission, deserialization, attempt completion), the retry decision and execution completion. Serialization happens once; each retry takes retry-safe body state, resolves the attempt's endpoint, auth and identity again and signs the message it sends. Attempt and execution completion run exactly once on success, failure, cancellation and short circuit. `ClientCall` holds invocation state; `AttemptContext` holds one attempt's endpoint, identity, signed request, response and retry token. Configuration is an immutable snapshot built at construction: request overrides, then explicit client configuration, environment, shared configuration, provider defaults, then SDK defaults. Auth options resolve in order and the first supported option with a resolver wins; identity and signing run after the final endpoint, and an endpoint scheme override re-resolves identity. The standard retry strategy takes a token before attempt one, invalidates and refreshes it before a retry, enforces maximum attempts and a bounded quota, and never retries a non-replayable body that began transmission; cancellation interrupts backoff and transmission.

| Role | Component | Owner |
| --- | --- | --- |
| Pipeline, calls, interceptors, plugins, configuration, the client protocol contract and registry | `smithy.client` | `smithy-nupp-rewrite-design-core-client` |
| HTTP binding client protocol | `smithy.clientbinding` | `smithy-nupp-rewrite-build-protocols` |
| Auth scheme, identity resolver, caching, signer contracts | `smithy.auth` | `smithy-nupp-rewrite-design-contracts` |
| Credential chain | `smithy.credentials` | `smithy-nupp-rewrite-design-credential-chain` |
| Endpoint resolver, function library | `smithy.endpoints` | `smithy-nupp-rewrite-design-endpoints` |
| SigV4 and SigV4a auth schemes and settings | `smithy.sigv4` | `smithy-nupp-rewrite-build-sigv4` |

Errors keep modeled and service metadata and redact bodies, headers, credentials, signatures and tokens. Telemetry allows service, operation, attempt, outcome, retry reason and auth scheme as attributes, and bans full URLs, headers, bodies, credentials and free error text.

| State | Key and owner | Lifetime and bound | Invalidation |
| --- | --- | --- | --- |
| Schema extension | Schema and key; the schema | Schema lifetime; one value per key | Immutable after publication |
| Identity | Scheme, resolver and scope; the client's resolver | Earlier of expiry, client close or a bounded count | Expiry, auth failure, close; concurrent refreshes coalesce |
| Retry quota | Retry scope; the client's strategy | Client lifetime; bounded capacity | Attempt outcome; close |
| Connection capacity | Origin, proxy, TLS key; the transport | Transport lifetime; bounded total and per key | Idle expiry, failure, response disposal, close |
## Transport
The SDK owns its transport policy and a contained adapter over `nupp.io.http`. The Nupp standard library has `Client`, `Response` and `Provider` interfaces over libcurl (`rewrite/diagnosis/runtime.md`, H4) and no lower-level framing primitives, so the adapter is a documented exception to owning the engine; a custom engine is rejected as premature. The SDK owns admission, per-host and total limits, pooling policy, transfer state, timeouts, cancellation, proxy settings, redirect policy, streaming wrappers and response disposal, and the response body closes on every path. Revisit when HTTP/2 framing is needed for event streams, when measured adapter overhead passes its budget, or when lower-level primitives are stable. Tests cover cancellation during head, upload and body waits, abandonment, saturation and double close. Whether each `TransportOptions` field maps onto the standard library client is unsettled (`rewrite/diagnosis/runtime.md` H4); the `transporttest/optionsProbe` test that `smithy-nupp-rewrite-design-http` names settles it in CI.
## Invocation model
`Nupp` is blocking only (`rewrite/assignment.md`): each operation is one blocking call over the one `ClientPipeline`, and a caller runs calls concurrently with Nupp's task scopes and worker pools, which suspend without changing a function's return type. There is no asynchronous API, no wrapper package and no package named for a call form. A test through the pipeline proves bounded concurrency, cancellation that interrupts backoff and transmission and leaves nothing running, and backpressure on a streaming body. The `smithy-nupp-rewrite-note-async` task owns it.
## Code generation
Generation runs the ordered phases of the generator page: validated model in, symbol and type resolution, schema emission, records, unions, enums and errors, operation descriptors, clients, configuration, paginators, waiters, and a manifest. Generated files change only through the generator, a second run is byte identical, and manifests record the model, compiler, generator, schema format and artifact digests. A trimmed client (C2) is built by a Smithy build projection that filters operations before ordinary generation; the generator has no second mode, and the `smithy-nupp-rewrite-trimmed-client` task lands the check in pull request CI from a two-operation projection. Generated types serialize through runtime codecs without a generated client. The generator requires a model Smithy already validated and fails with a diagnostic on a structurally invalid one.
## Major component contracts
| Area | Owner row | Contract decision | Negative contract |
| --- | --- | --- | --- |
| `model-ingestion` | `smithy-nupp-rewrite-design-core-model` | `ModelAssembler` over JSON AST with limits and events | No second loader, no value validators |
| `codegen-orchestration` | `smithy-nupp-rewrite-design-codegen` | Ordered phases, manifest, deterministic output | No generator logic in the runtime |
| `symbol-type-dependency-resolution` | `smithy-nupp-rewrite-design-codegen` | One symbol provider, collision rules, imports | No Java naming leaks |
| `runtime-schemas` | `smithy-nupp-rewrite-design-core-schema` | Interned compact schemas, extensions | No eager whole-service build |
| `runtime-values` | `smithy-nupp-rewrite-design-core-schema` | `Value` and `Document` with copy on change | No mutation after construction |
| `generated-models-errors` | `smithy-nupp-rewrite-design-codegen` | Records, unions, enums, errors with unknown values | No behavior beyond access |
| `codec-primitives` | `smithy-nupp-rewrite-build-codecs` | JSON, CBOR, XML over shared timestamp and number helpers | No HTTP knowledge |
| `protocol-implementations` | `smithy-nupp-rewrite-build-protocols` | Registered by shape ID, body codec composition | No ambiguous selection |
| `http-bindings-schema-extensions` | `smithy-nupp-rewrite-design-bindings` | Two extensions and wrapper serde | No plan type, no combined extension |
| `http-message-primitives` | `smithy-nupp-rewrite-design-http` | Immutable messages, copy on change headers | No client policy |
| `streaming-event-streams-checksums` | `smithy-nupp-rewrite-design-streaming` | Data streams, event streams and frames; flexible checksums and `aws-chunked` are the part `smithy-nupp-rewrite-design-http` owns | No buffering of an unbounded body |
| `http-transport` | `smithy-nupp-rewrite-design-http` | Admission, pooling, transfer state, disposal | No retry in the transport |
| `client-configuration` | `smithy-nupp-rewrite-design-core-client` | Immutable snapshot and one precedence | No request-time external read |
| `client-execution-pipeline` | `smithy-nupp-rewrite-design-core-client` | Ordered phases, exactly-once completion | No second pipeline |
| `async-concurrency` | `smithy-nupp-rewrite-note-async` | Blocking calls, task scopes, cancel-safe | No async API |
| `retries-timeouts` | `smithy-nupp-rewrite-build-retries` | Standard and adaptive strategies | No transport retry |
| `identity-credentials` | `smithy-nupp-rewrite-design-credential-chain` | Modular chain, cache, coalesced refresh | No credential in an error |
| `auth-signing` | `smithy-nupp-rewrite-design-contracts` | Scheme options and per-attempt signing; the SigV4, SigV4a and S3 Express schemes are the part `smithy-nupp-rewrite-build-sigv4` owns | No sign before the final endpoint |
| `endpoint-resolution` | `smithy-nupp-rewrite-design-endpoints` | One front end, BDD-trait resolver | No provider branch in a resolver |
| `error-handling` | `smithy-nupp-rewrite-design-core-client` | `SdkError` with categories, modeled errors | No body or header in a message |
| `telemetry` | `smithy-nupp-rewrite-design-telemetry` | Interfaces, bounded attributes | No effect on call results |
| `generated-service-clients` | `smithy-nupp-rewrite-design-generated-clients` | Operation methods over the pipeline | No behavior of its own |
| `dynamic-clients` | `smithy-nupp-rewrite-design-dynamic-client` | `DC-1`–`DC-58`, `DYNAMIC_CLIENT` metric | No dynamic-only path |
| `pagination` | `smithy-nupp-rewrite-build-pagination-waiters` | Paginators over the `paginated` trait | No unbounded loop |
| `waiters` | `smithy-nupp-rewrite-build-pagination-waiters` | Acceptors, delay, JMESPath | No polling after cancel |
| `aws-shared-behavior` | `smithy-nupp-rewrite-design-aws-shared` | User agent, invocation ID, region, settings | No service branch in the core |
| `service-customizations` | `smithy-nupp-rewrite-design-aws-shared` | Claimed IDs against the model's manifest | No unclaimed silent customization |
| `packaging-distribution` | `smithy-nupp-rewrite-validate-packaging` | Install unit per package | No generator in the minimum install |
| `compatibility-migration` | `smithy-nupp-rewrite-validate-compatibility` | Policy table checks | No unchecked promise |
| `testing-conformance` | `smithy-nupp-rewrite-design-foundation` | Oracle runner, pass lists, mock plugin by `smithy-nupp-rewrite-design-mock` | No test-only path |
## Smithy-Java reference mappings
Pinned commit `98f5aad358f67ed73173e9eea55206c473e23e0a`; every path below exists there.

| Smithy-Java module and path | Target component and design | Idiomatic Nupp construct | Rejected literal mechanism |
| --- | --- | --- | --- |
| `core/src/main/java/software/amazon/smithy/java/core/schema/Schema.java` | `smithy.schema`, `smithy-nupp-rewrite-design-core-schema` | Interned records with typed keys | Class hierarchy of shapes |
| `client/client-core/src/main/java/software/amazon/smithy/java/client/core/ClientPipeline.java` | `smithy.client`, `smithy-nupp-rewrite-design-core-client` | Internal constructor with named arguments returning an owner with `close`; protocol and transport compatibility held by their types (D3) | A static `of` that calls `validateProtocolAndTransport` and then the constructor, and a builder |
| `auth-api/src/main/java/software/amazon/smithy/java/auth/api/identity/IdentityResolver.java` | `smithy.auth`, `smithy-nupp-rewrite-design-contracts` | Interface with a result value | Checked exceptions |
| `endpoints/src/main/java/software/amazon/smithy/java/endpoints/EndpointResolver.java` | `smithy.endpoints`, `smithy-nupp-rewrite-design-endpoints` | Interface and explicit function table | Service loader |
| `http/http-binding/src/main/java/software/amazon/smithy/java/http/binding/HttpBinding.java` | `smithy.binding`, `smithy-nupp-rewrite-design-bindings` | Wrapper serde over two extensions | Reflection |
| `aws/aws-sigv4/src/main/java/software/amazon/smithy/java/aws/client/auth/scheme/sigv4/SigV4AuthScheme.java` | `smithy.sigv4`, `smithy-nupp-rewrite-build-sigv4` | Public scheme and settings; the signer in internal `smithy.sigv4signer` (D5) | A public signer |
| `aws/aws-credential-chain/src/main/java/software/amazon/smithy/java/aws/credentials/chain/IdentityChain.java` | `smithy.credentials`, `smithy-nupp-rewrite-design-credential-chain` | Slot list assembled at construction | Mutable global chain |
## Idiom profile
Greenfield conventions over the landed ones, read from `packages/*/src`: modules named `smithy.<name>` with `require` and typed `export` records; immutable `@readonly` fields; refinements and literal unions instead of class hierarchies (`SdkErrorCategory`, `TransportErrorKind`); affine ownership with an explicit `close` for owners (`affine(T, close)`); suspension through task scopes for concurrent calls; no global registries (`ProtocolRegistry` is an explicit table); doc comments state behavior, errors and lifecycle and name no rewrite-process thing; formatting by `nupp fmt --check`, and lints at their default levels inside `nupp check`, at the pin.
## Flows
- Dependency flow: an application imports a generated service or `smithy.dynamic`, which imports `smithy.client`, which imports the shared contracts (`smithy.auth`, `smithy.endpoints`, `smithy.retry`, `smithy.http`, `smithy.schema`); the client receives a protocol, a transport and a credential chain at construction, never importing `smithy.awsclient` or `smithy.transport`.
- Operation flow: `DynamicClient.call` or a generated method builds a `ClientCall` and calls `ClientPipeline.execute`. The pipeline serializes once through the client protocol, then per attempt resolves the endpoint with the BDD-trait resolver, selects an auth option, resolves identity through the credential chain, signs with SigV4, sends through the transport, deserializes through the protocol's codec and decides a retry from modeled traits, transfer state and `Retry-After`. A retried streaming upload with an expired credential invalidates the identity, resolves it again, signs the same replayed body and sends; a body that began transmission and cannot replay fails with its transport error.
- Model-to-artifact flow: `smithy build` validates the model and emits JSON AST; `smithy.codegen` reads it through `ModelAssembler`, resolves symbols, emits schemas, types and operation descriptors, `smithy.clientgen` emits the client and the generated resolver, and the manifest records digests; `scripts/` regenerates and compares.
- Lifecycle flow: a client owns its transport, resolvers and caches; each call owns its body and response; `close` on the client closes the transport once, cancel interrupts backoff and transmission, and repeated close is a no-op. Migration flow: no user code depends on a released version, so each landed surface changes only through its owning design, with `surface.json` updated in the same pull request and `smithy.compat verify` passing.
## Decisions
| Decision | Rationale | Rejected alternative | Consequence | Validation |
| --- | --- | --- | --- | --- |
| D1 Transport adapts `nupp.io.http` inside `smithy.transport` | The pinned standard library has an HTTP client (`src/nupp/io/http/contracts.nupp`) and no framing primitives; whether every option maps is H4, open until the probe runs | A custom engine now | Event streams over HTTP/2 wait on primitives | `transporttest/optionsProbe`; cancellation, abandonment, saturation, double close tests |
| D2 One blocking call per operation | `Nupp` is blocking only in the guide's table | An async API | Concurrency uses task scopes | `smithy-nupp-rewrite-note-async` test through the pipeline |
| D3 Constructors with named arguments, not `of` or builders, for `ClientPipeline` and `ClientConfig` | A form Nupp needs for the same intent: Smithy-Java's package-private `ClientPipeline.of` calls `validateProtocolAndTransport(protocol, transport)` (`client/client-core/src/main/java/software/amazon/smithy/java/client/core/ClientPipeline.java:83`), which throws when the two message exchanges differ (`:95-101`), and then the constructor; in the landed pipeline the types hold that check, since `ClientProtocol` builds and reads only `http.HttpRequest` and `http.HttpResponse` (`packages/smithy-client/src/smithy/client/protocol.nupp:44,49`) and the pipeline's transport is an `http.HttpTransport` (`packages/smithy-client/src/smithy/client/pipeline.nupp:190`). A Nupp record built with named arguments is the idiom for `ClientConfig.builder()`; `ClientConfig`'s landed cleanup form is the pre-cutover record's D15. `ClientPipeline` and `ClientCall` are internal, as in Smithy-Java | Smithy-Java `of` and builders | `smithy-nupp-rewrite-design-core-client` keeps the check in the types and names the case | `clienttest/staticOwnerProbe` and pipeline tests in CI: the probe asserts the pinned compiler refuses the static `of` with NUPP2131 |
| D4 `ServerProtocol` takes the operation schema and the HTTP message | There is no framework to supply a job; the guide's own departure | Smithy-Java's `Job` and service list | Operation resolution is the caller's | Server-side protocol tests |
| D5 SigV4 schemes and settings are public in client-side `smithy.sigv4`; the signers sit in internal shared `smithy.sigv4signer` | Smithy-Java keeps `SigV4Signer` and `SigV4aSigner` package-private beside the public `SigV4AuthScheme`, `SigV4aAuthScheme`, `SigV4Settings` and `SigV4aSettings` (`aws/aws-sigv4/src/main/java/software/amazon/smithy/java/aws/client/auth/scheme/sigv4/SigV4Signer.java:19`, `SigV4AuthScheme.java:40` beside it); the guide's client and server split keeps a signer shared, so an internal shared package gives the same visibility. `SigV4Settings` reads the region setting of `smithy.awsclient` and the clock setting of `smithy.client`, as Smithy-Java's extends `RegionSetting` of its AWS client core and `ClockSetting` of its client core. The signer takes an internal `SigningParameters` record, as Smithy-Java's does, which the scheme fills from the settings | Public signers; signer and scheme in one shared package | No application can call a signer directly | Signing vectors through the pipeline; the dependency check's side tests |
| D6 The BDD-trait resolver is the tree back end; the landed bytecode evaluator and `smithy.endpointcompiler` are not ported | A missing feature: Smithy-Java's released engine compiles the whole BDD to bytecode when its plugin starts (`rulesengine/src/main/java/software/amazon/smithy/java/rulesengine/RulesEngineBuilder.java:113`, called from `client/client-rulesengine/src/main/java/software/amazon/smithy/java/client/rulesengine/EndpointRulesPlugin.java:67`); C4.2 requires one front end and an IR lowered to expression trees, which the released engine lacks, and allows compiling each condition and result on first use, which the review addendum requires of this SDK's BDD-trait resolver | The bytecode resolver as the default | One internal resolver; nothing consumes bytecode, since the codegen back end works from the IR | Endpoint tests through every resolver, differential test, size budget |
| D7 `ShapeId` and the model library stay in `smithy.model`, which `smithy.schema` imports | Smithy-Java's `Schema` reuses the Smithy model's `ShapeId`; the landed code has this layout | `ShapeId` in the schema root package | Level 0 for the model library | Boundary check in `smithy.compat` |
| D8 `SdkError` stays in `smithy.client`; the shared packages carry modeled error values | `SdkError` names pipeline phases, which a server protocol never uses (a form Nupp's closed literal union needs) | `CallException` in the shared root | A server protocol writes modeled errors and framework errors only | Server protocol tests; surface check |
| D9 The auth contracts and `Context` live in shared `smithy.auth` and `smithy.schema`; the AWS auth schemes live on the client side, in `smithy.sigv4` (D5) | Shared signers must not import the client | Contracts in `smithy.client` | The landed `auth.nupp` and `context.nupp` move in `smithy-nupp-rewrite-design-contracts` and `smithy-nupp-rewrite-design-core-schema` | Side tests of the dependency check |
| D10 PR CI runs on Ubuntu 24.04 ARM64 only; macOS ARM64 runs nightly | The platform floor names no other platform | Linux and Windows | Windows is not tested | `.github/workflows/smithy-nupp.yml` and the nightly workflow |
| D11 The data stream stays in `smithy.http` beside `HttpBody`, and `smithy.schema` imports `smithy.http` | Departs from the rule that puts the data stream in the schema root package: the level 0 transport contract sends and receives bodies, so moving the type up would make `smithy.http` import `smithy.schema` | The data stream in `smithy.schema` | `smithy.schema` gains an import the landed manifest lacks; `smithy-nupp-rewrite-design-core-schema` adds it | Boundary check in `smithy.compat`; streaming tests through the pipeline |
| D12 The first release ships restJson1, awsJson1_0, awsJson1_1, awsQuery, ec2Query, rpcv2Cbor and restXml | Smithy-Java ships each of them (`aws/client/aws-client-awsquery/src/main/java/software/amazon/smithy/java/aws/client/awsquery/AwsQueryClientProtocol.java`, `Ec2QueryClientProtocol.java` in the same folder); STS, which `SC6` needs, is awsQuery only; S3 Express needs restXml | A subset | `SC2` covers every protocol named here | Modeled protocol tests per protocol |
| D13 The server protocols build at level 4, one level below the client protocols they pair with | Their own imports give level 4 (`## Levels`), and the level check fails a package placed above its imports, so the guide's rule that server protocols build in the client protocols' finish band conflicts with the import rule here; the import rule wins | Raising them to level 5 with an unused import | They land before the segment checkpoint, which their tests then cover | The level-import check; server-side protocol tests |
| D14 A response checksum validates a bounded body before any byte reaches the caller: `ResponseChecksumPolicy.validate` reads a stream body of known length up to `limitBytes`, or checks a byte body, in memory, and returns it only after the check; an unbounded or longer stream is returned unvalidated, `smithy-nupp-rewrite-design-streaming` validates a chunked one per chunk, and the whole-body case waits on `## Open decisions` | A missing feature: Smithy-Java at `98f5aad358f67ed73173e9eea55206c473e23e0a` has no response checksum validation (`git grep x-amz-checksum -- '*.java' ':!*Test*'` finds only `http/http-api/src/main/java/software/amazon/smithy/java/http/api/HeaderName.java:93-97`, `AwsChunkedDataStream` and the request-side `S3ExpressChecksumInterceptor`); `smithy-nupp-rewrite-design-http` H3.2 requires validation before delivery, and the `streaming-event-streams-checksums` contract forbids buffering an unbounded body | Spilling an unbounded body to a temporary file, which buffers it on disk | A bounded body never reaches the caller unvalidated; a read failure, short read, cancel or mismatch disposes the response and delivers nothing; validate returns which algorithm validated | `httptest/responseChecksum`; the response checksum SEP cases through `smithy-nupp-rewrite-design-core-client` |
| D15 `awsChunked` frames a byte body as Smithy-Java does, as one chunk, and also frames a stream body of known length in chunks, with any flexible checksum algorithm | A missing feature: Smithy-Java's `AwsChunkedDataStream` frames only a replayable in-memory body as one CRC32 chunk and refuses a stream (`aws/aws-sigv4/src/main/java/software/amazon/smithy/java/aws/client/auth/scheme/sigv4/AwsChunkedDataStream.java:72-74`), while AR7.2 and `SC7` need a streaming upload with a trailing checksum | Reading a stream into memory to frame it as one chunk | A byte body's bytes equal Smithy-Java's, the empty body `0\r\n\r\n0\r\nx-amz-checksum-crc32:AAAAAA==\r\n\r\n` included (`AwsChunkedDataStreamTest.java:150`); a stream is framed in bounded memory | `httptest/awsChunkedTrailer` |
| D16 The core client and the credential chain keep Smithy-Java's names with four forms Nupp needs: `ClientInterceptor` is a record of optional hooks; `modifyBeforeCall` returns a `RequestOverrideConfig?`; `FeatureId` and `FEATURE_IDS` sit in `smithy.auth`; and `ClientConfigBuilder.build` takes the transport | A form the target language needs for the same intent: a cross-module override of an interface default whose body can't suspend is refused at the pin (NUPP2118); a `ClientConfig` owns its transport (`affine`), so a hook can't return a copy as Smithy-Java's `ClientConfig.withRequestOverride` does (`ClientInterceptor.java:65`); `smithy.credentials` may not import `smithy.client` (`## Levels`), where Smithy-Java's chain imports client-core's `FeatureId`; and a builder holding an owned transport would make every plugin's builder an owner, where Smithy-Java's builder takes `transport(...)` | An interface with defaults; a copied `ClientConfig`; a second feature ID key in each package | An interceptor sets only the hooks it needs; nil from `modifyBeforeCall` keeps the settings; the chain and the client write one feature ID set | `clienttest/interfaceDefaultProbe`, `clienttest/stubOwnerProbe`, `smithy-nupp-rewrite-design-core-client` D1 to D3, `smithy-nupp-rewrite-design-credential-chain` D1 |
## Quality gates

| Tier | Commands |
| --- | --- |
| Local, before review | `sh scripts/pkg.sh <package> check`, `sh scripts/pkg.sh <package> test`, `nupp fmt --check` (the pinned compiler has no sanitizer or race detector; lints run inside `check`, and the AR12.2 lifecycle tests prove cleanup), `python3 .github/rewrite/check_level_imports.py rewrite --specs specs --root .`, `sh scripts/depcheck/run.sh` (which `smithy-nupp-rewrite-design-foundation-code` adds), the task's oracle cases, and the compiler's build cache |
| Pull request CI, Ubuntu 24.04 ARM64 | The tests of the changed packages and every package that depends on them, from the `## Levels` table; everything when `nupp.pin.json`, `scripts/` or `.github/` changes; the oracle vectors' offline manifest check when a pull request changes the vectors or the script that fetches them; build and dependency caches |
| Author checks | The `author` block of `rewrite/check.json`: `check_pr.py`, `check_rewrite_docs.py`, `check_tables.py`, the wire differential, the pull request fuzz and `check_test_strength.py`, each capped at 60 seconds with changed areas first |
| Checkpoint and `smithy-nupp-rewrite-validate-tests` | `python3 .github/rewrite/run_coherence.py rewrite <task>`: the build, the full suite, every fuzz target within 60 seconds in total through the nightly workflow with `fuzz=checkpoint`, and the latest nightly mutation result linked as it is |
| Nightly | The full suite on Ubuntu ARM64 and macOS ARM64, long fuzz runs and `sh scripts/mutation.sh`, which the foundation lands, against a mutation score bar of 70 percent killed; the workflow has a schedule and `workflow_dispatch` inputs `fuzz` and `legs`, and a macOS failure opens an issue and blocks no pull request |

| Oracle | Sources at pinned commits | Owner |
| --- | --- | --- |
| Modeled protocol tests | `smithy-lang/smithy` at `981f95a2cae567752b70749c1f04502c076a7a63`, `smithy-protocol-tests/model` and `smithy-aws-protocol-tests/model` | `smithy-nupp-rewrite-design-foundation` |
| Server-side protocol tests | The same traits' cases with `appliesTo` of `server` or absent | `smithy-nupp-rewrite-build-server-protocols` |
| Signing vectors | `awslabs/aws-c-auth` at `24bae874ee6964b56f1ccc9aac6cae220f699907`, `tests/aws-signing-test-suite/v4` and `v4a` | `smithy-nupp-rewrite-build-sigv4` |
| Endpoint tests | `endpointTests` of each service model through every resolver, and `shared/endpoints/endpoint-bdd/test-cases/s3-model/s3-optimized-bdd.json` of the SEP repository | `smithy-nupp-rewrite-design-endpoints` |
| Dynamic client cases | `DC-1`–`DC-58` of `docs/sources/program/dynamic-client.md` | `smithy-nupp-rewrite-design-dynamic-client` |
| Model validation files | `smithy-model` test resources of `smithy-lang/smithy` at the same commit, converted with `smithy ast`, run through the `ModelAssembler` the dynamic client loads with by `smithy-nupp-rewrite-build-oracle-runner` | `smithy-nupp-rewrite-design-foundation` |
| Modular credential chain suite | `shared/modular-credential-chains/tests.json` of the SEP repository at `7dcea731f5927d0bfa954cae8edc9744e20f0d82` | `smithy-nupp-rewrite-design-credential-chain` |
| SEP case sources: `shared/source-account-id-for-credential-resolution/source-accountid-for-endpoint-resolution.md § Account ID mode test cases` | The SEP repository at `7dcea731f5927d0bfa954cae8edc9744e20f0d82`, under `seps/accepted/` | `smithy-nupp-rewrite-build-aws-endpoints` |
| SEP case sources: `shared/rpcv2-cbor/decode-error-tests.json`; `shared/rpcv2-cbor/decode-success-tests.json`; `shared/xml-eol-encoding.md § Test Cases` | The SEP repository at `7dcea731f5927d0bfa954cae8edc9744e20f0d82`, under `seps/accepted/` | `smithy-nupp-rewrite-build-codecs` |
| SEP case sources: `shared/access_IMDS_via_configured_endpoint.md § Test cases`; `shared/assume-role-web-identity.md § Functional Test Scenarios`; `shared/assume-role.md § Acceptance Tests`; `shared/bedrock-token-provider.md § **Test Cases**`; `shared/credential-daemon/credential-daemon-provider-test-cases.json`; `shared/general-http-provider.md § Test Cases`; `shared/imds-client.md § Test Cases`; `shared/imds-credentials-22/imds-v22-tests.json`; `shared/login/login-provider-test-cases.json`; `shared/static-stability.md § Test Cases`; `shared/token-providers.md § SSO Token Provider Cases` | The SEP repository at `7dcea731f5927d0bfa954cae8edc9744e20f0d82`, under `seps/accepted/` | `smithy-nupp-rewrite-build-credential-sources` |
| SEP case sources: `shared/query-protocol-migration-compatibility.md § **Test Cases**`; `shared/rpcv2-cbor/protocol-selection_smithy-rpc-v2.md § Smithy protocol selection tests` | The SEP repository at `7dcea731f5927d0bfa954cae8edc9744e20f0d82`, under `seps/accepted/` | `smithy-nupp-rewrite-build-protocols` |
| SEP case sources: `shared/new-retries.md § CUBIC Testcases`; `shared/new-retries.md § End to end tests for client sending rates`; `shared/new-retries.md § Standard Mode Testcases` | The SEP repository at `7dcea731f5927d0bfa954cae8edc9744e20f0d82`, under `seps/accepted/`, run by `smithy-nupp-rewrite-build-oracle-runner` after it lands | `smithy-nupp-rewrite-build-retries` |
| SEP case sources: `shared/mrap.md § MRAP Presigned URL Tests`; `shared/s3-express.md § API Auth test cases`; `shared/s3-express.md § Presigned URL`; `shared/s3-express.md § S3 Express Auth test cases`; `shared/s3-express.md § Signing`; `shared/s3-outposts.md § Presigner` | The SEP repository at `7dcea731f5927d0bfa954cae8edc9744e20f0d82`, under `seps/accepted/` | `smithy-nupp-rewrite-build-sigv4` |
| SEP case sources: `shared/clock-skew/clock-skew-test-cases.json`; `shared/ec2-copy-encrypted-snapshot.md § Test Cases`; `shared/flexible-checksums/test-s3-customization-response-checksum-validation.json`; `shared/rds-cross-region-copy.md § Test Cases`; `shared/recursion-detection.md § Test Cases`; `shared/retry-header.md § Appendix A: Testcases`; `shared/s3-banner.md § Test Cases for WriteGetObjectResponse API call`; `shared/s3-express.md § Checksum`; `shared/s3_us-east-1_regionalization.md § Configuration flags test cases`; `shared/traceID-propagation-mc-lambda.md § Test Cases`; `shared/user-agent/user-agent-2.0.md § Test Cases`; `shared/user-agent/user-agent-2.1.md § Test Cases` | The SEP repository at `7dcea731f5927d0bfa954cae8edc9744e20f0d82`, under `seps/accepted/` | `smithy-nupp-rewrite-design-aws-shared` |
| SEP case sources: `shared/modeled_operation_host_trait.md § Appendix A: Test Cases` | The SEP repository at `7dcea731f5927d0bfa954cae8edc9744e20f0d82`, under `seps/accepted/` | `smithy-nupp-rewrite-design-bindings` |
| SEP case sources: `shared/configuration-values/configuration-precedence-tests.json`; `shared/default-configuration.md § Auto Mode Tests`; `shared/default-configuration.md § Defaults Resolution Test Cases`; `shared/default-configuration.md § Mode Configuration Resolution Test Cases`; `shared/dual-stack-dot-aws-tld.md § Test Cases`; `shared/endpoint-url-shared-config.md § Configured endpoint resolution order`; `shared/fips-endpoints.md § Shimmed Region Tests`; `shared/multi-auth-and-sigv4a.md § Test Cases`; `shared/token-providers.md § Bearer Authorization Signing Cases` | The SEP repository at `7dcea731f5927d0bfa954cae8edc9744e20f0d82`, under `seps/accepted/` | `smithy-nupp-rewrite-design-core-client` |
| SEP case sources: `shared/schema-serde/new-document-type-test-cases.json` | The SEP repository at `7dcea731f5927d0bfa954cae8edc9744e20f0d82`, under `seps/accepted/`, run by `smithy-nupp-rewrite-build-oracle-runner` after it lands | `smithy-nupp-rewrite-design-foundation` |
| SEP case sources: `shared/credential-refresh/credential-refresh-tests.json`; `shared/credential-refresh/credential-refresh.md § Concurrency`; `shared/credentials-provider-chain-search-precedence/tests.json`; `shared/env-credentials.md § Test cases`; `shared/modular-credential-chains/tests.json`; `shared/source-account-id-for-credential-resolution/accountid-source-testcases.json` | The SEP repository at `7dcea731f5927d0bfa954cae8edc9744e20f0d82`, under `seps/accepted/` | `smithy-nupp-rewrite-design-credential-chain` |
| SEP case sources: `shared/endpoints/endpoint-bdd/test-cases/s3-model/s3-optimized-bdd.json` | The SEP repository at `7dcea731f5927d0bfa954cae8edc9744e20f0d82`, under `seps/accepted/` | `smithy-nupp-rewrite-design-endpoints` |
| SEP case sources: `shared/request-compression-trait.md § Modeling Tests` | The SEP repository at `7dcea731f5927d0bfa954cae8edc9744e20f0d82`, under `seps/accepted/` | `smithy-nupp-rewrite-design-generated-clients` |
| SEP case sources: `shared/chunky-checksums/test-chunky-checksum-validation.json`; `shared/flexible-checksums/flexible-checksums.md § Testing: configuring checksum behavior`; `shared/flexible-checksums/test-request-checksum-calculation.json`; `shared/flexible-checksums/test-response-checksum-validation.json`; `shared/flexible-checksums/test-streaming-request-checksum-calculation.json`; `shared/flexible-checksums/test-user-provided-checksum.json`; `shared/request-compression-trait.md § Client Tests` | The SEP repository at `7dcea731f5927d0bfa954cae8edc9744e20f0d82`, under `seps/accepted/` | `smithy-nupp-rewrite-design-core-client`, through a client call on a recording transport |
| SEP case sources: `shared/chunky-checksums/chunky-checksums.md § Testing: validation before delivery`; `shared/streaming-operations.md § Tests` | The SEP repository at `7dcea731f5927d0bfa954cae8edc9744e20f0d82`, under `seps/accepted/` | `smithy-nupp-rewrite-design-streaming` |

Regenerate-and-compare: CI regenerates every checked-in generated file, runs the generator twice, compares the bytes and fails on a difference. Trimmed client check: `smithy-nupp-rewrite-trimmed-client` lands a pull request CI test that builds a client from a two-operation projection and fails when it carries an operation, schema or resolver of an operation outside the projection.

| Criterion | Required | Threshold | If skipped |
| --- | --- | --- | --- |
| Every coverage row due at validation passes in `tests.md` | Yes | Each row `pass` | `blocked` |
| Full suite and generated-source checks | Yes | Exit 0, no `unimplemented` stub left | `blocked` |
| Trimmed client check (C2) | Yes | Pass | `blocked` |
| Last review wave | Yes | No crash, wire or security finding | `blocked` |
| Compatibility checks | Yes | Each check in `## Compatibility policy` passes | `blocked` |
| Platform floor build and test | Yes | Pass on Ubuntu 24.04 ARM64 and macOS ARM64 at the pinned compiler | `blocked` |
| Assessment bar (`smithy-nupp-rewrite-validate-architecture`) | Yes | `bar --final` rows as the guide's rule sets | `blocked` |
| Dependency budget | Yes | Zero third-party modules in the minimum install | `blocked` |
| Performance, memory and lifecycle | Yes | Call overhead and allocations within 10 percent of the baseline recorded at the segment checkpoint, zero schemas built for unused services, zero tasks left after a cancel | `blocked` |
| Packaging | Yes | Clean install of each package, dependency tree and archive contents recorded | `blocked` |
| Nightly legs | Yes | Latest nightly run passes and mutation score at least 70 percent | `not required` for the macOS leg; `blocked` otherwise |
## Migration increments
Each landed surface changes only in its owning row's phase pull request with its `surface.json`: increment 1 moves the auth contracts and `Context` out of `smithy.client`; increment 2 splits `smithy.binding` into shared binding and `smithy.clientbinding` in `smithy-nupp-rewrite-build-protocols-binding`, after `smithy-nupp-rewrite-design-bindings` moves the codec contract from `smithy.codec` into `smithy.schema`; until then, the `smithy.binding` rules file lists its landed imports; increment 3 splits `smithy.aws`: `smithy-nupp-rewrite-design-credential-chain` moves `AwsCredentialsIdentity` out of `sigv4.nupp`, `smithy-nupp-rewrite-build-sigv4-signer` moves `SigV4Signer`, `smithy-nupp-rewrite-build-protocols-aws` moves `restjson.nupp` and drops `RestJsonClientProtocol` from `packages/smithy-aws/surface.json`, and `smithy-nupp-rewrite-build-sigv4` moves what is left of `sigv4.nupp`, the scheme and settings; until each lands, the `smithy.aws` rules file lists its landed imports; increment 4 renames the endpoint function library and retires the bytecode resolver and `smithy.endpointcompiler`; increment 5 replaces the unresolved `unimplemented` stubs. Draft pull request 102 (SigV4 at `54169779b246923957980fed4211bd54db9b2f81`, unreviewed, headers only, no S3) is revised: it is closed with its branch kept, `smithy-nupp-rewrite-build-sigv4-signer` starts from its signer and tests, and `smithy-nupp-rewrite-build-oracle-runner` starts from its `smithy-conformance` changes.
## Segment
Run by `smithy-nupp-rewrite-segment-checkpoint` once levels 0 to 4 are built. Two calls go through the one `ClientPipeline`. The fake protocol call: a test protocol on the JSON codec, an endpoint from the BDD-trait resolver for `example.slice` (`services/slice/model/slice.json`, operation `GetItem`), sent over `smithy.transport` to a local test server. The dynamic client call: `smithy.dynamic` loads `slice.json` and calls `GetItem` on an in-memory transport that returns a recorded response (`packages/smithy-http/src/smithy/http/testing/memory.nupp`). The calls reach the model library, schemas, JSON codec, HTTP binding, endpoints, auth contracts, the retry strategy, the transport and the telemetry interfaces. Oracle cases run: the JSON codec cases of the restJson1 protocol tests that `smithy-nupp-rewrite-build-codecs-json` carries and the binding cases that `smithy-nupp-rewrite-build-protocols-binding` runs on its test protocol, the endpoint tests, `DC-1`–`DC-58` and the model validation files. No criterion is stricter than the guide's.
## AWS slice
Run by `smithy-nupp-rewrite-aws-slice-checkpoint` once levels 5 and 6 are built: one real `awsJson1_0` call from the internal generated test client `services/awsslice` (operation `GetItem` of the test service `example.awsslice` in `services/awsslice/model/awsslice.json`), signed by the `SigV4AuthScheme` its configuration names, with credentials from the modular credential chain's static and environment slots, with its endpoint from the AWS endpoint functions of `smithy.awsendpoints`, sent over `smithy.transport` to a local test server with a recorded response. No live AWS call runs. The same client calls through `smithy.awsmock`: a queued output and a queued modeled error go through the `awsJson1_0` server protocol and the client parses them. Rows needed: `smithy-nupp-rewrite-design-generated-clients`, `smithy-nupp-rewrite-build-protocols`, `smithy-nupp-rewrite-build-server-protocols`, `smithy-nupp-rewrite-design-mock`, `smithy-nupp-rewrite-build-aws-mock`, `smithy-nupp-rewrite-build-sigv4`, `smithy-nupp-rewrite-build-aws-endpoints`, `smithy-nupp-rewrite-design-credential-chain`, `smithy-nupp-rewrite-build-test-services`. Oracle cases: the awsJson1_0 modeled and server-side protocol tests, the signing vectors, the AWS endpoint tests and the modular credential chain suite.
## Levels
Levels come from Nupp's own package graph. `(internal)` marks a package no application imports; the dependency check enforces it. A row whose levels span two finish bands is a `build` row.

| Package | Level | Row | Side | Imports |
| --- | --- | --- | --- | --- |
| `smithy.compat` | 0 | `smithy-nupp-rewrite-design-foundation` | shared | none |
| `smithy.http` | 0 | `smithy-nupp-rewrite-design-http` | shared | none |
| `smithy.model` | 0 | `smithy-nupp-rewrite-design-core-model` | shared | none |
| `smithy.retry` | 0 | `smithy-nupp-rewrite-design-core-schema` | shared | none |
| `smithy.telemetry` | 0 | `smithy-nupp-rewrite-design-telemetry` | shared | none |
| `smithy.schema` | 1 | `smithy-nupp-rewrite-design-core-schema` | shared | `smithy.http`, `smithy.model` |
| `smithy.transport` | 1 | `smithy-nupp-rewrite-design-http` | client | `smithy.http` |
| `smithy.auth` | 2 | `smithy-nupp-rewrite-design-contracts` | shared | `smithy.http`, `smithy.model`, `smithy.schema` |
| `smithy.binding` | 2 | `smithy-nupp-rewrite-design-bindings` | shared | `smithy.http`, `smithy.model`, `smithy.schema` |
| `smithy.codec` | 2 | `smithy-nupp-rewrite-build-codecs` | shared | `smithy.model`, `smithy.schema` |
| `smithy.codegen` (internal) | 2 | `smithy-nupp-rewrite-design-codegen` | shared | `smithy.model`, `smithy.schema` |
| `smithy.conformance` | 2 | `smithy-nupp-rewrite-design-foundation` | shared | `smithy.http`, `smithy.model`, `smithy.schema` |
| `smithy.endpoints` | 2 | `smithy-nupp-rewrite-design-endpoints` | shared | `smithy.http`, `smithy.model`, `smithy.schema` |
| `smithy.jmespath` (internal) | 2 | `smithy-nupp-rewrite-build-jmespath` | shared | `smithy.schema` |
| `smithy.serverprotocol` | 2 | `smithy-nupp-rewrite-design-server-protocol` | server | `smithy.http`, `smithy.model`, `smithy.schema` |
| `smithy.awsendpoints` | 3 | `smithy-nupp-rewrite-build-aws-endpoints` | shared | `smithy.endpoints`, `smithy.schema` |
| `smithy.cbor` | 3 | `smithy-nupp-rewrite-build-codecs` | shared | `smithy.codec`, `smithy.schema` |
| `smithy.client` | 3 | `smithy-nupp-rewrite-design-core-client` | client | `smithy.auth`, `smithy.endpoints`, `smithy.http`, `smithy.model`, `smithy.retry`, `smithy.schema`, `smithy.telemetry` |
| `smithy.credentials` | 3 | `smithy-nupp-rewrite-design-credential-chain` | shared | `smithy.auth`, `smithy.http`, `smithy.retry`, `smithy.schema` |
| `smithy.eventstream` | 3 | `smithy-nupp-rewrite-design-streaming` | shared | `smithy.codec`, `smithy.http`, `smithy.schema` |
| `smithy.serverbase` (internal) | 3 | `smithy-nupp-rewrite-build-server-protocols` | server | `smithy.binding`, `smithy.codec`, `smithy.http`, `smithy.model`, `smithy.schema`, `smithy.serverprotocol` |
| `smithy.xml` | 3 | `smithy-nupp-rewrite-build-codecs` | shared | `smithy.codec`, `smithy.schema` |
| `smithy.aws` | 4 | `smithy-nupp-rewrite-design-aws-shared` | shared | `smithy.auth`, `smithy.credentials`, `smithy.endpoints`, `smithy.http`, `smithy.retry`, `smithy.schema` |
| `smithy.awsserver` (internal) | 4 | `smithy-nupp-rewrite-build-server-protocols` | server | `smithy.codec`, `smithy.eventstream`, `smithy.http`, `smithy.schema`, `smithy.serverbase` (internal), `smithy.serverprotocol`, `smithy.xml` |
| `smithy.clientbinding` | 4 | `smithy-nupp-rewrite-build-protocols` | client | `smithy.binding`, `smithy.client`, `smithy.codec`, `smithy.http`, `smithy.schema` |
| `smithy.clientgen` (internal) | 4 | `smithy-nupp-rewrite-design-generated-clients` | client | `smithy.client`, `smithy.codegen` (internal), `smithy.endpoints`, `smithy.schema` |
| `smithy.dynamic` | 4 | `smithy-nupp-rewrite-design-dynamic-client` | client | `smithy.auth`, `smithy.client`, `smithy.codec`, `smithy.endpoints`, `smithy.http`, `smithy.model`, `smithy.schema` |
| `smithy.mock` | 4 | `smithy-nupp-rewrite-design-mock` | mock | `smithy.client`, `smithy.http`, `smithy.model`, `smithy.schema`, `smithy.serverprotocol` |
| `smithy.serverprotocols` (internal) | 4 | `smithy-nupp-rewrite-build-server-protocols` | server | `smithy.cbor`, `smithy.codec`, `smithy.http`, `smithy.schema`, `smithy.serverbase` (internal), `smithy.serverprotocol` |
| `smithy.sigv4signer` (internal) | 4 | `smithy-nupp-rewrite-build-sigv4` | shared | `smithy.auth`, `smithy.credentials`, `smithy.http`, `smithy.schema` |
| `smithy.waiter` | 4 | `smithy-nupp-rewrite-build-pagination-waiters` | client | `smithy.client`, `smithy.jmespath` (internal), `smithy.schema` |
| `smithy.awsclient` | 5 | `smithy-nupp-rewrite-build-protocols` | client | `smithy.auth`, `smithy.aws`, `smithy.awsendpoints`, `smithy.client`, `smithy.clientbinding`, `smithy.codec`, `smithy.credentials`, `smithy.endpoints`, `smithy.eventstream`, `smithy.http`, `smithy.schema`, `smithy.xml` |
| `smithy.awsmock` | 5 | `smithy-nupp-rewrite-build-aws-mock` | mock | `smithy.awsserver` (internal), `smithy.mock`, `smithy.serverprotocol`, `smithy.serverprotocols` (internal) |
| `smithy.rpcv2` | 5 | `smithy-nupp-rewrite-build-protocols` | client | `smithy.cbor`, `smithy.client`, `smithy.clientbinding`, `smithy.codec`, `smithy.eventstream`, `smithy.http`, `smithy.schema` |
| `services/awsslice` (internal) | 6 | `smithy-nupp-rewrite-build-test-services` | client | `smithy.awsclient`, `smithy.client`, `smithy.codec`, `smithy.endpoints`, `smithy.http`, `smithy.schema` |
| `services/slice` (internal) | 6 | `smithy-nupp-rewrite-build-test-services` | client | `smithy.awsclient`, `smithy.client`, `smithy.clientbinding`, `smithy.codec`, `smithy.endpoints`, `smithy.http`, `smithy.schema` |
| `smithy.sigv4` | 6 | `smithy-nupp-rewrite-build-sigv4` | client | `smithy.auth`, `smithy.awsclient`, `smithy.client`, `smithy.credentials`, `smithy.http`, `smithy.schema`, `smithy.sigv4signer` (internal) |
| `smithy.awscreds` | 7 | `smithy-nupp-rewrite-build-credential-sources` | client | `smithy.auth`, `smithy.aws`, `smithy.awsclient`, `smithy.client`, `smithy.credentials`, `smithy.dynamic`, `smithy.http`, `smithy.sigv4`, `smithy.transport` |
| `smithy.s3express` | 7 | `smithy-nupp-rewrite-build-sigv4` | client | `smithy.auth`, `smithy.aws`, `smithy.awsclient`, `smithy.client`, `smithy.dynamic`, `smithy.sigv4` |
## Interfaces
| Interface | Package | Level | Row whose stubs land it |
| --- | --- | --- | --- |
| `Client`, `ClientConfig`, `ClientPlugin`, `ClientInterceptor`, `ClientProtocol`, `ClientTransport`, `ProtocolRegistry` | `smithy.client` | 3 | `smithy-nupp-rewrite-design-core-client` |
| `InternalLogger` | `smithy.telemetry` | 0 | `smithy-nupp-rewrite-design-telemetry` |
| `CodeGenerationContext`, `SymbolProvider` | `smithy.codegen` | 2 | `smithy-nupp-rewrite-design-codegen` |
| `EndpointResolver`, `EndpointResolverParams` | `smithy.endpoints` | 2 | `smithy-nupp-rewrite-design-endpoints` |
| `ServerProtocol` | `smithy.serverprotocol` | 2 | `smithy-nupp-rewrite-design-server-protocol` |
| `Identity`, `IdentityResolver`, `Signer`, `AuthScheme`, `AuthSchemeResolver` | `smithy.auth` | 2 | `smithy-nupp-rewrite-design-contracts` |
| `RetryStrategy`, `RetryToken` in `smithy.retry`; `ShapeSerializer`, `ShapeDeserializer`, `Codec`, `Schema`, `SchemaExtensionKey`, `Context` in `smithy.schema` | `smithy.retry`, `smithy.schema` | 0, 1 | `smithy-nupp-rewrite-design-core-schema` |
| `HttpBinding`, `RequestSerializer`, `ResponseDeserializer`, and the member route and operation binding extensions of `HttpBindingSchemaExtensions` | `smithy.binding` | 2 | `smithy-nupp-rewrite-design-bindings` |
| `HttpTransport`, `TransportOptions`, `TransferState`, `HttpBody` | `smithy.http` | 0 | `smithy-nupp-rewrite-design-http` |
| `IdentityChain`, `ChainIdentityProvider`, `StandardProvider`, `AwsCredentialsIdentity` | `smithy.credentials` | 3 | `smithy-nupp-rewrite-design-credential-chain` |
## One-way doors
Each public package, with the row whose task opens it through its `- Door: one-way:` bullet. Every other package is internal.

| Public package | Opened by |
| --- | --- |
| `smithy.model`, `smithy.http`, `smithy.transport`, `smithy.schema`, `smithy.retry`, `smithy.telemetry` | The tasks `smithy-nupp-rewrite-design-core-model`, `-design-http`, `-design-core-schema`, `-design-telemetry` |
| `smithy.compat`, `smithy.conformance` | `-design-foundation-code`, `-build-oracle-runner` |
| `smithy.auth`, `smithy.endpoints`, `smithy.binding`, `smithy.serverprotocol` (the server side's one door) | `-design-contracts`, `-design-endpoints`, `-design-bindings`, `-design-server-protocol` |
| `smithy.codec`, `smithy.cbor`, `smithy.xml`, `smithy.eventstream` | `-build-codecs-json`, `-build-codecs-cbor-xml`, `-design-streaming` |
| `smithy.client`, `smithy.credentials`, `smithy.aws`, `smithy.dynamic`, `smithy.mock` | `-design-core-client`, `-design-credential-chain`, `-design-aws-shared`, `-design-dynamic-client`, `-design-mock` |
| `smithy.awsendpoints`, `smithy.waiter`, `smithy.clientbinding`, `smithy.rpcv2`, `smithy.awsclient`, `smithy.awsmock` (the one function that hands the mock its server protocols) | `-build-aws-endpoints`, `-build-pagination-waiters`, `-build-protocols-binding`, `-build-protocols-rpcv2`, `-build-protocols-aws`, `-build-aws-mock` |
| `smithy.sigv4`, `smithy.s3express`, `smithy.awscreds` | `-build-sigv4`, `-build-sigv4-s3express`, `-build-credential-sources` |
| The `scripts/codegen.sh` command and its manifest format | `-design-generated-clients` |
| `RequestCompressionPolicy` in `smithy.http`, public though Smithy-Java keeps it inside its internal `RequestCompressionPlugin` interceptor, because `smithy.client`'s plugin calls it across packages; `ServerProtocol.serializeOutput` in `smithy.serverprotocol`, public though Smithy-Java's is protected, because a server protocol outside the package implements it | `-design-http`, `-design-server-protocol` |
| Wire behavior: selection of the seven shipped protocols by shape ID; the `0.y` runtime line and the range rule for generated clients | `-build-protocols-aws`, `-build-protocols-rpcv2`, `## Compatibility policy` |
## Cross-layer needs
| Need | From | Carried by | Level |
| --- | --- | --- | --- |
| Streaming members, event stream members and HTTP binding traits on schemas | `smithy.eventstream`, `smithy.binding` | `smithy.schema` | 1 |
| Typed `Context` and auth, endpoint and retry properties the pipeline passes | `smithy.client` | `smithy.schema`, `smithy.auth` | 1, 2 |
| Generated-code hooks: schema emission, symbol resolution, writer integration points | `smithy.clientgen` | `smithy.codegen` | 2 |
| HTTP binding extensions and routes for the server direction | `smithy.serverbase` | `smithy.binding` | 2 |
| Region setting, clock setting and endpoint auth scheme properties the SigV4 settings read | `smithy.sigv4` | `smithy.awsclient`, `smithy.client`, `smithy.endpoints` | 5, 3, 2 |
## Component specs
With no legacy SDK every verdict is `rewrite`; the evidence cell names the landed package the row audits. Paths are Smithy-Java at the pinned commit.

| Spec | Kind | Level | Verdict | Evidence | Areas | Requirements | Reads |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `smithy-nupp-rewrite-design-foundation` | design | 0-2 | rewrite | No legacy SDK; audits `packages/smithy-compat`, `packages/smithy-conformance` | `testing-conformance`: the oracle runner, pass lists and dependency check | AR11 | `## Quality gates`; `protocol-test-harness/src/main/java/software/amazon/smithy/java/protocoltests/harness/ProtocolTestExtension.java` |
| `smithy-nupp-rewrite-design-core-model` | design | 0 | rewrite | No legacy SDK; audits `packages/smithy-model` | `model-ingestion` | AR1 | `## Runtime schemas`; the guide's `docs/rewrite/references/SMITHY_JAVA.md` "Smithy Model Library" for `Node`, `KnowledgeIndex` and the other Smithy model names; `dynamic-schemas/src/main/java/software/amazon/smithy/java/dynamicschemas/SchemaConverter.java` |
| `smithy-nupp-rewrite-design-core-schema` | design | 0-1 | rewrite | No legacy SDK; audits `packages/smithy-schema` | `runtime-schemas`, `runtime-values` | AR1, AR7 | `core/src/main/java/software/amazon/smithy/java/core/schema/Schema.java`, `core/src/main/java/software/amazon/smithy/java/core/schema/TraitKey.java`, `core/src/main/java/software/amazon/smithy/java/core/serde/ShapeSerializer.java`, `core/src/main/java/software/amazon/smithy/java/core/serde/document/Document.java`, `context/src/main/java/software/amazon/smithy/java/context/Context.java`, `retries-api/src/main/java/software/amazon/smithy/java/retries/api/RetryStrategy.java` |
| `smithy-nupp-rewrite-design-telemetry` | design | 0 | rewrite | No legacy SDK; none landed | `telemetry` | AR12 | `logging/src/main/java/software/amazon/smithy/java/logging/InternalLogger.java`, `client/client-metrics-otel/src/main/java/software/amazon/smithy/java/client/metrics/otel/OperationMetricsInterceptor.java` |
| `smithy-nupp-rewrite-design-http` | design | 0-1 | rewrite | No legacy SDK; audits `packages/smithy-http`, `packages/smithy-transport` | `http-message-primitives`, `http-transport`, and checksums with `aws-chunked` in `streaming-event-streams-checksums` | AR7, AR12 | `http/http-api/src/main/java/software/amazon/smithy/java/http/api/HttpRequest.java`, `http/http-api/src/main/java/software/amazon/smithy/java/http/api/HttpResponse.java`, `http/http-api/src/main/java/software/amazon/smithy/java/http/api/HttpHeaders.java`, `client/client-http/src/main/java/software/amazon/smithy/java/client/http/JavaHttpClientTransport.java` |
| `smithy-nupp-rewrite-build-retries` | build | 0 | rewrite | No legacy SDK | `retries-timeouts` | AR7 | `retries/src/main/java/software/amazon/smithy/java/retries/StandardRetryStrategy.java` |
| `smithy-nupp-rewrite-design-contracts` | design | 2 | rewrite | No legacy SDK; audits `packages/smithy-client/src/smithy/client/auth.nupp` | `auth-signing`: scheme options, the identity, resolver and signer contracts and per-attempt signing | AR3, AR6 | `auth-api/src/main/java/software/amazon/smithy/java/auth/api/identity/IdentityResolver.java`, `client/client-auth-api/src/main/java/software/amazon/smithy/java/client/core/auth/scheme/AuthScheme.java`, `client/client-auth-api/src/main/java/software/amazon/smithy/java/client/core/auth/scheme/AuthSchemeResolver.java`, `auth-api/src/main/java/software/amazon/smithy/java/auth/api/Signer.java`, `auth-api/src/main/java/software/amazon/smithy/java/auth/api/identity/Identity.java` |
| `smithy-nupp-rewrite-design-endpoints` | design | 2 | rewrite | No legacy SDK; audits `packages/smithy-endpoints` | `endpoint-resolution`: the front end, the BDD-trait resolver, the function library and the generated resolver contract | AR5 | `## Endpoint resolution`; `endpoints/src/main/java/software/amazon/smithy/java/endpoints/EndpointResolver.java`, `endpoints/src/main/java/software/amazon/smithy/java/endpoints/EndpointResolverParams.java`, `endpoints/src/main/java/software/amazon/smithy/java/endpoints/Endpoint.java`; Smithy at `981f95a2cae567752b70749c1f04502c076a7a63`: `smithy-rules-engine/src/main/java/software/amazon/smithy/rulesengine/language/evaluation/RuleEvaluator.java`, `smithy-rules-engine/src/main/java/software/amazon/smithy/rulesengine/logic/bdd/Bdd.java`; Smithy-Java `rulesengine/src/main/java/software/amazon/smithy/java/rulesengine/Bytecode.java`, `rulesengine/src/main/java/software/amazon/smithy/java/rulesengine/BytecodeCompiler.java`, `rulesengine/src/main/java/software/amazon/smithy/java/rulesengine/BytecodeEvaluator.java`, `rulesengine/src/main/java/software/amazon/smithy/java/rulesengine/RulesEngineBuilder.java`, `rulesengine/src/main/java/software/amazon/smithy/java/rulesengine/RulesFunction.java`, `client/client-rulesengine/src/main/java/software/amazon/smithy/java/client/rulesengine/EndpointRulesPlugin.java` |
| `smithy-nupp-rewrite-build-codecs` | build | 2-3 | rewrite | No legacy SDK; audits `packages/smithy-codec` | `codec-primitives` | AR4 | `codecs/json-codec/src/main/java/software/amazon/smithy/java/json/JsonCodec.java`, `codecs/cbor-codec/src/main/java/software/amazon/smithy/java/cbor/Rpcv2CborCodec.java`, `codecs/xml-codec/src/main/java/software/amazon/smithy/java/xml/XmlCodec.java`, `core/src/main/java/software/amazon/smithy/java/core/serde/Codec.java` |
| `smithy-nupp-rewrite-build-jmespath` | build | 2 | rewrite | No legacy SDK | `waiters`: the JMESPath evaluator | AR9 | `jmespath/src/main/java/software/amazon/smithy/java/jmespath/JmesPathQueries.java` |
| `smithy-nupp-rewrite-design-server-protocol` | design | 2 | rewrite | No legacy SDK | `protocol-implementations`: the server-protocol contract | AR10 | `server/server-core/src/main/java/software/amazon/smithy/java/server/core/ServerProtocol.java` |
| `smithy-nupp-rewrite-design-codegen` | design | 2 | rewrite | No legacy SDK; audits `packages/smithy-codegen` | `codegen-orchestration`, `symbol-type-dependency-resolution`, `generated-models-errors` | AR2, AR9 | `codegen/codegen-core/src/main/java/software/amazon/smithy/java/codegen/JavaSymbolProvider.java`, `codegen/codegen-core/src/main/java/software/amazon/smithy/java/codegen/CodeGenerationContext.java` |
| `smithy-nupp-rewrite-design-streaming` | design | 3 | rewrite | No legacy SDK; audits `packages/smithy-http/src/smithy/http/eventstream.nupp` | `streaming-event-streams-checksums`: data streams and event streams | AR7 | `core/src/main/java/software/amazon/smithy/java/core/serde/event/EventStream.java`, `core/src/main/java/software/amazon/smithy/java/core/serde/event/EventEncoder.java`, `core/src/main/java/software/amazon/smithy/java/core/serde/event/EventDecoder.java`, `core/src/main/java/software/amazon/smithy/java/core/serde/event/Frame.java`, `aws/aws-event-streams/src/main/java/software/amazon/smithy/java/aws/events/AwsFrameEncoder.java`, `aws/aws-event-streams/src/main/java/software/amazon/smithy/java/aws/events/AwsFrameDecoder.java` |
| `smithy-nupp-rewrite-design-core-client` | design | 3 | rewrite | No legacy SDK; audits `packages/smithy-client` | `client-configuration`, `client-execution-pipeline`, `error-handling` | AR3, AR12 | `client/client-core/src/main/java/software/amazon/smithy/java/client/core/ClientPipeline.java`, `client/client-core/src/main/java/software/amazon/smithy/java/client/core/ClientConfig.java`, `client/client-core/src/main/java/software/amazon/smithy/java/client/core/ClientProtocol.java`, `client/client-core/src/main/java/software/amazon/smithy/java/client/core/ClientPlugin.java`, `client/client-core/src/main/java/software/amazon/smithy/java/client/core/interceptors/ClientInterceptor.java`, `client/client-core/src/main/java/software/amazon/smithy/java/client/core/Client.java`, `client/client-core/src/main/java/software/amazon/smithy/java/client/core/ClientTransport.java`, `client/client-http/src/main/java/software/amazon/smithy/java/client/http/HttpClientProtocol.java`, `client/client-rulesengine/src/main/java/software/amazon/smithy/java/client/rulesengine/EndpointRulesPlugin.java` |
| `smithy-nupp-rewrite-note-async` | note | 3 | rewrite | No legacy SDK | `async-concurrency` | AR3 | `client/client-core/src/main/java/software/amazon/smithy/java/client/core/ClientTransport.java` |
| `smithy-nupp-rewrite-design-credential-chain` | design | 3 | rewrite | No legacy SDK | `identity-credentials`: the chain, its slots and caching, the static, environment and process sources and the identity type | AR6 | `aws/aws-credential-chain/src/main/java/software/amazon/smithy/java/aws/credentials/chain/IdentityChain.java`, `aws/aws-credential-chain/src/main/java/software/amazon/smithy/java/aws/credentials/chain/ChainIdentityProvider.java`, `aws/aws-auth-api/src/main/java/software/amazon/smithy/java/aws/auth/api/identity/AwsCredentialsIdentity.java`, `aws/aws-credential-chain/src/main/java/software/amazon/smithy/java/aws/credentials/chain/StandardProvider.java`, `aws/aws-credential-chain/src/main/java/software/amazon/smithy/java/aws/credentials/chain/config/CredentialProcessHandler.java`; the credential chain suite |
| `smithy-nupp-rewrite-build-aws-endpoints` | build | 3 | rewrite | No legacy SDK | `endpoint-resolution`: the AWS functions, partitions and built-ins | AR6 | `aws/client/aws-client-rulesengine/src/main/java/software/amazon/smithy/java/aws/client/rulesengine/AwsRulesExtension.java`, `aws/client/aws-client-rulesengine/src/main/java/software/amazon/smithy/java/aws/client/rulesengine/AwsRulesFunction.java` |
| `smithy-nupp-rewrite-design-bindings` | design | 2 | rewrite | No legacy SDK; audits `packages/smithy-binding` | `http-bindings-schema-extensions` | AR4 | `http/http-binding/src/main/java/software/amazon/smithy/java/http/binding/HttpBinding.java`, `http/http-binding/src/main/java/software/amazon/smithy/java/http/binding/RequestSerializer.java`, `http/http-binding/src/main/java/software/amazon/smithy/java/http/binding/ResponseDeserializer.java`, `http/http-binding/src/main/java/software/amazon/smithy/java/http/binding/HttpBindingSchemaExtensions.java` |
| `smithy-nupp-rewrite-design-aws-shared` | design | 4 | rewrite | No legacy SDK; audits `packages/smithy-aws` | `aws-shared-behavior`, `service-customizations` | AR6 | `aws/client/aws-client-core/src/main/java/software/amazon/smithy/java/aws/client/core/settings/RegionSetting.java`, `aws/aws-config/src/main/java/software/amazon/smithy/java/aws/config/AwsProfileFile.java` |
| `smithy-nupp-rewrite-design-dynamic-client` | design | 4 | rewrite | No legacy SDK; audits `packages/smithy-dynamic` | `dynamic-clients` | AR8 | `client/dynamic-client/src/main/java/software/amazon/smithy/java/dynamicclient/DynamicClient.java`, `client/dynamic-client/src/main/java/software/amazon/smithy/java/dynamicclient/DynamicOperation.java` |
| `smithy-nupp-rewrite-design-generated-clients` | design | 4 | rewrite | No legacy SDK | `generated-service-clients`: the client generator and its command | AR9 | `codegen/codegen-plugin/src/main/java/software/amazon/smithy/java/codegen/client/generators/ClientInterfaceGenerator.java` |
| `smithy-nupp-rewrite-design-mock` | design | 4 | rewrite | No legacy SDK | `testing-conformance`: the mock plugin | AR10 | `client/client-mock-plugin/src/main/java/software/amazon/smithy/java/client/http/mock/MockPlugin.java` |
| `smithy-nupp-rewrite-build-pagination-waiters` | build | 4 | rewrite | No legacy SDK | `pagination`, `waiters`: paginators, and waiters with their acceptors | AR9 | `client/client-waiters/src/main/java/software/amazon/smithy/java/client/waiters/Waiter.java`, `client/client-core/src/main/java/software/amazon/smithy/java/client/core/pagination/Paginator.java` |
| `smithy-nupp-rewrite-build-sigv4` | build | 4-7 | rewrite | No legacy SDK; audits `packages/smithy-aws/src/smithy/aws/sigv4.nupp` and draft pull request 102 at `54169779b246923957980fed4211bd54db9b2f81` | `auth-signing`: the SigV4, SigV4a and S3 Express signers, schemes and settings | AR6 | `aws/aws-sigv4/src/main/java/software/amazon/smithy/java/aws/client/auth/scheme/sigv4/SigV4Signer.java`, `aws/aws-sigv4/src/main/java/software/amazon/smithy/java/aws/client/auth/scheme/sigv4/SigV4AuthScheme.java`, `aws/aws-sigv4/src/main/java/software/amazon/smithy/java/aws/client/auth/scheme/sigv4/SigV4Settings.java`, `aws/aws-sigv4/src/main/java/software/amazon/smithy/java/aws/client/auth/scheme/sigv4/SigV4aAuthScheme.java`, `aws/aws-sigv4/src/main/java/software/amazon/smithy/java/aws/client/auth/scheme/sigv4/SigningParameters.java`, `aws/aws-sigv4/src/main/java/software/amazon/smithy/java/aws/client/auth/scheme/sigv4/SigV4aSettings.java`, `aws/aws-sigv4-s3express/src/main/java/software/amazon/smithy/java/aws/client/auth/scheme/s3express/S3ExpressPlugin.java`, `aws/aws-sigv4-s3express/src/main/java/software/amazon/smithy/java/aws/client/auth/scheme/s3express/S3ExpressSigner.java`; the signing vectors |
| `smithy-nupp-rewrite-build-server-protocols` | build | 3-4 | rewrite | No legacy SDK | `protocol-implementations`: the server protocols and their internal base | AR10 | `server/server-rpcv2/src/main/java/software/amazon/smithy/java/server/rpcv2/AbstractRpcV2ServerProtocol.java`, `aws/server/aws-server-restjson/src/main/java/software/amazon/smithy/java/aws/server/restjson/AwsRestJson1Protocol.java`; for the server protocols Smithy-Java lacks, the client protocol of each; the server-side protocol tests |
| `smithy-nupp-rewrite-build-protocols` | build | 4-5 | rewrite | No legacy SDK; audits `packages/smithy-aws/src/smithy/aws/restjson.nupp` | `protocol-implementations`: the client protocols and the HTTP binding client protocol base | AR4 | `aws/client/aws-client-awsjson/src/main/java/software/amazon/smithy/java/aws/client/awsjson/AwsJsonProtocol.java`, `aws/client/aws-client-awsjson/src/main/java/software/amazon/smithy/java/aws/client/awsjson/AwsJson1Protocol.java`, `aws/client/aws-client-awsjson/src/main/java/software/amazon/smithy/java/aws/client/awsjson/AwsJson11Protocol.java`, `aws/client/aws-client-awsquery/src/main/java/software/amazon/smithy/java/aws/client/awsquery/QueryFormSerializer.java`, `client/client-rpcv2-cbor/src/main/java/software/amazon/smithy/java/client/rpcv2/RpcV2CborProtocol.java`, `client/client-rpcv2/src/main/java/software/amazon/smithy/java/client/rpcv2/AbstractRpcV2ClientProtocol.java`, `aws/client/aws-client-awsquery/src/main/java/software/amazon/smithy/java/aws/client/awsquery/AwsQueryClientProtocol.java`, `aws/client/aws-client-awsquery/src/main/java/software/amazon/smithy/java/aws/client/awsquery/Ec2QueryClientProtocol.java`, `aws/client/aws-client-restjson/src/main/java/software/amazon/smithy/java/aws/client/restjson/RestJsonClientProtocol.java`, `aws/client/aws-client-restxml/src/main/java/software/amazon/smithy/java/aws/client/restxml/RestXmlClientProtocol.java`, `client/client-http-binding/src/main/java/software/amazon/smithy/java/client/http/binding/HttpBindingClientProtocol.java` |
| `smithy-nupp-rewrite-build-aws-mock` | build | 5 | rewrite | No legacy SDK | `testing-conformance`: the AWS server protocols' hand-off to the mock | AR10 | `client/client-mock-plugin/src/main/java/software/amazon/smithy/java/client/http/mock/MockPlugin.java` |
| `smithy-nupp-rewrite-build-test-services` | build | 6 | rewrite | No legacy SDK; audits `services/slice` | `generated-service-clients`: the generated test clients | AR9 | `codegen/codegen-plugin/src/main/java/software/amazon/smithy/java/codegen/DirectedJavaCodegen.java` |
| `smithy-nupp-rewrite-build-credential-sources` | build | 7 | rewrite | No legacy SDK | `identity-credentials`: the IMDS, STS, container, SSO and login sources | AR6 | `aws/aws-credentials-imds/src/main/java/software/amazon/smithy/java/aws/credentials/imds/ImdsCredentialProvider.java`, `aws/aws-credentials-sts/src/main/java/software/amazon/smithy/java/aws/credentials/sts/StsClientFactory.java`, `aws/aws-credentials-sts/src/main/java/software/amazon/smithy/java/aws/credentials/sts/StsAssumeRoleResolver.java`, `aws/aws-credentials-sts/src/main/java/software/amazon/smithy/java/aws/credentials/sts/ProfileAssumeRoleProvider.java`, `aws/aws-credentials-sts/src/main/java/software/amazon/smithy/java/aws/credentials/sts/ProfileWebIdentityProvider.java`, `aws/aws-credentials-sts/src/main/java/software/amazon/smithy/java/aws/credentials/sts/EnvWebIdentityProvider.java`, `aws/aws-credential-chain/src/main/java/software/amazon/smithy/java/aws/credentials/chain/StandardProvider.java` |
| `smithy-nupp-rewrite-validate-packaging` | validate | - | | | `packaging-distribution` | AR12 | `## Repositories and packages`, `## Quality gates` |
| `smithy-nupp-rewrite-validate-compatibility` | validate | - | | | `compatibility-migration` | AR12 | `## Compatibility policy` |
### Coverage record
| Obligation | Owner | Acceptance | Tasks | Tests |
| --- | --- | --- | --- | --- |
| `SC1` | `smithy-nupp-rewrite-design-dynamic-client` | A dynamic client loads a model and calls an operation through `ClientPipeline.execute`, meeting `DC-1`–`DC-58` | `smithy-nupp-rewrite-design-dynamic-client` | `dynamictest/dcCases`, `dynamictest/segmentCall` |
| `SC2` | `smithy-nupp-rewrite-design-generated-clients` | A generated client of each shipped protocol calls an operation, with paginators, waiters and a trimmed client, through the one pipeline | `smithy-nupp-rewrite-design-generated-clients`, `smithy-nupp-rewrite-build-test-services`, `smithy-nupp-rewrite-trimmed-client`, `smithy-nupp-rewrite-build-pagination-waiters` | `clientgentest/generatedCall`, `clientgentest/trimmedClient`, `waitertest/paginateWait` |
| `SC3` | `smithy-nupp-rewrite-design-streaming` | A generated client sends and receives an event stream with its initial request and response through the one pipeline | `smithy-nupp-rewrite-design-streaming`, `smithy-nupp-rewrite-build-test-services` | `eventstreamtest/pipelineRoundTrip`, `streamingtest/dataStreamRoundTrip` |
| `SC4` | `smithy-nupp-rewrite-design-mock` | A generated client's queued output and modeled error come back through the server protocol and the client's protocol | `smithy-nupp-rewrite-design-mock`, `smithy-nupp-rewrite-build-aws-mock` | `mocktest/queuedOutput`, `mocktest/queuedModeledError` |
| `SC5` | `smithy-nupp-rewrite-build-sigv4` | A signed call passes the SigV4, SigV4a and S3 Express vectors, with the AWS endpoint functions in the one function library | `smithy-nupp-rewrite-build-sigv4`, `smithy-nupp-rewrite-build-sigv4-s3express`, `smithy-nupp-rewrite-build-aws-endpoints` | `sigv4test/vectors`, `s3expresstest/session`, `awsendpointstest/endpointTests` |
| `SC6` | `smithy-nupp-rewrite-design-credential-chain` | A client resolves credentials through the modular chain, with each source of the sources row loaded in a slot | `smithy-nupp-rewrite-design-credential-chain`, `smithy-nupp-rewrite-build-credential-sources` | `credentialstest/chainSuite`, `awscredstest/sourceCases` |
| `SC7` | `smithy-nupp-rewrite-design-http` | A streaming upload carries `aws-chunked` framing and a trailing checksum, and a response checksum validates before delivery: a bounded body in `smithy-nupp-rewrite-design-http`, an unbounded or streaming body in `smithy-nupp-rewrite-design-streaming` (D14) | `smithy-nupp-rewrite-design-http`, `smithy-nupp-rewrite-design-streaming` | `httptest/awsChunkedTrailer`, `httptest/responseChecksum`, `streamingtest/responseChecksumBeforeDelivery` |
| `SC8` | `smithy-nupp-rewrite-design-aws-shared` | Retry mode, max attempts, FIPS, dual-stack, account ID mode, auth scheme preference and clock skew resolve by one precedence | `smithy-nupp-rewrite-design-aws-shared`, `smithy-nupp-rewrite-design-core-client` | `awstest/settingsPrecedence`, `clienttest/precedenceCases` |
| `A1` | `smithy-nupp-rewrite-design-core-model` | The assembler reads a model and the converter emits schemas, with no second loader | `smithy-nupp-rewrite-build-oracle-runner` | `conformancetest/modelValidationFiles` |
| `A2` | `smithy-nupp-rewrite-design-foundation` | The dependency check fails an import the `## Levels` table does not name and each side pair | `smithy-nupp-rewrite-design-foundation-code` | `depchecktest/sidePairs` |
| `A3` | `smithy-nupp-rewrite-design-core-client` | A dynamic call and a generated call run the same `ClientPipeline.execute` with equal results | `smithy-nupp-rewrite-design-core-client`, `smithy-nupp-rewrite-design-dynamic-client` | `clienttest/parity` |
| `A4` | `smithy-nupp-rewrite-design-core-schema` | Loaded and generated schemas have equal identity and extensions | `smithy-nupp-rewrite-design-core-schema` | `convertertest/loadedGeneratedParity` |
| `A5` | `smithy-nupp-rewrite-design-core-client` | A plugin changes behavior through registered contracts and a client without it is unchanged | `smithy-nupp-rewrite-design-core-client` | `clienttest/pluginIsolation` |
| `A6` | `smithy-nupp-rewrite-design-core-client` | Each attempt resolves endpoint, identity and signature for the request it sends, and completion runs once | `smithy-nupp-rewrite-design-core-client`, `smithy-nupp-rewrite-design-contracts` | `clienttest/attemptState`, `clienttest/completionOnce` |
| `A7` | `smithy-nupp-rewrite-design-bindings` | Protocols are chosen at run time by shape ID and an unknown one fails at client creation | `smithy-nupp-rewrite-design-bindings`, `smithy-nupp-rewrite-build-protocols-aws` | `bindingtest/selection` |
| `A8` | `smithy-nupp-rewrite-design-http` | A transport call is cancelled during head, upload and body and releases its capacity | `smithy-nupp-rewrite-design-http` | `transporttest/cancelAtEachStage` |
| `A9` | `smithy-nupp-rewrite-design-core-schema` | A document keeps every Smithy data model value | `smithy-nupp-rewrite-design-core-schema` | `documentroundtriptest/everyValue` |
| `A10` | `smithy-nupp-rewrite-design-codegen` | A generated type adds access and no behavior, and regeneration is byte identical | `smithy-nupp-rewrite-design-codegen`, `smithy-nupp-rewrite-design-codegen-code` | `codegentest/regenerate` |
| `A11` | `smithy-nupp-rewrite-design-foundation` | The minimum install imports no generator and zero third-party modules | `smithy-nupp-rewrite-design-foundation-code` | `depchecktest/minimumInstall` |
| `A12` | `smithy-nupp-rewrite-design-core-schema` | Loading the SDK builds no schema for an unused service | `smithy-nupp-rewrite-design-core-schema` | `convertertest/noEagerBuild` |
| `A13` | `smithy-nupp-rewrite-design-core-client` | A generated client depends on the runtime by range and each future addition keeps its mechanism | `smithy-nupp-rewrite-design-core-client`, `smithy-nupp-rewrite-build-test-services` | `compattest/rangeAndAdditions` |
| `C1` | `smithy-nupp-rewrite-design-dynamic-client` | The dynamic client calls an operation by name on a mock transport | `smithy-nupp-rewrite-design-dynamic-client` | `dynamictest/mockTransportCall` |
| `C2` | `smithy-nupp-rewrite-design-generated-clients` | A two-operation projection builds a client with only those operations | `smithy-nupp-rewrite-trimmed-client` | `clientgentest/trimmedClient` |
| `C3` | `smithy-nupp-rewrite-design-generated-clients` | A generated client offers operations, pagination and waiters over the shared runtime | `smithy-nupp-rewrite-design-generated-clients`, `smithy-nupp-rewrite-build-pagination-waiters` | `clientgentest/generatedCall` |
| `C4` | `smithy-nupp-rewrite-design-endpoints` | Every resolver passes the endpoint tests and the differential test, within the size budget | `smithy-nupp-rewrite-design-endpoints`, `smithy-nupp-rewrite-build-aws-endpoints` | `endpointstest/endpointTests`, `endpointstest/differential` |
| `C5` | `smithy-nupp-rewrite-design-contracts` | A call selects an auth option, resolves identity and signs per attempt | `smithy-nupp-rewrite-design-contracts`, `smithy-nupp-rewrite-design-credential-chain`, `smithy-nupp-rewrite-build-sigv4` | `authtest/perAttempt` |
| `C6` | `smithy-nupp-rewrite-build-retries` | Retry, checksum and streaming cases pass through the pipeline | `smithy-nupp-rewrite-build-oracle-runner`, `smithy-nupp-rewrite-design-http`, `smithy-nupp-rewrite-design-streaming` | `conformancetest/retryCases`, `streamingtest/dataStreamRoundTrip` |
| `C7` | `smithy-nupp-rewrite-design-codegen` | Generated types serialize through runtime codecs without a generated client | `smithy-nupp-rewrite-design-codegen` | `codegentest/standaloneTypes` |
| `C8` | `smithy-nupp-rewrite-design-core-schema` | A program can list the operations and members of a loaded service from schemas | `smithy-nupp-rewrite-design-core-schema` | `convertertest/introspection` |
| `C10` | `smithy-nupp-rewrite-design-core-client` | Configuration values report their source and resolve by one precedence | `smithy-nupp-rewrite-design-core-client`, `smithy-nupp-rewrite-design-aws-shared` | `clienttest/precedenceCases` |
| `C13` | `smithy-nupp-rewrite-design-foundation` | Every oracle pass list case passes in CI | `smithy-nupp-rewrite-build-oracle-runner` | `conformancetest/passLists` |
| `MCC1`–`MCC19` | `smithy-nupp-rewrite-design-credential-chain` | The chain assembles at construction in slot order, and the suite's cases pass, including failures and invalidation | `smithy-nupp-rewrite-design-credential-chain` | `credentialstest/chainSuite` |
## Rollback
Each increment reverts as one pull request revert: a row's phase pull request changes one row's packages, its `surface.json` and its stubs together, so a revert restores the landed surface and `smithy.compat verify` passes. A moved landed type leaves no copy behind, so a revert moves it back whole. Generated output reverts with its generator change.
## Open decisions
- Owner sign-off, transport: whether to replace the `nupp.io.http` adapter (D1) before event streams need HTTP/2; the revisit conditions are in `## Transport`.
- Owner sign-off, platform floor: no Windows platform is in the floor (D10); a raise adds Windows to pull request CI.
- Owner sign-off pending, `SC7` for an unbounded stream with a whole-body response checksum: before-delivery validation would buffer the body, which the `streaming-event-streams-checksums` contract forbids, and Smithy-Java at `98f5aad` validates no response checksum. Options: (a) narrow `SC7` so such a body is validated at the end of the stream, after its bytes reach the caller; or (b) offer no whole-body response checksum for such a body. Until the owner signs off, no task builds either: an unbounded body's whole-body checksum is not validated, as Smithy-Java does today, and `ResponseChecksumPolicy.validate` returns no algorithm for it; a chunked checksum still validates each chunk before delivery (`smithy-nupp-rewrite-design-streaming` S3.2). Once decided, the streaming spec gains the task that builds the chosen option.

<!-- task-graph -->
```mermaid
graph TD
  subgraph phase_smithy_nupp_rewrite_design_band_1["smithy-nupp-rewrite-design-band-1 Write the design specs that use no stubs a writer adds"]
    smithy_nupp_rewrite_design_core_model["smithy-nupp-rewrite-design-core-model Write the core model design spec and its stubs"]
    smithy_nupp_rewrite_design_http["smithy-nupp-rewrite-design-http Write the HTTP design spec and its stubs"]
  end
  subgraph phase_smithy_nupp_rewrite_design_band_2["smithy-nupp-rewrite-design-band-2 Write the schema design spec on the stubs of band 1"]
    smithy_nupp_rewrite_design_core_schema["smithy-nupp-rewrite-design-core-schema Write the core schema design spec and its stubs"]
  end
  subgraph phase_smithy_nupp_rewrite_design_band_3["smithy-nupp-rewrite-design-band-3 Write the contract, endpoint, bindings and server-protocol specs on the schema stubs"]
    smithy_nupp_rewrite_design_contracts["smithy-nupp-rewrite-design-contracts Write the auth contracts design spec and its stubs"]
    smithy_nupp_rewrite_design_endpoints["smithy-nupp-rewrite-design-endpoints Write the endpoints design spec and its stubs"]
    smithy_nupp_rewrite_design_bindings["smithy-nupp-rewrite-design-bindings Write the HTTP bindings design spec and its stubs"]
    smithy_nupp_rewrite_design_server_protocol["smithy-nupp-rewrite-design-server-protocol Write the server-protocol design spec and its stubs"]
  end
  subgraph phase_smithy_nupp_rewrite_level_0_1["smithy-nupp-rewrite-level-0-1 Build levels 0 and 1"]
    smithy_nupp_rewrite_design_foundation["smithy-nupp-rewrite-design-foundation Write the foundation design note"]
    smithy_nupp_rewrite_design_telemetry["smithy-nupp-rewrite-design-telemetry Write the telemetry design note and its stubs"]
    smithy_nupp_rewrite_design_foundation_code["smithy-nupp-rewrite-design-foundation-code Build the foundation design's tooling"]
    smithy_nupp_rewrite_design_telemetry_code["smithy-nupp-rewrite-design-telemetry-code Build the telemetry design's package"]
    smithy_nupp_rewrite_build_retries["smithy-nupp-rewrite-build-retries Build the standard and adaptive retry strategies"]
  end
  subgraph phase_smithy_nupp_rewrite_design_band_4["smithy-nupp-rewrite-design-band-4 Write the client, credential chain and streaming specs, which build while level 2 does"]
    smithy_nupp_rewrite_design_core_client["smithy-nupp-rewrite-design-core-client Write the core client design spec and its stubs"]
    smithy_nupp_rewrite_design_credential_chain["smithy-nupp-rewrite-design-credential-chain Write the credential chain design spec and its stubs"]
    smithy_nupp_rewrite_design_streaming["smithy-nupp-rewrite-design-streaming Write the streaming design spec and its stubs"]
  end
  subgraph phase_smithy_nupp_rewrite_level_2["smithy-nupp-rewrite-level-2 Build level 2"]
    smithy_nupp_rewrite_design_codegen["smithy-nupp-rewrite-design-codegen Write the code generator core design note and its stubs"]
    smithy_nupp_rewrite_design_codegen_code["smithy-nupp-rewrite-design-codegen-code Build the codegen design's package"]
    smithy_nupp_rewrite_build_oracle_runner["smithy-nupp-rewrite-build-oracle-runner Build the oracle runner"]
    smithy_nupp_rewrite_build_codecs_json["smithy-nupp-rewrite-build-codecs-json Build the JSON codec to its protocol tests"]
    smithy_nupp_rewrite_build_jmespath["smithy-nupp-rewrite-build-jmespath Build the JMESPath evaluator"]
  end
  subgraph phase_smithy_nupp_rewrite_design_band_5["smithy-nupp-rewrite-design-band-5 Write the AWS shared, dynamic client, mock and generated clients specs"]
    smithy_nupp_rewrite_design_aws_shared["smithy-nupp-rewrite-design-aws-shared Write the AWS shared behavior design spec and its stubs"]
    smithy_nupp_rewrite_design_dynamic_client["smithy-nupp-rewrite-design-dynamic-client Write the dynamic client design spec and its stubs"]
    smithy_nupp_rewrite_design_mock["smithy-nupp-rewrite-design-mock Write the mock plugin design spec and its stubs"]
    smithy_nupp_rewrite_design_generated_clients["smithy-nupp-rewrite-design-generated-clients Write the generated clients design spec and its stubs"]
  end
  subgraph phase_smithy_nupp_rewrite_level_3["smithy-nupp-rewrite-level-3 Build level 3"]
    smithy_nupp_rewrite_build_codecs_cbor_xml["smithy-nupp-rewrite-build-codecs-cbor-xml Build the CBOR and XML codecs to their protocol tests"]
    smithy_nupp_rewrite_build_aws_endpoints["smithy-nupp-rewrite-build-aws-endpoints Build the AWS endpoint functions and partitions"]
    smithy_nupp_rewrite_note_async["smithy-nupp-rewrite-note-async Prove bounded, cancel-safe concurrency with its design note"]
    smithy_nupp_rewrite_build_server_protocols_base["smithy-nupp-rewrite-build-server-protocols-base Build the server protocols' internal shared base"]
  end
  subgraph phase_smithy_nupp_rewrite_level_4["smithy-nupp-rewrite-level-4 Build level 4"]
    smithy_nupp_rewrite_trimmed_client["smithy-nupp-rewrite-trimmed-client Prove the trimmed client in pull request CI"]
    smithy_nupp_rewrite_build_pagination_waiters["smithy-nupp-rewrite-build-pagination-waiters Build paginators and waiters"]
    smithy_nupp_rewrite_build_sigv4_signer["smithy-nupp-rewrite-build-sigv4-signer Build the internal SigV4 and SigV4a signers to their signing vectors"]
    smithy_nupp_rewrite_build_protocols_binding["smithy-nupp-rewrite-build-protocols-binding Build the HTTP binding client protocol base"]
    smithy_nupp_rewrite_build_server_protocols_impl["smithy-nupp-rewrite-build-server-protocols-impl Build the rpcv2Cbor and AWS server protocols to their server-side tests"]
  end
  subgraph phase_smithy_nupp_rewrite_segment_checkpoint["smithy-nupp-rewrite-segment-checkpoint Finish levels 0 to 4 and check the segment"]
    smithy_nupp_rewrite_segment_checkpoint["smithy-nupp-rewrite-segment-checkpoint Finish levels 0 to 4 and check the segment"]
  end
  subgraph phase_smithy_nupp_rewrite_level_5["smithy-nupp-rewrite-level-5 Build level 5"]
    smithy_nupp_rewrite_build_protocols_rpcv2["smithy-nupp-rewrite-build-protocols-rpcv2 Build rpcv2Cbor to its protocol tests"]
    smithy_nupp_rewrite_build_protocols_aws["smithy-nupp-rewrite-build-protocols-aws Build the AWS client protocols to their protocol tests"]
    smithy_nupp_rewrite_build_aws_mock["smithy-nupp-rewrite-build-aws-mock Build the AWS mock server protocol hand-off"]
  end
  subgraph phase_smithy_nupp_rewrite_level_6["smithy-nupp-rewrite-level-6 Build level 6"]
    smithy_nupp_rewrite_build_sigv4["smithy-nupp-rewrite-build-sigv4 Build the SigV4 and SigV4a auth schemes and settings"]
    smithy_nupp_rewrite_build_test_services["smithy-nupp-rewrite-build-test-services Generate the slice and AWS slice test clients"]
  end
  subgraph phase_smithy_nupp_rewrite_aws_slice_checkpoint["smithy-nupp-rewrite-aws-slice-checkpoint Finish levels 5 and 6 and check the AWS slice"]
    smithy_nupp_rewrite_aws_slice_checkpoint["smithy-nupp-rewrite-aws-slice-checkpoint Finish levels 5 and 6 and check the AWS slice"]
  end
  subgraph phase_smithy_nupp_rewrite_level_7["smithy-nupp-rewrite-level-7 Build level 7"]
    smithy_nupp_rewrite_build_sigv4_s3express["smithy-nupp-rewrite-build-sigv4-s3express Build S3 Express session auth"]
    smithy_nupp_rewrite_build_credential_sources["smithy-nupp-rewrite-build-credential-sources Build the credential and token sources"]
  end
  spec_smithy_nupp_rewrite_design_core_model[["spec smithy-nupp-rewrite-design-core-model"]]
  spec_smithy_nupp_rewrite_design_http[["spec smithy-nupp-rewrite-design-http"]]
  spec_smithy_nupp_rewrite_design_core_schema[["spec smithy-nupp-rewrite-design-core-schema"]]
  spec_smithy_nupp_rewrite_design_contracts[["spec smithy-nupp-rewrite-design-contracts"]]
  spec_smithy_nupp_rewrite_design_endpoints[["spec smithy-nupp-rewrite-design-endpoints"]]
  spec_smithy_nupp_rewrite_design_bindings[["spec smithy-nupp-rewrite-design-bindings"]]
  spec_smithy_nupp_rewrite_design_server_protocol[["spec smithy-nupp-rewrite-design-server-protocol"]]
  spec_smithy_nupp_rewrite_design_core_client[["spec smithy-nupp-rewrite-design-core-client"]]
  spec_smithy_nupp_rewrite_design_credential_chain[["spec smithy-nupp-rewrite-design-credential-chain"]]
  spec_smithy_nupp_rewrite_design_streaming[["spec smithy-nupp-rewrite-design-streaming"]]
  spec_smithy_nupp_rewrite_design_aws_shared[["spec smithy-nupp-rewrite-design-aws-shared"]]
  spec_smithy_nupp_rewrite_design_dynamic_client[["spec smithy-nupp-rewrite-design-dynamic-client"]]
  spec_smithy_nupp_rewrite_design_mock[["spec smithy-nupp-rewrite-design-mock"]]
  spec_smithy_nupp_rewrite_design_generated_clients[["spec smithy-nupp-rewrite-design-generated-clients"]]
  smithy_nupp_rewrite_design_core_model --> smithy_nupp_rewrite_design_core_schema
  smithy_nupp_rewrite_design_http --> smithy_nupp_rewrite_design_core_schema
  smithy_nupp_rewrite_design_core_schema --> smithy_nupp_rewrite_design_contracts
  smithy_nupp_rewrite_design_core_schema --> smithy_nupp_rewrite_design_endpoints
  smithy_nupp_rewrite_design_core_schema --> smithy_nupp_rewrite_design_bindings
  smithy_nupp_rewrite_design_core_schema --> smithy_nupp_rewrite_design_server_protocol
  smithy_nupp_rewrite_design_contracts --> smithy_nupp_rewrite_design_foundation
  smithy_nupp_rewrite_design_endpoints --> smithy_nupp_rewrite_design_foundation
  smithy_nupp_rewrite_design_bindings --> smithy_nupp_rewrite_design_foundation
  smithy_nupp_rewrite_design_server_protocol --> smithy_nupp_rewrite_design_foundation
  smithy_nupp_rewrite_design_contracts --> smithy_nupp_rewrite_design_telemetry
  smithy_nupp_rewrite_design_endpoints --> smithy_nupp_rewrite_design_telemetry
  smithy_nupp_rewrite_design_bindings --> smithy_nupp_rewrite_design_telemetry
  smithy_nupp_rewrite_design_server_protocol --> smithy_nupp_rewrite_design_telemetry
  smithy_nupp_rewrite_design_foundation --> smithy_nupp_rewrite_design_foundation_code
  smithy_nupp_rewrite_design_telemetry --> smithy_nupp_rewrite_design_foundation_code
  smithy_nupp_rewrite_design_foundation --> smithy_nupp_rewrite_design_telemetry_code
  smithy_nupp_rewrite_design_telemetry --> smithy_nupp_rewrite_design_telemetry_code
  smithy_nupp_rewrite_design_foundation_code --> smithy_nupp_rewrite_build_retries
  smithy_nupp_rewrite_design_telemetry_code --> smithy_nupp_rewrite_build_retries
  smithy_nupp_rewrite_build_retries --> smithy_nupp_rewrite_design_core_client
  smithy_nupp_rewrite_build_retries --> smithy_nupp_rewrite_design_credential_chain
  smithy_nupp_rewrite_build_retries --> smithy_nupp_rewrite_design_streaming
  smithy_nupp_rewrite_design_core_client --> smithy_nupp_rewrite_design_codegen
  smithy_nupp_rewrite_design_credential_chain --> smithy_nupp_rewrite_design_codegen
  smithy_nupp_rewrite_design_streaming --> smithy_nupp_rewrite_design_codegen
  smithy_nupp_rewrite_design_codegen --> smithy_nupp_rewrite_design_codegen_code
  smithy_nupp_rewrite_design_codegen --> smithy_nupp_rewrite_build_oracle_runner
  smithy_nupp_rewrite_design_codegen_code --> smithy_nupp_rewrite_build_codecs_json
  smithy_nupp_rewrite_build_oracle_runner --> smithy_nupp_rewrite_build_codecs_json
  smithy_nupp_rewrite_design_codegen_code --> smithy_nupp_rewrite_build_jmespath
  smithy_nupp_rewrite_build_oracle_runner --> smithy_nupp_rewrite_build_jmespath
  smithy_nupp_rewrite_build_codecs_json --> smithy_nupp_rewrite_design_aws_shared
  smithy_nupp_rewrite_build_jmespath --> smithy_nupp_rewrite_design_aws_shared
  smithy_nupp_rewrite_build_codecs_json --> smithy_nupp_rewrite_design_dynamic_client
  smithy_nupp_rewrite_build_jmespath --> smithy_nupp_rewrite_design_dynamic_client
  smithy_nupp_rewrite_build_codecs_json --> smithy_nupp_rewrite_design_mock
  smithy_nupp_rewrite_build_jmespath --> smithy_nupp_rewrite_design_mock
  smithy_nupp_rewrite_build_codecs_json --> smithy_nupp_rewrite_design_generated_clients
  smithy_nupp_rewrite_build_jmespath --> smithy_nupp_rewrite_design_generated_clients
  smithy_nupp_rewrite_design_aws_shared --> smithy_nupp_rewrite_build_codecs_cbor_xml
  smithy_nupp_rewrite_design_dynamic_client --> smithy_nupp_rewrite_build_codecs_cbor_xml
  smithy_nupp_rewrite_design_mock --> smithy_nupp_rewrite_build_codecs_cbor_xml
  smithy_nupp_rewrite_design_generated_clients --> smithy_nupp_rewrite_build_codecs_cbor_xml
  smithy_nupp_rewrite_design_aws_shared --> smithy_nupp_rewrite_build_aws_endpoints
  smithy_nupp_rewrite_design_dynamic_client --> smithy_nupp_rewrite_build_aws_endpoints
  smithy_nupp_rewrite_design_mock --> smithy_nupp_rewrite_build_aws_endpoints
  smithy_nupp_rewrite_design_generated_clients --> smithy_nupp_rewrite_build_aws_endpoints
  smithy_nupp_rewrite_design_aws_shared --> smithy_nupp_rewrite_note_async
  smithy_nupp_rewrite_design_dynamic_client --> smithy_nupp_rewrite_note_async
  smithy_nupp_rewrite_design_mock --> smithy_nupp_rewrite_note_async
  smithy_nupp_rewrite_design_generated_clients --> smithy_nupp_rewrite_note_async
  smithy_nupp_rewrite_design_aws_shared --> smithy_nupp_rewrite_build_server_protocols_base
  smithy_nupp_rewrite_design_dynamic_client --> smithy_nupp_rewrite_build_server_protocols_base
  smithy_nupp_rewrite_design_mock --> smithy_nupp_rewrite_build_server_protocols_base
  smithy_nupp_rewrite_design_generated_clients --> smithy_nupp_rewrite_build_server_protocols_base
  smithy_nupp_rewrite_build_codecs_cbor_xml --> smithy_nupp_rewrite_trimmed_client
  smithy_nupp_rewrite_build_aws_endpoints --> smithy_nupp_rewrite_trimmed_client
  smithy_nupp_rewrite_note_async --> smithy_nupp_rewrite_trimmed_client
  smithy_nupp_rewrite_build_server_protocols_base --> smithy_nupp_rewrite_trimmed_client
  smithy_nupp_rewrite_build_codecs_cbor_xml --> smithy_nupp_rewrite_build_pagination_waiters
  smithy_nupp_rewrite_build_aws_endpoints --> smithy_nupp_rewrite_build_pagination_waiters
  smithy_nupp_rewrite_note_async --> smithy_nupp_rewrite_build_pagination_waiters
  smithy_nupp_rewrite_build_server_protocols_base --> smithy_nupp_rewrite_build_pagination_waiters
  smithy_nupp_rewrite_build_codecs_cbor_xml --> smithy_nupp_rewrite_build_sigv4_signer
  smithy_nupp_rewrite_build_aws_endpoints --> smithy_nupp_rewrite_build_sigv4_signer
  smithy_nupp_rewrite_note_async --> smithy_nupp_rewrite_build_sigv4_signer
  smithy_nupp_rewrite_build_server_protocols_base --> smithy_nupp_rewrite_build_sigv4_signer
  smithy_nupp_rewrite_build_codecs_cbor_xml --> smithy_nupp_rewrite_build_protocols_binding
  smithy_nupp_rewrite_build_aws_endpoints --> smithy_nupp_rewrite_build_protocols_binding
  smithy_nupp_rewrite_note_async --> smithy_nupp_rewrite_build_protocols_binding
  smithy_nupp_rewrite_build_server_protocols_base --> smithy_nupp_rewrite_build_protocols_binding
  smithy_nupp_rewrite_build_codecs_cbor_xml --> smithy_nupp_rewrite_build_server_protocols_impl
  smithy_nupp_rewrite_build_aws_endpoints --> smithy_nupp_rewrite_build_server_protocols_impl
  smithy_nupp_rewrite_note_async --> smithy_nupp_rewrite_build_server_protocols_impl
  smithy_nupp_rewrite_build_server_protocols_base --> smithy_nupp_rewrite_build_server_protocols_impl
  smithy_nupp_rewrite_trimmed_client --> smithy_nupp_rewrite_segment_checkpoint
  smithy_nupp_rewrite_build_pagination_waiters --> smithy_nupp_rewrite_segment_checkpoint
  smithy_nupp_rewrite_build_sigv4_signer --> smithy_nupp_rewrite_segment_checkpoint
  smithy_nupp_rewrite_build_protocols_binding --> smithy_nupp_rewrite_segment_checkpoint
  smithy_nupp_rewrite_build_server_protocols_impl --> smithy_nupp_rewrite_segment_checkpoint
  smithy_nupp_rewrite_segment_checkpoint --> smithy_nupp_rewrite_build_protocols_rpcv2
  smithy_nupp_rewrite_segment_checkpoint --> smithy_nupp_rewrite_build_protocols_aws
  smithy_nupp_rewrite_segment_checkpoint --> smithy_nupp_rewrite_build_aws_mock
  smithy_nupp_rewrite_build_protocols_rpcv2 --> smithy_nupp_rewrite_build_sigv4
  smithy_nupp_rewrite_build_protocols_aws --> smithy_nupp_rewrite_build_sigv4
  smithy_nupp_rewrite_build_aws_mock --> smithy_nupp_rewrite_build_sigv4
  smithy_nupp_rewrite_build_protocols_rpcv2 --> smithy_nupp_rewrite_build_test_services
  smithy_nupp_rewrite_build_protocols_aws --> smithy_nupp_rewrite_build_test_services
  smithy_nupp_rewrite_build_aws_mock --> smithy_nupp_rewrite_build_test_services
  smithy_nupp_rewrite_build_sigv4 --> smithy_nupp_rewrite_aws_slice_checkpoint
  smithy_nupp_rewrite_build_test_services --> smithy_nupp_rewrite_aws_slice_checkpoint
  smithy_nupp_rewrite_aws_slice_checkpoint --> smithy_nupp_rewrite_build_sigv4_s3express
  smithy_nupp_rewrite_aws_slice_checkpoint --> smithy_nupp_rewrite_build_credential_sources
  smithy_nupp_rewrite_design_core_model --> spec_smithy_nupp_rewrite_design_core_model
  spec_smithy_nupp_rewrite_design_core_model --> smithy_nupp_rewrite_design_codegen
  smithy_nupp_rewrite_design_http --> spec_smithy_nupp_rewrite_design_http
  spec_smithy_nupp_rewrite_design_http --> smithy_nupp_rewrite_build_oracle_runner
  spec_smithy_nupp_rewrite_design_http --> smithy_nupp_rewrite_build_credential_sources
  smithy_nupp_rewrite_design_core_schema --> spec_smithy_nupp_rewrite_design_core_schema
  spec_smithy_nupp_rewrite_design_core_schema --> smithy_nupp_rewrite_build_retries
  spec_smithy_nupp_rewrite_design_core_schema --> smithy_nupp_rewrite_build_oracle_runner
  spec_smithy_nupp_rewrite_design_core_schema --> smithy_nupp_rewrite_build_codecs_json
  spec_smithy_nupp_rewrite_design_core_schema --> smithy_nupp_rewrite_build_jmespath
  smithy_nupp_rewrite_design_contracts --> spec_smithy_nupp_rewrite_design_contracts
  spec_smithy_nupp_rewrite_design_contracts --> smithy_nupp_rewrite_build_sigv4_signer
  smithy_nupp_rewrite_design_endpoints --> spec_smithy_nupp_rewrite_design_endpoints
  spec_smithy_nupp_rewrite_design_endpoints --> smithy_nupp_rewrite_build_aws_endpoints
  smithy_nupp_rewrite_design_bindings --> spec_smithy_nupp_rewrite_design_bindings
  spec_smithy_nupp_rewrite_design_bindings --> smithy_nupp_rewrite_build_server_protocols_base
  spec_smithy_nupp_rewrite_design_bindings --> smithy_nupp_rewrite_build_protocols_binding
  spec_smithy_nupp_rewrite_design_bindings --> smithy_nupp_rewrite_build_protocols_aws
  smithy_nupp_rewrite_design_server_protocol --> spec_smithy_nupp_rewrite_design_server_protocol
  spec_smithy_nupp_rewrite_design_server_protocol --> smithy_nupp_rewrite_build_server_protocols_base
  smithy_nupp_rewrite_design_core_client --> spec_smithy_nupp_rewrite_design_core_client
  spec_smithy_nupp_rewrite_design_core_client --> smithy_nupp_rewrite_note_async
  spec_smithy_nupp_rewrite_design_core_client --> smithy_nupp_rewrite_build_pagination_waiters
  spec_smithy_nupp_rewrite_design_core_client --> smithy_nupp_rewrite_build_protocols_binding
  smithy_nupp_rewrite_design_credential_chain --> spec_smithy_nupp_rewrite_design_credential_chain
  spec_smithy_nupp_rewrite_design_credential_chain --> smithy_nupp_rewrite_build_sigv4_signer
  spec_smithy_nupp_rewrite_design_credential_chain --> smithy_nupp_rewrite_build_credential_sources
  smithy_nupp_rewrite_design_streaming --> spec_smithy_nupp_rewrite_design_streaming
  spec_smithy_nupp_rewrite_design_streaming --> smithy_nupp_rewrite_build_server_protocols_impl
  smithy_nupp_rewrite_design_aws_shared --> spec_smithy_nupp_rewrite_design_aws_shared
  spec_smithy_nupp_rewrite_design_aws_shared --> smithy_nupp_rewrite_segment_checkpoint
  spec_smithy_nupp_rewrite_design_aws_shared --> smithy_nupp_rewrite_build_protocols_aws
  smithy_nupp_rewrite_design_dynamic_client --> spec_smithy_nupp_rewrite_design_dynamic_client
  spec_smithy_nupp_rewrite_design_dynamic_client --> smithy_nupp_rewrite_segment_checkpoint
  smithy_nupp_rewrite_design_mock --> spec_smithy_nupp_rewrite_design_mock
  spec_smithy_nupp_rewrite_design_mock --> smithy_nupp_rewrite_segment_checkpoint
  spec_smithy_nupp_rewrite_design_mock --> smithy_nupp_rewrite_build_aws_mock
  smithy_nupp_rewrite_design_generated_clients --> spec_smithy_nupp_rewrite_design_generated_clients
  spec_smithy_nupp_rewrite_design_generated_clients --> smithy_nupp_rewrite_trimmed_client
  spec_smithy_nupp_rewrite_design_generated_clients --> smithy_nupp_rewrite_build_test_services
```
<!-- /task-graph -->
## Tasks
- [ ] `smithy-nupp-rewrite-design-band-1` Write the design specs that use no stubs a writer adds (**PARALLEL**) (**PHASE**)
  - [x] `smithy-nupp-rewrite-design-core-model` Write the core model design spec and its stubs
    - Writes spec: `specs/todo/sdk-rewrite/smithy-nupp-rewrite-design-core-model.md`
    - Implements: AR1.1
    - Adds: `smithy.model`, `packages/smithy-model/`, `scripts/depcheck/rules/smithy-model.txt`
    - Changes `packages/smithy-model/src/`: audits the landed assembler, shape IDs, nodes, events and indexes against the eight parts of the model library.
    - Door: one-way: the model library's exports become public API that the schema, the generator and applications import, and cannot change inside a major version.
    - Uses: none
    - The spec places each of the eight parts of the model library in the model package, names the one loader and the model validation files it passes, and the PR lands its stubs, which build.
  - [x] `smithy-nupp-rewrite-design-http` Write the HTTP design spec and its stubs
    - Writes spec: `specs/todo/sdk-rewrite/smithy-nupp-rewrite-design-http.md`
    - Implements: AR7.2, AR12.2
    - Adds: `smithy.http`, `packages/smithy-http/`, `scripts/depcheck/rules/smithy-http.txt`, `smithy.transport`, `packages/smithy-transport/`, `scripts/depcheck/rules/smithy-transport.txt`
    - Changes `packages/smithy-http/src/`: audits messages, bodies, data streams, checksums and transfer state, and adds the aws-chunked framing stubs; and changes `packages/smithy-aws/`, `packages/smithy-binding/`, `packages/smithy-client/`, `packages/smithy-conformance/`, `packages/smithy-dynamic/` and `packages/smithy-endpoints/`: renames `Headers` to `HttpHeaders` and its `get` and `all` to Smithy-Java's `firstValue` and `allValues`, and updates each `surface.json`.
    - Door: one-way: `smithy.http`: the HTTP message, body, transport contract and transfer state exports become public API that every layer imports, and cannot change inside a major version; `smithy.transport`: the native transport becomes public API that clients are constructed with, and cannot change inside a major version.
    - Uses: none
    - The spec states the transport and flexible checksum contracts as cases, and the PR lands their stubs, which build; it names the probe test `transporttest/optionsProbe`, which CI runs with the package tests: one request through the standard library HTTP client with each transport option set, failing for an option the adapter cannot map.
- [ ] `smithy-nupp-rewrite-design-band-2` Write the schema design spec on the stubs of band 1 (**PARALLEL**) (**PHASE**)
  - [x] `smithy-nupp-rewrite-design-core-schema` Write the core schema design spec and its stubs
    - Writes spec: `specs/todo/sdk-rewrite/smithy-nupp-rewrite-design-core-schema.md`
    - Implements: AR1.2, AR7.3
    - Adds: `smithy.schema`, `packages/smithy-schema/`, `scripts/depcheck/rules/smithy-schema.txt`, `smithy.retry`, `packages/smithy-retry/`, `scripts/depcheck/rules/smithy-retry.txt`
    - Changes `packages/smithy-schema/src/`, `packages/smithy-client/src/smithy/client/auth.nupp`, `packages/smithy-client/src/smithy/client/init.nupp`, `packages/smithy-client/src/smithy/client/pipeline.nupp`, `packages/smithy-client/surface.json`, `packages/smithy-client/tests/contexttest.nupp`, `packages/smithy-client/tests/pipelinetest.nupp`, `packages/smithy-aws/src/smithy/aws/sigv4.nupp`, `packages/smithy-dynamic/src/smithy/dynamic/client.nupp`, `packages/smithy-dynamic/tests/stubtest.nupp`, `packages/smithy-conformance/tests/helpers/oraclehelpers/invoker.nupp`, `packages/smithy-codec/src/smithy/codec/json.nupp`, `packages/smithy-codec/surface.json`, `packages/smithy-codec/nupp.lua`, `packages/smithy-codec/tests/jsoncodectest.nupp`, `packages/smithy-binding/src/smithy/binding/httpbinding.nupp`, `packages/smithy-binding/tests/httpbindingtest.nupp`, `packages/smithy-conformance/src/smithy/conformance/assertions.nupp`, `packages/smithy-conformance/tests/assertionstest.nupp`, `scripts/bootstrap.sh`, `scripts/check-all.sh`, `scripts/test-bootstrap.sh` and `docs/rewrite-history/pre-cutover-design-segment.md`: moves the typed context from the client to `packages/smithy-schema/src/smithy/schema/context.nupp`, with its users; adds the shape-to-schema converter, the exact decimal type, the error facts, the extension keys and the streaming and event stream members; and carries big numbers as the exact decimal type through the JSON codec, HTTP binding and the conformance comparators.
    - Door: one-way: `smithy.schema`: schemas, values, documents, the typed context and the serde interfaces become public API that generated clients and codecs import, and cannot change inside a major version; `smithy.retry`: the retry contract and strategies become public API that the client and applications import, and cannot change inside a major version; `smithy.codec` and `smithy.binding`: their big-number serde members take and return `BigDecimal` in place of decimal text, a public signature that cannot change inside a major version.
    - Uses: `smithy.model`, `smithy.http`
    - The spec designs schemas, values, the typed context, errors and the retry contract, and the PR lands their stubs, which build.
- [ ] `smithy-nupp-rewrite-design-band-3` Write the contract, endpoint, bindings and server-protocol specs on the schema stubs (**PARALLEL**) (**PHASE**)
  - [x] `smithy-nupp-rewrite-design-contracts` Write the auth contracts design spec and its stubs
    - Writes spec: `specs/todo/sdk-rewrite/smithy-nupp-rewrite-design-contracts.md`
    - Implements: AR3.2, AR2.2
    - Adds: `smithy.auth`, `packages/smithy-auth/`, `scripts/depcheck/rules/smithy-auth.txt`
    - Changes `packages/smithy-client/src/smithy/client/auth.nupp`, `packages/smithy-client/src/smithy/client/pipeline.nupp`, `packages/smithy-client/surface.json`, `packages/smithy-client/nupp.lua`, `packages/smithy-client/tests/contexttest.nupp`, `packages/smithy-aws/src/smithy/aws/sigv4.nupp`, `packages/smithy-dynamic/src/smithy/dynamic/client.nupp`, `packages/smithy-dynamic/nupp.lua`, `packages/smithy-binding/nupp.lua`, `packages/smithy-codegen/nupp.lua`, `packages/smithy-conformance/nupp.lua`, `services/slice/nupp.lua`, `scripts/bootstrap.sh`, `scripts/check-all.sh` and `scripts/test-bootstrap.sh`: moves the auth contracts out of the client's `auth.nupp` into `packages/smithy-auth/src/smithy/auth/`, with their users, leaves the client's auth choice in `auth.nupp`, and adds `expirationTime` and `invalidate` to the landed identities and resolvers; the three scripts and the manifests also drop the compiler package that `smithy-nupp-rewrite-design-endpoints` retires and add the `smithy-serverprotocol` package of `smithy-nupp-rewrite-design-server-protocol`, and the dynamic client takes its renamed `RulesExtension`, so the band's tasks share no file; the client's package doc and pipeline test, the dynamic client's stub test, the conformance invoker and the aws manifest take their auth import changes in `smithy-nupp-rewrite-design-bindings`, which changes them too.
    - Door: one-way: the identity, resolver, signer and auth scheme contracts become public API that signers, schemes and generated clients import, and cannot change inside a major version.
    - Uses: `smithy.schema`, `smithy.model`, `smithy.http`
    - The spec designs the identity, resolver, signer, auth scheme and identity cache contracts, and the PR lands their stubs, which build.
  - [x] `smithy-nupp-rewrite-design-endpoints` Write the endpoints design spec and its stubs
    - Writes spec: `specs/todo/sdk-rewrite/smithy-nupp-rewrite-design-endpoints.md`
    - Implements: AR5.1, AR5.2
    - Adds: `smithy.endpoints`, `packages/smithy-endpoints/`, `scripts/depcheck/rules/smithy-endpoints.txt`
    - Changes `packages/smithy-endpoints/src/`, `packages/smithy-endpoints/tests/`, `packages/smithy-endpoints/surface.json`, `packages/smithy-endpoint-compiler/`, `packages/smithy-compat/src/smithy/compat/syntax.nupp`, `rewrite/diagnosis/codegen.md` and `.kiro/specs/smithy-nupp-rewrite-continuation-implementation-r2-t07b-endpoint-runtime/design.md`: renames `EndpointFunction` to `RulesFunction` and `FunctionTable` to `RulesExtension`, adds the endpoint rules resolver stub, and retires the bytecode evaluator and the compiler package; the compat import boundary lists drop the compiler package in `smithy-nupp-rewrite-design-bindings`, which changes them too.
    - Door: one-way: the endpoint resolver contract and the function library become public API that clients and providers import, and cannot change inside a major version.
    - Uses: `smithy.model`, `smithy.schema`, `smithy.http`
    - The spec pins the endpoint design page's test cases under its contracts, names the endpoint test suites and the differential test, and the PR lands the stubs, which build.
  - [x] `smithy-nupp-rewrite-design-bindings` Write the HTTP bindings design spec and its stubs
    - Writes spec: `specs/todo/sdk-rewrite/smithy-nupp-rewrite-design-bindings.md`
    - Implements: AR4.1
    - Adds: `smithy.binding`, `packages/smithy-binding/`, `scripts/depcheck/rules/smithy-binding.txt`
    - Removes `packages/smithy-codec/src/smithy/codec/codec.nupp`, and changes `packages/smithy-binding/`, `packages/smithy-schema/src/smithy/schema/init.nupp`, `packages/smithy-schema/surface.json`, `packages/smithy-codec/src/smithy/codec/init.nupp`, `packages/smithy-codec/src/smithy/codec/json.nupp`, `packages/smithy-codec/tests/jsoncodectest.nupp`, `packages/smithy-codec/surface.json`, `packages/smithy-client/src/smithy/client/init.nupp`, `packages/smithy-client/src/smithy/client/http.nupp`, `packages/smithy-client/src/smithy/client/protocol.nupp`, `packages/smithy-client/tests/pipelinetest.nupp`, `packages/smithy-client/tests/registrytest.nupp`, `packages/smithy-aws/src/smithy/aws/restjson.nupp`, `packages/smithy-aws/tests/restjson1test.nupp`, `packages/smithy-aws/nupp.lua`, `packages/smithy-dynamic/tests/stubtest.nupp`, `packages/smithy-compat/src/smithy/compat/boundaries.nupp`, `packages/smithy-compat/tests/boundarytest.nupp` and `docs/rewrite-history/pre-cutover-design-core.md`: moves the codec contract, `Codec`, `MessageSerializer`, `MessageDeserializer` and `SerdeError`, out of `codec.nupp` into `packages/smithy-schema/src/smithy/schema/codec.nupp`, as the core schema design's revision says, with every importer that names them, `json.nupp`'s require of `smithy.codec.codec` among them; gives the `smithy.codec` boundary rule the reason that it holds the body codecs; drops `smithy.codec` from the import list in the client's `init.nupp` doc; and changes the landed `httpbinding.nupp`, as Smithy-Java's `RequestSerializer.endpoint` takes a `SmithyUri` and its binding raises core's `SerializationException`, so that `RequestSerializer.endpoint` takes the endpoint's URI text in place of `endpoints.Endpoint`, and the request serializer and response deserializer return `SerdeError`, its path the member name, in place of the client's `ProtocolError`, which the client protocol part maps it to; `protocol.nupp` keeps its imports of `smithy.client` and `smithy.endpoints` until it moves. `packages/smithy-codec/bench/jsoncodec.bench.nupp` and `packages/smithy-conformance/tests/helpers/oraclehelpers/invoker.nupp` keep importing `smithy.codec` for `JsonCodec` and `JsonSettings`, and `packages/smithy-compat/tests/fixtures/boundaries/client/packages/smithy-client/src/smithy/client/http.nupp` keeps its bare `require("smithy.codec")`, which the boundary test reads.
    - Door: one-way: the HTTP binding extensions and wrapper serde become public API that protocols import, and the codec contract moves into `smithy.schema`, and cannot change inside a major version.
    - Uses: `smithy.model`, `smithy.schema`, `smithy.http`
    - The spec designs the two schema extensions and the wrapper serde, and the PR lands their stubs, which build; `smithy.schema` exports `Codec`, `MessageSerializer`, `MessageDeserializer` and `SerdeError`, no other package exports them, and the landed tests of every package the `Changes` bullet names pass; `httpbinding.nupp` imports only its `## Levels` row, and `scripts/depcheck/rules/smithy-binding.txt` lists that row, the landed imports of `protocol.nupp` until `smithy-nupp-rewrite-build-protocols-binding` moves it, and a `tests:` line for the binding tests' JSON codec, as Smithy-Java's `http-binding` has a test-only `json-codec` dependency.
  - [x] `smithy-nupp-rewrite-design-server-protocol` Write the server-protocol design spec and its stubs
    - Writes spec: `specs/todo/sdk-rewrite/smithy-nupp-rewrite-design-server-protocol.md`
    - Implements: AR10.1, AR2.2
    - Adds: `smithy.serverprotocol`, `packages/smithy-serverprotocol/`, `scripts/depcheck/rules/smithy-serverprotocol.txt`
    - Door: one-way: the server-protocol contract becomes the server side's one public API, and cannot change inside a major version.
    - Uses: `smithy.model`, `smithy.schema`, `smithy.http`
    - The spec designs the contract, its error rule and its growth by addition only, says that no service framework is built, and the PR lands the stubs, which build.
- [ ] `smithy-nupp-rewrite-level-0-1` Build levels 0 and 1 (**PHASE**)
  - [ ] `smithy-nupp-rewrite-designs-0-1` Design levels 0 and 1 (**PARALLEL**)
    - [x] `smithy-nupp-rewrite-design-foundation` Write the foundation design note
      - Implements: AR11.1, AR11.2
      - Adds: `rewrite/design/foundation.md`
      - Uses: none
      - The note, which has what the stage guide requires of a design spec but its tasks, designs the build configuration, dependency check, oracle runner with its pass lists, vectors, benchmark module, mutation script, nightly workflow and the coherence configuration.
    - [x] `smithy-nupp-rewrite-design-telemetry` Write the telemetry design note and its stubs
      - Implements: AR12.3
      - Adds: `rewrite/design/telemetry.md`, `smithy.telemetry`, `packages/smithy-telemetry/`, `scripts/depcheck/rules/smithy-telemetry.txt`
      - Door: one-way: `InternalLogger` and the telemetry attribute rules become public API that the client and applications import, and cannot change inside a major version.
      - Uses: none
      - The note designs the logger, the attribute rules, and metrics and tracing as client interceptors, and the commit lands their stubs, which build, with the package listed after `smithy-retry` in `scripts/bootstrap.sh`, `scripts/check-all.sh` and `scripts/test-bootstrap.sh`.
  - [ ] `smithy-nupp-rewrite-code-0-1` Build the designed packages (**PARALLEL**)
    - [x] `smithy-nupp-rewrite-design-foundation-code` Build the foundation design's tooling
      - Implements: AR11.1
      - Adds: `smithy.compat`, `packages/smithy-compat/`, `scripts/depcheck/rules/smithy-compat.txt`
      - Changes `scripts/depcheck/run.sh`, `scripts/depcheck/`, `scripts/mutation.sh`, `scripts/test-depcheck.sh`, `packages/smithy-compat/tests/depchecktest.nupp`, `rewrite/check.json`, `.github/workflows/nightly.yml`, `.github/workflows/smithy-nupp.yml`, `scripts/fuzz.sh`, `scripts/fuzz.py`, `scripts/test-fuzz.sh`, `scripts/test-coverage.sh`, `scripts/test-mutation.sh`, `scripts/test-bench.sh`, `scripts/bench/run.py`, `rewrite/perf-gate.json`, `scripts/coverage-test.sh` and `rewrite/coherence.json`: the dependency check's command and script, its rules folder with the rules files the check needs today for `smithy-client`, `smithy-aws` and `smithy-conformance`, which their row tasks own, its tests, the mutation script, the commit hook's `depcheck` step, the nightly workflow with its fuzz script, the benchmark module and the coherence configuration, and the tests of the fuzz, coverage, mutation and benchmark scripts in pull request CI.
      - Door: one-way: the compatibility checks' exports become public API that tests and tools import, and cannot change inside a major version; the nightly workflow's `fuzz` input (`long` or `checkpoint`) and `legs` input (a comma list of job names) become what `run_coherence.py` and each failed-leg rerun dispatch with, so a new value or leg may be added but none renamed or removed.
      - Uses: none
      - The dependency check fails a real import that the levels table does not name, with a test for each side pair (`depchecktest/sidePairs`), and a generator or a third-party module in the minimum install (`depchecktest/minimumInstall`), and the mutation script runs on code lines; the nightly workflow has the `fuzz` and `legs` inputs, runs on dispatch only until the owner turns on its schedule, and runs the mutation leg against the 70 percent bar; `rewrite/perf-gate.json` maps each benchmark to its row; and `rewrite/coherence.json` holds the coherence commands, milestones and `coverage_tests`; it reads each package's `src` against its `## Levels` row and rules file, and its `tests` against those and the rules file's `tests:` lines, which name imports only the tests make, such as a JSON codec.
    - [x] `smithy-nupp-rewrite-design-telemetry-code` Build the telemetry design's package
      - Implements: AR12.3
      - Changes `packages/smithy-telemetry/src/` and `packages/smithy-telemetry/tests/`
      - Uses: `smithy.telemetry`
      - Every stub of the telemetry note has its body, and tests prove the attribute allow list and that a failing sink changes no call result.
  - [ ] `smithy-nupp-rewrite-builds-0-1` Build the rows of levels 0 and 1 (**PARALLEL**)
    - [x] `smithy-nupp-rewrite-build-retries` Build the standard and adaptive retry strategies
      - Implements: AR7.3
      - Changes `packages/smithy-retry/src/smithy/retry/init.nupp`, `packages/smithy-retry/src/smithy/retry/ratelimiter.nupp`, `packages/smithy-retry/surface.json` and `packages/smithy-retry/tests/strategiestest.nupp`: the strategies sit beside the contract, and the internal `smithy.retry.ratelimiter` holds Smithy-Java's package-private `RateLimiterTokenBucket`.
      - Depends on spec: `smithy-nupp-rewrite-design-core-schema`
      - Door: one-way: `StandardRetryStrategy`, `AdaptiveRetryStrategy` and `Claimable` become public API of `smithy.retry` that the client and applications build, and cannot change inside a major version; their `random` and `clock` fields are the test seam, as Smithy-Java's tests pass a `Random` supplier and a `RateLimiterClock`, and every other helper stays a local function.
      - Uses: `smithy.retry`
      - `StandardRetryStrategy` and `AdaptiveRetryStrategy` pass their own tests with a fake clock: Smithy-Java's defaults of 3 attempts, a 50 ms base delay, a 1000 ms throttling base delay, a 20 s maximum backoff, a retry cost of 14, a throttling retry cost of 5, 500 initial retry tokens and 128 scopes (`retries/src/main/java/software/amazon/smithy/java/retries/Constants.java` at `98f5aad`), and the adaptive strategy's client-side rate limit; `smithy-nupp-rewrite-build-oracle-runner` puts the new-retries SEP cases on the pass list; and the strategies refuse a second owner, as Smithy-Java's `BaseRetryStrategy` implements `Claimable`, which `smithy.retry` adds with a test of the refusal, as the `Not designed here:` line of `smithy-nupp-rewrite-design-core-schema` hands off.
- [ ] `smithy-nupp-rewrite-design-band-4` Write the client, credential chain and streaming specs, which build while level 2 does (**PARALLEL**) (**PHASE**)
  - [x] `smithy-nupp-rewrite-design-core-client` Write the core client design spec and its stubs
    - Writes spec: `specs/todo/sdk-rewrite/smithy-nupp-rewrite-design-core-client.md`
    - Implements: AR3.1, AR12.1
    - Adds: `smithy.client`, `packages/smithy-client/`, `scripts/depcheck/rules/smithy-client.txt`
    - Changes `packages/smithy-client/src/`: audits the pipeline, configuration, errors and protocol contracts.
    - Door: one-way: `Client`, `ClientConfig`, `ClientConfigBuilder`, `ClientSetting`, `ConfigValue`, `ConfigSource`, `RequestOverrideConfig`, `ClientProtocol`, `ClientTransport`, `ClientPlugin`, `ClientPluginPhase`, `orderPlugins`, `ClientInterceptor`, `chainInterceptors`, `CallHook`, `InputHook`, `RequestHook`, `ResponseHook`, `OutputHook`, `CallContext`, `ClientContext`, `SdkError`'s `RetryInfo` members, `EndpointRulesPlugin`, `HttpChecksumPlugin`, `RequestCompressionPlugin`, `ApplyModelRetryInfoPlugin`, `OperationMetricsPlugin` and `MetricsRecorder` become public API that every client uses, and cannot change inside a major version; `ClientPipeline` and `ClientCall` become internal.
    - Uses: `smithy.model`, `smithy.auth`, `smithy.retry`, `smithy.endpoints`, `smithy.schema`, `smithy.http`, `smithy.telemetry`, `JsonCodec` in `packages/smithy-codec/src/smithy/codec/json.nupp`
    - The spec designs configuration precedence, the pipeline with its interceptors, the error type and the protocol contract, and the PR lands their stubs, which build; its contract cases include that a pipeline accepts only an HTTP protocol and an HTTP transport, the check Smithy-Java's `validateProtocolAndTransport` makes, held by the types; it names the probe test `clienttest/staticOwnerProbe`, which CI runs with the package tests to check whether a static function returning the pipeline as an owner with its close compiles at the pinned compiler, and records its result beside D3; its tasks, once the oracle runner has landed, put every flexible checksum, chunky checksum and request compression SEP case of the oracle row it owns on the pass list, through a client call on a recording transport and the plugin that reads `httpChecksum` and `requestCompression` and calls the `smithy.http` checksum and compression policies, as the oracle table and Open items 1 of `smithy-nupp-rewrite-design-http` say; and its tasks build the attempt loop to D4 of `smithy-nupp-rewrite-design-contracts`, proved by `authtest/perAttempt` and `authtest/noSecretInFailures`, as Open items 1 of that spec hands off.
  - [x] `smithy-nupp-rewrite-design-credential-chain` Write the credential chain design spec and its stubs
    - Writes spec: `specs/todo/sdk-rewrite/smithy-nupp-rewrite-design-credential-chain.md`
    - Implements: AR6.1
    - Adds: `smithy.credentials`, `packages/smithy-credentials/`, `scripts/depcheck/rules/smithy-credentials.txt`
    - Changes `packages/smithy-aws/src/smithy/aws/sigv4.nupp`, `packages/smithy-auth/src/smithy/auth/nonrecoverable.nupp`, `packages/smithy-auth/src/smithy/auth/features.nupp`, `packages/smithy-auth/src/smithy/auth/init.nupp` and `packages/smithy-auth/surface.json`: moves `AwsCredentialsIdentity` into `smithy.credentials`, and the file imports it from there, and adds to `smithy.auth` `NonRecoverableIdentityException`, where Smithy-Java's `auth-api` holds it, and the feature ID key the chain and the client both write.
    - Door: one-way: `IdentityChain`, `IdentityChainOptions`, `ChainIdentityProvider`, `ChainSetup`, `NamedResolver`, `StandardProvider`, `STANDARD_PROVIDERS`, `isDetected`, `moduleSuggestion`, `OrderingConstraint` with `standardSlot`, `beforeSlot` and `afterSlot`, `CredentialFeatureId`, `ChainResolutionDiagnostics`, `IDENTITY_CHAIN_DIAGNOSTICS`, `AwsProfileFile`, `AwsProfile`, the sources `EnvironmentVariableIdentityResolver`, `EnvironmentCredentialProvider`, `SharedConfigProvider`, `StaticKeysHandler`, `SessionKeysHandler` and `CredentialProcessHandler`, `AwsCredentialsIdentity`, `AwsCredentialsOptions` and `AWS_CREDENTIALS` in `smithy.credentials`, and `NonRecoverableIdentityException`, `FeatureId` and `FEATURE_IDS` in `smithy.auth`, become public API that signers and applications import, and cannot change inside a major version.
    - Uses: `smithy.auth`, `smithy.retry`, `smithy.schema`, `smithy.http`
    - The spec designs the chain, its slots, caching and invalidation to MCC1 to MCC19 with the static, environment and process sources, lands the suite's runner first among its tasks, and the PR lands its stubs, which build; it also designs a non-recoverable identity failure, Smithy-Java's `NonRecoverableIdentityException`, as the `Not designed here:` line of `smithy-nupp-rewrite-design-contracts` hands off.
  - [x] `smithy-nupp-rewrite-design-streaming` Write the streaming design spec and its stubs
    - Writes spec: `specs/todo/sdk-rewrite/smithy-nupp-rewrite-design-streaming.md`
    - Implements: AR7.1
    - Adds: `smithy.eventstream`, `packages/smithy-eventstream/`, `scripts/depcheck/rules/smithy-eventstream.txt`
    - Changes `packages/smithy-schema/src/smithy/schema/eventstream.nupp`, `packages/smithy-schema/src/smithy/schema/init.nupp`, `packages/smithy-http/src/smithy/http/streaming.nupp`, `packages/smithy-http/src/smithy/http/init.nupp` and their `surface.json`: the event stream contracts and the event signer in `smithy.schema` and the replay and stream checksum rules in `smithy.http`, each in a new file.
    - Door: one-way: the event stream contracts in `smithy.schema` (`Frame`, `FrameProcessor`, `identityFrameProcessor`, `FrameEncoder`, `FrameDecoder`, `EventEncoder`, `EventDecoder`, `EventEncoderFactory`, `EventDecoderFactory`, `withFrameProcessor`, `EventStream`, `EventStreamReader`, `EventStreamWriter`, `ProtocolEventStreamWriter`, `ProtocolEventStreamReader`, `EventStreamingException`, `EventStreamSerializer`, `EventStreamDeserializer`, `writeEventStream`, `readEventStream`, `EventSigningScheme`, `eventSignerOf`), the frame codec and event mapping in `smithy.eventstream` (`AwsEventFrame`, `HeaderValue`, `AwsFrameEncoder`, `AwsFrameDecoder`, `AwsEventEncoderFactory`, `AwsEventDecoderFactory`, `InitialEventType`), and `canReplay`, `ChecksummedChunks` and `chunkedChecksumBody` in `smithy.http`, become public API that every protocol imports, and cannot change inside a major version.
    - Uses: `smithy.schema`, `smithy.http`
    - The spec designs event streams, the frame codec and body replay, with the event stream members of `ShapeSerializer` and `ShapeDeserializer` that Open items 3 of `smithy-nupp-rewrite-design-core-schema` hands off, and the PR lands their stubs, which build; it has a task that validates a chunked streaming response checksum per chunk before delivery, proved by `streamingtest/responseChecksumBeforeDelivery`, which puts the `chunky-checksums.md § Testing: validation before delivery` cases on the pass list, and its Out of scope line points to `## Open decisions` for a whole-body checksum on an unbounded body, not validated until then, as D14 and Open items 2 of `smithy-nupp-rewrite-design-http` hand off; it also designs the event signer of an auth scheme, Smithy-Java's `AuthScheme.eventSigner`, as the `Not designed here:` line of `smithy-nupp-rewrite-design-contracts` hands off.
- [ ] `smithy-nupp-rewrite-level-2` Build level 2 (**PHASE**)
  - [ ] `smithy-nupp-rewrite-designs-2` Design level 2 (**PARALLEL**)
    - [ ] `smithy-nupp-rewrite-design-codegen` Write the code generator core design note and its stubs
      - Implements: AR2.1
      - Adds: `rewrite/design/codegen.md`, `smithy.codegen`, `packages/smithy-codegen/`, `scripts/depcheck/rules/smithy-codegen.txt`
      - Depends on spec: `smithy-nupp-rewrite-design-core-model`
      - Uses: `smithy.model`, `smithy.schema`
      - The note designs the symbol provider, type lowering and schema emission, and the commit lands their stubs, which build.
  - [ ] `smithy-nupp-rewrite-code-2` Build the designed packages and the oracle runner (**PARALLEL**)
    - [ ] `smithy-nupp-rewrite-design-codegen-code` Build the codegen design's package
      - Implements: AR2.1
      - Changes `packages/smithy-codegen/src/`
      - Uses: `smithy.codegen`
      - Every stub of the codegen note has its body, and a second generator run is byte identical.
    - [ ] `smithy-nupp-rewrite-build-oracle-runner` Build the oracle runner
      - Implements: AR11.1
      - Adds: `smithy.conformance`, `packages/smithy-conformance/`, `scripts/depcheck/rules/smithy-conformance.txt`
      - Changes `packages/smithy-conformance/surface.json`, `packages/smithy-conformance/corpus/segment.json`, `packages/smithy-conformance/src/smithy/conformance/cases.nupp`, `packages/smithy-conformance/src/smithy/conformance/corpus.nupp`, `packages/smithy-conformance/src/smithy/conformance/runner.nupp`, `packages/smithy-conformance/tests/corpustest.nupp`, `packages/smithy-conformance/tests/invokertest.nupp`, `packages/smithy-conformance/tests/runnertest.nupp`, `packages/smithy-conformance/tests/segmenttest.nupp` and `packages/smithy-conformance/tests/helpers/oraclehelpers/invoker.nupp`: starts from the runner, corpus and invoker changes of draft pull request 102 at `54169779b246923957980fed4211bd54db9b2f81`.
      - Door: one-way: the oracle runner's exports become public API that tests import, and cannot change inside a major version.
      - Depends on spec: `smithy-nupp-rewrite-design-core-schema`
      - Depends on spec: `smithy-nupp-rewrite-design-http`
      - Changes `packages/smithy-model/src/smithy/model/node.nupp`, `packages/smithy-model/src/smithy/model/knowledgeindex.nupp` and `packages/smithy-model/tests/modeltest.nupp`: the `smithy.model` follow-ups the review of pull request 109 left: `Node.from` refuses NaN and infinity, and `modeltest` adds a nested cycle (`/b/a`) and an array cycle (`/0`), as D1 of `smithy-nupp-rewrite-design-core-model` states; `OperationIndex.errors` lists a repeated error ID once, in the operation's and the service's lists, as its D3 states; and `knowledgeindex.nupp` imports `ShapeId` once, a code cleanup no row states. Those D1 and D3 rows are this task's acceptance, not the acceptance of that spec's ticked tasks.
      - Uses: `smithy.model`, `smithy.schema`, `smithy.http`, `smithy.retry`, `JsonCodec` in `packages/smithy-codec/src/smithy/codec/json.nupp`
      - The runner reads a pass list per oracle, reports each case off the list without failing and imports neither side; each test that calls it supplies the invoker that drives the case through the dynamic client and the one pipeline; and `conformancetest/modelValidationFiles` puts the model validation files on the pass list, vendored into `packages/smithy-model/tests/errorfiles/smithy/` at `981f95a2cae567752b70749c1f04502c076a7a63` with a manifest of each file's source path and SHA-256, each structural case run through the `ModelAssembler` the dynamic client loads with and compared on event ID, severity and shape ID, as Open items 1 of `smithy-nupp-rewrite-design-core-model` hands off; and `conformancetest/documentTypeCases` puts the `shared/schema-serde/new-document-type-test-cases.json` cases on the pass list through the landed `Document` and the JSON codec, as Open items 1 of `smithy-nupp-rewrite-design-core-schema` hands off; and `conformancetest/retryCases` puts the `shared/new-retries.md` SEP cases on the pass list through the retry strategies `smithy-nupp-rewrite-build-retries` lands, with a fake clock; and the pass lists, `conformancetest/passLists` and the vectors' fetch and offline manifest check follow D4 and D5 of the foundation design note, as its Open items 2 hands off.
  - [ ] `smithy-nupp-rewrite-builds-2` Build the rows of level 2 (**PARALLEL**)
    - [ ] `smithy-nupp-rewrite-build-codecs-json` Build the JSON codec to its protocol tests
      - Implements: AR4.2
      - Adds: `smithy.codec`, `packages/smithy-codec/`, `scripts/depcheck/rules/smithy-codec.txt`
      - Door: one-way: the codec helpers and the JSON codec become public API that every codec imports, and cannot change inside a major version.
      - Depends on spec: `smithy-nupp-rewrite-design-core-schema`
      - Uses: `smithy.schema`, `smithy.model`
      - The JSON cases of the restJson1 protocol tests are on the pass list and pass, and the codec helpers hold the one timestamp bound every codec checks, as Open items 2 of `smithy-nupp-rewrite-design-core-schema` hands off.
    - [ ] `smithy-nupp-rewrite-build-jmespath` Build the JMESPath evaluator
      - Implements: AR9.1
      - Adds: `smithy.jmespath`, `packages/smithy-jmespath/`, `scripts/depcheck/rules/smithy-jmespath.txt`
      - Depends on spec: `smithy-nupp-rewrite-design-core-schema`
      - Uses: `smithy.schema`
      - The JMESPath compliance cases pass over documents, and the package is internal.
- [ ] `smithy-nupp-rewrite-design-band-5` Write the AWS shared, dynamic client, mock and generated clients specs (**PARALLEL**) (**PHASE**)
  - [ ] `smithy-nupp-rewrite-design-aws-shared` Write the AWS shared behavior design spec and its stubs
    - Writes spec: `specs/todo/sdk-rewrite/smithy-nupp-rewrite-design-aws-shared.md`
    - Implements: AR6.3
    - Changes `packages/smithy-aws/src/smithy/aws/init.nupp` and `scripts/depcheck/rules/smithy-aws.txt`: keeps the shared settings and profile file in the landed package.
    - Door: one-way: the shared AWS settings and profile file become public API, and cannot change inside a major version.
    - Uses: `smithy.auth`, `smithy.endpoints`, `smithy.credentials`, `smithy.schema`, `smithy.http`, `smithy.retry`
    - The spec designs the shared configuration sources and precedence, the user agent, invocation ID and customization claims, and the PR lands their stubs, which build.
  - [ ] `smithy-nupp-rewrite-design-dynamic-client` Write the dynamic client design spec and its stubs
    - Writes spec: `specs/todo/sdk-rewrite/smithy-nupp-rewrite-design-dynamic-client.md`
    - Implements: AR8.1
    - Adds: `smithy.dynamic`, `packages/smithy-dynamic/`, `scripts/depcheck/rules/smithy-dynamic.txt`
    - Door: one-way: the dynamic client becomes public API that applications import, and cannot change inside a major version.
    - Uses: `smithy.model`, `smithy.schema`, `smithy.client`, `smithy.endpoints`, `smithy.http`, `smithy.codec`
    - The spec covers DC-1 to DC-58 by case ID and the DYNAMIC_CLIENT metric, and the PR lands its stubs, which build; it also makes the endpoint rules resolver of `smithy.endpoints.rules` the dynamic client's default in place of the landed decision-tree resolver, as the `Not designed here:` line of `smithy-nupp-rewrite-design-endpoints` hands off.
  - [ ] `smithy-nupp-rewrite-design-mock` Write the mock plugin design spec and its stubs
    - Writes spec: `specs/todo/sdk-rewrite/smithy-nupp-rewrite-design-mock.md`
    - Implements: AR10.2
    - Adds: `smithy.mock`, `packages/smithy-mock/`, `scripts/depcheck/rules/smithy-mock.txt`
    - Door: one-way: the mock plugin's entry point, options, result values and recorded requests become public API that applications' tests import, and cannot change inside a major version.
    - Uses: `smithy.client`, `smithy.serverprotocol`, `smithy.model`, `smithy.schema`, `smithy.http`
    - The spec designs the mock with no code generation beyond the client's, and the PR lands its stubs, which build.
  - [ ] `smithy-nupp-rewrite-design-generated-clients` Write the generated clients design spec and its stubs
    - Writes spec: `specs/todo/sdk-rewrite/smithy-nupp-rewrite-design-generated-clients.md`
    - Implements: AR9.1, AR5.2
    - Adds: `smithy.clientgen`, `packages/smithy-clientgen/`, `scripts/depcheck/rules/smithy-clientgen.txt`, `scripts/codegen.sh`
    - Door: one-way: the `scripts/codegen.sh` command, its arguments and its manifest format become the interface users generate clients with, and cannot change inside a major version; the generator packages stay internal.
    - Uses: `smithy.codegen`, `smithy.client`, `smithy.endpoints`, `smithy.schema`
    - The spec designs the client generator, its command, the generated resolver and the schema form, and the PR lands their stubs, which build; the generated resolver is built from the expressions the endpoint rules resolver compiles and proved by `endpointstest/differential` against it, within the size budget and with speed evidence, as Open items 1 of `smithy-nupp-rewrite-design-endpoints` hands off.
- [ ] `smithy-nupp-rewrite-level-3` Build level 3 (**PHASE**)
  - [ ] `smithy-nupp-rewrite-builds-3` Build the rows of level 3 (**PARALLEL**)
    - [ ] `smithy-nupp-rewrite-build-codecs-cbor-xml` Build the CBOR and XML codecs to their protocol tests
      - Implements: AR4.2
      - Adds: `smithy.cbor`, `packages/smithy-cbor/`, `scripts/depcheck/rules/smithy-cbor.txt`, `smithy.xml`, `packages/smithy-xml/`, `scripts/depcheck/rules/smithy-xml.txt`
      - Door: one-way: `smithy.cbor`: the CBOR codec becomes public API, and cannot change inside a major version; `smithy.xml`: the XML codec becomes public API, and cannot change inside a major version.
      - Uses: `smithy.codec`, `smithy.schema`
      - The rpcv2Cbor decode cases of the SEP, the XML cases of the restXml protocol tests and the XML line ending cases are on the pass list and pass.
    - [ ] `smithy-nupp-rewrite-build-aws-endpoints` Build the AWS endpoint functions and partitions
      - Implements: AR6.3
      - Adds: `smithy.awsendpoints`, `packages/smithy-awsendpoints/`, `scripts/depcheck/rules/smithy-awsendpoints.txt`
      - Door: one-way: `AwsRulesExtension`, which AWS clients and the dynamic client register in the function library, becomes public API, and cannot change inside a major version; the functions and built-ins stay internal.
      - Depends on spec: `smithy-nupp-rewrite-design-endpoints`
      - Uses: `smithy.endpoints`, `smithy.schema`
      - The AWS endpoint tests and the account ID mode cases pass through the one function library.
    - [ ] `smithy-nupp-rewrite-note-async` Prove bounded, cancel-safe concurrency with its design note
      - Implements: AR3.3
      - Changes `packages/smithy-client/src/`: the package doc holds the note.
      - Depends on spec: `smithy-nupp-rewrite-design-core-client`
      - Uses: `smithy.client`
      - Tests prove bounded concurrent calls, cancellation that interrupts backoff and transmission and leaves nothing running, and backpressure, through the one pipeline; the row adds no package.
    - [ ] `smithy-nupp-rewrite-build-server-protocols-base` Build the server protocols' internal shared base
      - Implements: AR10.1
      - Adds: `smithy.serverbase`, `packages/smithy-serverbase/`, `scripts/depcheck/rules/smithy-serverbase.txt`
      - Depends on spec: `smithy-nupp-rewrite-design-server-protocol`
      - Depends on spec: `smithy-nupp-rewrite-design-bindings`
      - Uses: `smithy.serverprotocol`, `smithy.binding`, `smithy.codec`, `smithy.schema`, `smithy.http`, `smithy.model`
      - The base serializes outputs and modeled errors, maps an unmodeled error to the internal failure and a serialization error to the malformed-request error, holds the server direction of binding and adds no public export.
- [ ] `smithy-nupp-rewrite-level-4` Build level 4 (**PHASE**)
  - [ ] `smithy-nupp-rewrite-builds-4` Build the rows of level 4 (**PARALLEL**)
    - [ ] `smithy-nupp-rewrite-trimmed-client` Prove the trimmed client in pull request CI
      - Implements: AR9.2
      - Adds: `packages/smithy-clientgen/tests/trimmed/`
      - Depends on spec: `smithy-nupp-rewrite-design-generated-clients`
      - Uses: `smithy.clientgen`
      - A client built from a two-operation projection carries no operation, schema or resolver outside it, and the check runs in pull request CI.
    - [ ] `smithy-nupp-rewrite-build-pagination-waiters` Build paginators and waiters
      - Implements: AR9.1
      - Adds: `smithy.waiter`, `packages/smithy-waiter/`, `scripts/depcheck/rules/smithy-waiter.txt`
      - Changes `packages/smithy-client/src/smithy/client/paginator.nupp`: the paginator sits in the client, as Smithy-Java's sits in its client core.
      - Door: one-way: the waiter exports and the client's paginator become public API, and cannot change inside a major version.
      - Depends on spec: `smithy-nupp-rewrite-design-core-client`
      - Uses: `smithy.client`, `smithy.jmespath`, `smithy.schema`
      - Tests prove the paginated and waitable trait behavior through the one pipeline, with cancellation and bounded loops.
    - [ ] `smithy-nupp-rewrite-build-sigv4-signer` Build the internal SigV4 and SigV4a signers to their signing vectors
      - Implements: AR6.2
      - Adds: `smithy.sigv4signer`, `packages/smithy-sigv4signer/`, `scripts/depcheck/rules/smithy-sigv4signer.txt`
      - Changes `packages/smithy-aws/src/smithy/aws/sigv4.nupp`: moves `SigV4Signer` into `packages/smithy-sigv4signer/src/smithy/sigv4signer/sigv4.nupp`, which takes an internal `SigningParameters` record instead of reading the settings keys, and adds `packages/smithy-sigv4signer/tests/sigv4test.nupp` and `packages/smithy-sigv4signer/tests/fixtures/sigv4.json` from draft pull request 102's `packages/smithy-aws/tests/` files; `packages/smithy-aws/surface.json` lists no SigV4 name, so it does not change.
      - Depends on spec: `smithy-nupp-rewrite-design-contracts`
      - Depends on spec: `smithy-nupp-rewrite-design-credential-chain`
      - Uses: `smithy.auth`, `smithy.credentials`, `smithy.http`, `smithy.schema`
      - The signer starts from draft pull request 102 at `54169779b246923957980fed4211bd54db9b2f81`, every signing vector is on the pass list and passes, and the package adds no public export.
    - [ ] `smithy-nupp-rewrite-build-protocols-binding` Build the HTTP binding client protocol base
      - Implements: AR4.2
      - Adds: `smithy.clientbinding`, `packages/smithy-clientbinding/`, `scripts/depcheck/rules/smithy-clientbinding.txt`
      - Moves `packages/smithy-binding/src/smithy/binding/protocol.nupp` and `packages/smithy-binding/tests/protocoltest.nupp` into `packages/smithy-clientbinding/`, and changes `packages/smithy-binding/src/smithy/binding/init.nupp`, `packages/smithy-binding/surface.json`, `packages/smithy-binding/nupp.lua`, `scripts/depcheck/rules/smithy-binding.txt`, `packages/smithy-aws/src/smithy/aws/restjson.nupp`, which then requires `smithy.clientbinding.protocol`, `packages/smithy-aws/nupp.lua`, `packages/smithy-conformance/nupp.lua`, `services/slice/nupp.lua`, `scripts/bootstrap.sh`, `scripts/check-all.sh` and `scripts/test-bootstrap.sh`, with the new package's roots: the landed client protocol part, `HttpBindingClientProtocol` and `HttpBindingErrorFactory`, leaves `smithy.binding`, whose rules file then drops `smithy.client` and `smithy.endpoints`.
      - Door: one-way: the HTTP binding client protocol base becomes public API that client protocols extend, and cannot change inside a major version.
      - Depends on spec: `smithy-nupp-rewrite-design-bindings`
      - Depends on spec: `smithy-nupp-rewrite-design-core-client`
      - Uses: `smithy.binding`, `smithy.client`, `smithy.schema`, `smithy.http`, `smithy.codec`
      - The restJson1 protocol tests that a test protocol on the binding base can run pass through the one pipeline, with the bindings the landed serializer leaves outside, `httpPrefixHeaders`, `httpQueryParams`, `httpPayload`, `httpResponseCode`, greedy labels and list headers, as the `Not designed here:` line of `smithy-nupp-rewrite-design-bindings` hands off.
    - [ ] `smithy-nupp-rewrite-build-server-protocols-impl` Build the rpcv2Cbor and AWS server protocols to their server-side tests
      - Implements: AR10.1
      - Adds: `smithy.serverprotocols`, `packages/smithy-serverprotocols/`, `scripts/depcheck/rules/smithy-serverprotocols.txt`, `smithy.awsserver`, `packages/smithy-awsserver/`, `scripts/depcheck/rules/smithy-awsserver.txt`
      - Depends on spec: `smithy-nupp-rewrite-design-streaming`
      - Uses: `smithy.serverbase`, `smithy.serverprotocol`, `smithy.cbor`, `smithy.xml`, `smithy.eventstream`, `smithy.codec`, `smithy.schema`, `smithy.http`
      - Every rpcv2Cbor, restJson1, awsJson1_0, awsJson1_1, awsQuery, ec2Query and restXml protocol test that applies to servers is on the pass list and passes, and the packages add no public export.
- [ ] `smithy-nupp-rewrite-segment-checkpoint` Finish levels 0 to 4 and check the segment (**PHASE**)
  - Depends on spec: `smithy-nupp-rewrite-design-dynamic-client`
  - Depends on spec: `smithy-nupp-rewrite-design-mock`
  - Depends on spec: `smithy-nupp-rewrite-design-aws-shared`
  - Uses: none
  - Adds `rewrite/validation/segment.md`
  - `rewrite/validation/segment.md` meets every coherence and segment criterion of the stage guide and of the segment section.
- [ ] `smithy-nupp-rewrite-level-5` Build level 5 (**PHASE**)
  - [ ] `smithy-nupp-rewrite-builds-5` Build the rows of level 5 (**PARALLEL**)
    - [ ] `smithy-nupp-rewrite-build-protocols-rpcv2` Build rpcv2Cbor to its protocol tests
      - Implements: AR4.2
      - Adds: `smithy.rpcv2`, `packages/smithy-rpcv2/`, `scripts/depcheck/rules/smithy-rpcv2.txt`
      - Door: one-way: the rpcv2Cbor client protocol becomes public API, and cannot change inside a major version.
      - Uses: `smithy.client`, `smithy.clientbinding`, `smithy.cbor`, `smithy.eventstream`, `smithy.schema`, `smithy.http`, `smithy.codec`
      - Every rpcv2Cbor protocol test is on the pass list and passes through the one pipeline.
    - [ ] `smithy-nupp-rewrite-build-protocols-aws` Build the AWS client protocols to their protocol tests
      - Implements: AR4.2
      - Adds: `smithy.awsclient`, `packages/smithy-awsclient/`, `scripts/depcheck/rules/smithy-awsclient.txt`
      - Moves `packages/smithy-aws/src/smithy/aws/restjson.nupp` to `packages/smithy-awsclient/src/smithy/awsclient/restjson.nupp`, `packages/smithy-aws/tests/restjson1test.nupp` to `packages/smithy-awsclient/tests/restjson1test.nupp` and `packages/smithy-aws/tests/fixtures/restjson1.json` to `packages/smithy-awsclient/tests/fixtures/restjson1.json`
      - Changes `packages/smithy-aws/surface.json`, `packages/smithy-aws/src/smithy/aws/init.nupp` and `packages/smithy-conformance/tests/helpers/oraclehelpers/invoker.nupp`: drops `RestJsonClientProtocol` from `smithy.aws`, and points the imports of the invoker and the moved `restjson1test.nupp` at `smithy.awsclient`.
      - Door: one-way: the AWS client protocols and the region setting become public API that AWS clients import, and cannot change inside a major version.
      - Depends on spec: `smithy-nupp-rewrite-design-aws-shared`
      - Depends on spec: `smithy-nupp-rewrite-design-bindings`
      - Uses: `packages/smithy-aws/`, `smithy.awsendpoints`, `smithy.client`, `smithy.clientbinding`, `smithy.xml`, `smithy.eventstream`, `smithy.credentials`, `smithy.codec`, `smithy.schema`, `smithy.http`, `smithy.auth`, `smithy.endpoints`
      - Every restJson1, awsJson1_0, awsJson1_1, awsQuery, ec2Query and restXml protocol test is on the pass list and passes through the one pipeline, and the SEP selection matrix passes.
    - [ ] `smithy-nupp-rewrite-build-aws-mock` Build the AWS mock server protocol hand-off
      - Implements: AR10.2
      - Adds: `smithy.awsmock`, `packages/smithy-awsmock/`, `scripts/depcheck/rules/smithy-awsmock.txt`
      - Door: one-way: the one function that hands the mock its server protocols becomes public API, and cannot change inside a major version.
      - Depends on spec: `smithy-nupp-rewrite-design-mock`
      - Uses: `smithy.mock`, `smithy.awsserver`, `smithy.serverprotocols`, `smithy.serverprotocol`
      - A queued output and a queued modeled error of an awsJson1_0 operation and of an awsQuery operation come back through their server protocols as an equal value and the modeled error.
- [ ] `smithy-nupp-rewrite-level-6` Build level 6 (**PHASE**)
  - [ ] `smithy-nupp-rewrite-builds-6` Build the rows of level 6 (**PARALLEL**)
    - [ ] `smithy-nupp-rewrite-build-sigv4` Build the SigV4 and SigV4a auth schemes and settings
      - Implements: AR6.2
      - Adds: `smithy.sigv4`, `packages/smithy-sigv4/`, `scripts/depcheck/rules/smithy-sigv4.txt`
      - Door: one-way: `SigV4AuthScheme`, `SigV4aAuthScheme`, `SigV4Settings` and `SigV4aSettings` become public API that AWS clients are configured with, and cannot change inside a major version.
      - Moves `packages/smithy-aws/src/smithy/aws/sigv4.nupp`, which then holds `SigV4Settings` and `SigV4AuthScheme`, to `packages/smithy-sigv4/src/smithy/sigv4/sigv4.nupp`; the scheme and settings start from `task/90` at `54169779b246923957980fed4211bd54db9b2f81`.
      - Changes `packages/smithy-conformance/tests/helpers/oraclehelpers/invoker.nupp`: points its `smithy.aws.sigv4` import at `smithy.sigv4`.
      - Uses: `smithy.sigv4signer`, `smithy.awsclient`, `smithy.auth`, `smithy.client`, `smithy.credentials`, `smithy.schema`, `smithy.http`
      - Every signing vector passes through the one pipeline with the schemes, which fill the signer's parameters from the settings; the MRAP, S3 Express and Outposts presigned URL cases stay off the pass list with the reason that no presigner is in scope; and no export names a signer.
    - [ ] `smithy-nupp-rewrite-build-test-services` Generate the slice and AWS slice test clients
      - Implements: AR9.1, AR12.1
      - Adds: `services/slice`, `services/slice/`, `scripts/depcheck/rules/services-slice.txt`, `services/awsslice`, `services/awsslice/`, `scripts/depcheck/rules/services-awsslice.txt`, `packages/smithy-clientgen/tests/protocols/`
      - Depends on spec: `smithy-nupp-rewrite-design-generated-clients`
      - Uses: `smithy.clientgen`, `smithy.awsclient`, `smithy.clientbinding`, `smithy.client`, `smithy.schema`, `smithy.codec`, `smithy.endpoints`, `smithy.http`, `smithy.eventstream`
      - Each internal test client regenerates byte identical, depends on the runtime by range, and runs its operations through the one pipeline; and a test in `packages/smithy-clientgen/tests/protocols/` generates a client from the protocol test service of each of the seven shipped protocols and calls one operation through it; and a slice client sends and receives an event stream with its initial message through the one pipeline, `eventstreamtest/pipelineRoundTrip`, as Open items 1 of `smithy-nupp-rewrite-design-streaming` hands off.
- [ ] `smithy-nupp-rewrite-aws-slice-checkpoint` Finish levels 5 and 6 and check the AWS slice (**PHASE**)
  - Uses: none
  - Adds `rewrite/validation/aws-slice.md`
  - `rewrite/validation/aws-slice.md` meets every coherence and AWS slice criterion of the stage guide and of the AWS slice section.
- [ ] `smithy-nupp-rewrite-level-7` Build level 7 (**PARALLEL**) (**PHASE**)
  - [ ] `smithy-nupp-rewrite-build-sigv4-s3express` Build S3 Express session auth
    - Implements: AR6.2
    - Adds: `smithy.s3express`, `packages/smithy-s3express/`, `scripts/depcheck/rules/smithy-s3express.txt`, `packages/smithy-s3express/tests/models/s3express.json`
    - Door: one-way: `S3ExpressPlugin`, which S3 clients add, becomes public API, and cannot change inside a major version; the scheme stays internal.
    - Uses: `smithy.sigv4`, `smithy.awsclient`, `packages/smithy-aws/`, `smithy.auth`, `smithy.client`, `smithy.dynamic`
    - Tests prove session creation, caching and expiry through the one pipeline over the restXml test model, and the S3 Express cases of the SEPs pass.
  - [ ] `smithy-nupp-rewrite-build-credential-sources` Build the credential and token sources
    - Implements: AR6.1
    - Adds: `smithy.awscreds`, `packages/smithy-awscreds/`, `scripts/depcheck/rules/smithy-awscreds.txt`, `packages/smithy-awscreds/models/`
    - Door: one-way: `ImdsCredentialProvider`, `ProfileAssumeRoleProvider`, `ProfileWebIdentityProvider`, `EnvWebIdentityProvider` and the SSO and login providers, which applications add to `IdentityChain`, become public API, and cannot change inside a major version; the STS resolvers stay internal.
    - Depends on spec: `smithy-nupp-rewrite-design-credential-chain`
    - Depends on spec: `smithy-nupp-rewrite-design-http`
    - Uses: `smithy.sigv4`, `smithy.dynamic`, `smithy.awsclient`, `packages/smithy-aws/`, `smithy.credentials`, `smithy.transport`, `smithy.client`, `smithy.auth`, `smithy.http`
    - The IMDS, container, web identity, assume role, SSO and login sources load through chain slots; their STS, SSO, SSO-OIDC and sign-in calls go through the dynamic client with the models bundled in `packages/smithy-awscreds/models/`, as Smithy-Java's `StsClientFactory` does, copied from `aws/api-models-aws` at `fb6d69ae26df239994b063525a94519af8ef1392` (`models/sts/service/2011-06-15/`, `models/sso/service/2019-06-10/`, `models/sso-oidc/service/2019-06-10/`, `models/signin/service/2023-01-01/`); and each credential SEP case passes.
