# Smithy Nupp segment design

This design builds the one loaded `GetItem` vertical slice that the
architecture's `## Segment` names: `DynamicClient` over
`services/slice/model/slice.json`, one `ClientPipeline`, the restJson1
protocol with the real HTTP binding, direct decision-tree endpoint
resolution, and SigV4 with a fixed identity and clock, over
`InMemoryTransport`. It follows the merged core design
(`specs/done/sdk-rewrite/smithy-nupp-rewrite-design-core.md`) and builds on
its public contracts; it never redefines them. Its contracts follow
Smithy-Java's names and shapes, and it records no departure from them.

## Requirements

1. The loaded `GetItem` SHALL run through `DynamicClient` and
   `ClientPipeline:execute`, with no step a generated client would skip or
   replace, and SHALL use only the symbols that call reaches (AR3.1, AR5.1).
2. Each call SHALL serialize once and make one attempt that resolves the
   endpoint, selects the auth scheme, resolves the identity and signs after
   the endpoint is final, sends and deserializes, in that order (AR3.2).
3. Routing to the URI, query and headers SHALL wrap the payload codec, with
   no route kept outside the schema (AR4.1).
4. `smithy.client`, `smithy.binding` and `smithy.dynamic` SHALL name no AWS
   type; SigV4 SHALL live in `smithy.aws` behind the generic `Signer` and
   `AuthScheme` contracts (AR4.2).
5. The transport SHALL be handed to the client at construction through its
   `ClientConfig` and closed when the client closes, and every response the
   pipeline receives SHALL be closed exactly once on success, modeled
   error, failure and cancellation (AR6.1, AR6.2).
6. A failure SHALL be an `SdkError` value whose fields hold no body, header,
   credential, signature or full URL (AR6.2).
7. The segment scopes SHALL run through the core oracle runner over the
   `DynamicClient` binding before the binding and SigV4 leaves land, and
   every leaf SHALL pass `Smithy Nupp` with the pinned compiler (AR1.1,
   AR8.1, AR8.2).

## Scope

This design owns the segment slice of the areas the call crosses, and no
area in full. Each full-area owner is unchanged from the architecture's
`## Major component contracts`:

| Area slice | Here | Full-area owner |
| --- | --- | --- |
| `client-execution-pipeline` | `ClientConfig`, `ClientCall`, `ClientPipeline`, `SdkError`, `Context` (§D2) | client design |
| `auth-signing`, `identity-credentials` contracts | `smithy.client.auth` (§D3) | provider design |
| `http-bindings-schema-extensions` | `HttpBinding`, `RequestSerializer`, `ResponseDeserializer` (§D4) | binding design |
| `auth-signing` for SigV4 | `smithy.aws.sigv4` (§D5) | provider design |
| `dynamic-clients` | `DynamicClient` and its loaded views (§D6) | dynamic design |
| `endpoint-resolution` | the slice's ruleset through the landed `DecisionTreeEndpointResolver` (§D6) | endpoints design |
| `testing-conformance` | the oracle binding and the segment corpus (§D7) | core design |

Reference mappings R3, R4, R6 and R9 are proved here for the slice. Runtime
roles: protocol (core's `ClientProtocol`), endpoint resolver (landed
`EndpointResolver`), auth scheme, identity resolver, signer and transport
(landed `HttpTransport`). The auth scheme resolver role is not reached: the
call uses the operation's own auth schemes, and the client design adds
`AuthSchemeResolver`. No schema-extension family is added: the binding
design adds the two HTTP binding families, and until then `HttpBinding`
reads the traits on each call (§D4).

Out of scope, as the architecture says: retries, interceptors, request
overrides, configuration sources and precedence, native networking,
credential sources and the provider chain, endpoint bytecode, AWS endpoint
functions, session credentials, presigning, streaming bodies, pagination,
waiters, generated clients and publication.

### D1 The traced request

The design is traced on one call. Every later section names the step it
owns.

1. A caller loads `services/slice/model/slice.json` and builds a
   `ClientConfig` that takes an `InMemoryTransport`, holds a
   `SigV4AuthScheme("slice")` and a `StaticIdentityResolver` of an
   `AwsCredentialsIdentity`, a `Context` with `SigV4Settings.REGION`
   `us-east-1` and a fixed `SigV4Settings.CLOCK`, and the built-in
   `SDK::Endpoint` `https://slice.example`. `DynamicClient.create` takes the
   config, selects restJson1 through a `ProtocolRegistry`, builds the
   decision-tree resolver from the service's ruleset, moves the config's
   transport into the `ClientPipeline` constructor, and keeps the
   config's other settings (§D2, §D6).
2. `call("GetItem", input)` with `{id = "a b", version = 3, requestId =
   "r-1"}` coerces the input to `GetItemInput` and builds a `ClientCall`
   (§D6).
3. `ClientPipeline:execute` serializes through the protocol against an
   unresolved endpoint; the protocol's `HttpBinding` routes the label, the
   query member and the header member, and writes no body (§D2, §D4).
4. The attempt resolves `https://slice.example` from the ruleset, selects
   `aws.auth#sigv4` from the operation's auth schemes, resolves the fixed
   identity, sets the endpoint, and signs (§D2, §D5).
5. The transport returns the scripted response. On `200` the protocol
   reads `GetItemOutput` into the operation's output builder; on `404` with
   `X-Amzn-Errortype: ItemNotFound` it returns a `ProtocolFailure` with the
   matched schema, which the pipeline turns into an `SdkError` of category
   `modeled` (§D2).
6. The pipeline closes the response once and returns. The caller's
   `DynamicClient:close` closes the pipeline and its transport (§D2).

## Files

| Path | Holds | Lands with |
| --- | --- | --- |
| `packages/smithy-schema/src/smithy/schema/context.nupp` (moved from `smithy.client` by `smithy-nupp-rewrite-design-core-schema`) | stub | spec |
| `packages/smithy-client/src/smithy/client/auth.nupp` | stub | spec |
| `packages/smithy-client/src/smithy/client/pipeline.nupp` | stub | spec |
| `packages/smithy-binding/src/smithy/binding/httpbinding.nupp` | stub | spec |
| `packages/smithy-aws/src/smithy/aws/sigv4.nupp` | stub | spec |
| `packages/smithy-dynamic/src/smithy/dynamic/client.nupp` | stub | spec |
| `packages/smithy-dynamic/tests/stubtest.nupp` | build | spec |
| `services/slice/model/slice.json` | model | spec |
| `packages/smithy-model/tests/fixtures/valid/slice.json` | build | spec |
| `packages/smithy-model/tests/golden/slice.shapes.txt` | build | spec |
| `packages/smithy-conformance/corpus/segment.json` | oracle | `smithy-nupp-rewrite-segment-oracle-binding` |

The model companion is Smithy JSON AST, the only model input the
architecture's `## Components` allows; the repository cannot load or
validate a `.smithy` IDL file. So the architecture task's acceptance line
and #29, which say `.smithy` model companions, are stale wording, and a
follow-up spec fix of the architecture corrects it after this design
merges. This PR adds `smithy.rules#endpointRuleSet` to the slice's
service: one required `SDK::Endpoint` parameter and one rule whose endpoint
URL is that parameter, the smallest ruleset that resolves with the landed
standard function table. The provider design adds the regional rules and
`aws.partition`. The model-test fixture is the same bytes, as
`loadsSliceAndPrelude` requires, and the golden gains the trait's line.

`stubtest.nupp` exists so `smithy-dynamic`'s `test` command has a case while
its source is a stub; the dynamic-client task replaces it. No stub module is
exported from its package's `init.nupp` until its task wires it, so the
landed `surface.json` files do not change in this PR, and `smithy-dynamic`
has no `init.nupp` and no `surface.json` yet.

## Symbols and signatures

Each stub file gives the signatures; the prose here gives behavior that a
signature cannot. Every stub body fails with `unimplemented: <task-id>`. A
stub that takes an owner releases it with `@unsafe own.release` before it
fails, since the pinned compiler requires every path of a consuming
function to discharge its owners (NUPP2603); the task replaces that body.

### D2 Client pipeline and context

`smithy.client.context`: `Context` and `ContextKey<T>`, Smithy-Java's
`Context` and `Context.Key`. Nupp has no nested type, so `Context.Key` is
`ContextKey`, and `Context.key(name)` makes one, as in Smithy-Java. A key
compares by identity, so its owner makes it once, as `SigV4Settings` does.

`smithy.client.pipeline`: `SdkErrorCategory`, `SdkError`, `ClientConfig`,
`ClientCall` and `ClientPipeline`, after Smithy-Java's client-core
`ClientConfig`, `ClientCall` and `ClientPipeline`. `SdkError` is the one
value that stands for Smithy-Java's `CallException` and `ModeledException`,
since a Nupp failure is a returned value, not a thrown type.

`ClientConfig` holds the transport, as Smithy-Java's `ClientConfig` does:
its `transport` field is an owner, so a config is an owner too. Its
constructor takes the transport and the other settings, an omitted one
keeping its default, and returns the config as an owner whose cleanup is
`ClientConfig:close`, as the landed constructor in
`packages/smithy-client/src/smithy/client/pipeline.nupp` states;
`ClientConfig:close` closes a transport no client took. Smithy-Java builds
the config with a `Builder` and gives it no `close`. The pinned compiler
types a record built from its fields by the concrete transport's cleanup, so
no parameter typed `ClientConfig` accepts one that holds a concrete
transport, such as a test transport; only a constructor that states the
owner makes every config one type, as decision D15 records. The transport's
cleanup function is private to `smithy.client.pipeline`, so only
`ClientConfig:close` and `ClientPipeline:close` end a transport. A caller
that names the owner type imports the `ClientConfig` type from
`smithy.client.pipeline`, since the root's type alias does not carry
`ClientConfig.close` at the pin. A type import brings no value (NUPP2105),
and one import pattern cannot name `ClientConfig` twice (NUPP2006), so a
caller that also builds a config imports the value in a second import. The
client moves that transport into the `ClientPipeline` constructor, which
takes Smithy-Java's `(protocol, transport)` arguments, and
`ClientPipeline:close` closes it. Smithy-Java also has a static
`ClientPipeline.of` that checks the two are compatible; the pinned compiler
lets only a constructor return an owner whose cleanup is a method
(NUPP2131), so Nupp has the constructor only, as decision D14 records. The
check is not needed while both are HTTP-only: `ClientProtocol` builds an
`http.HttpRequest` and the transport is an `HttpTransport`, so a mismatched
pair does not type-check. `ClientCall` carries the operation, the input and
the client's settings the pipeline reads, the endpoint resolver and
parameters, the supported auth schemes, the identity resolvers, the context
and the type registry, as Smithy-Java's `ClientCall` carries them; the
client design adds the ones a request override resolves.
`endpointParameters` and `endpointBuiltIns` keep the landed
`EndpointResolverParams` names, where Smithy-Java passes them as context
keys.

`ClientPipeline`'s protocol and transport are private fields, as
Smithy-Java's are `private final`, so no holder can send around `execute`
or replace or close the transport. `ClientCall`'s fields are private to
its module, as Smithy-Java's `ClientCall` fields are package-private; its
constructor takes them, and only the pipeline reads them. `ClientConfig`'s
fields are read-only, as Smithy-Java's have public getters and no setters.
`execute` is the architecture's name for Smithy-Java's `send`, which is
package-private in Smithy-Java's package-private `ClientPipeline`; the
architecture makes the pipeline the one public path (D3).

`execute` makes one attempt. The retry loop, retry tokens and interceptors
belong to the client design, which adds them inside `execute` without
changing its signature. As in Smithy-Java, the input is serialized once,
before the attempt, against an unresolved endpoint, and the attempt applies
the resolved one with `ClientProtocol:setServiceEndpoint`, so a later retry
loop re-resolves and re-signs the request actually sent. The pipeline
composes `TypeRegistry.compose(operation:errorRegistry(), typeRegistry)` and
passes it to `deserializeResponse`, as the core's §D6 requires.

`SdkError` categories map one to one onto the failing step in
`## Algorithms`. `modeled` carries the core's `ProtocolFailure` `schema`,
`value`, `document`, `code` and `requestId`; `service` carries `code`,
`requestId` and `httpStatus` with no schema. A `ProtocolFailure` with a
`parseError` and a schema is `modeled` with the reason
`error body does not read into the error`; one with a `parseError` and no
schema is `deserialization`. `operation` is the operation's name.

### D3 Auth and identity contracts

`smithy.client.auth`: `Identity`, `IdentityResult`, `IdentityResolver`,
`StaticIdentityResolver`, `Signer`, `SignResult`, `AuthException` and
`AuthScheme`, with Smithy-Java's auth-api and client-auth-api names and
methods: `identityType` and `resolveIdentity`; `sign`; `schemeId`,
`identityResolver`, `signer`, `getSignerProperties` and
`getIdentityProperties`. `StaticIdentityResolver`, with private fields and
a constructor of an identity type and an identity, is the resolver
Smithy-Java's `IdentityResolver.of` returns. Two forms are the Nupp
spelling of the same contract: `identityType` returns a type name text,
since Nupp has no class value, and `sign` returns its `AuthException` as a
value beside the `SignResult`, as every Nupp failure is returned.

The call reaches no `AuthSchemeResolver`: the pipeline takes the options
Smithy-Java's default resolver gives, one per `effectiveAuthSchemes()`
entry in order, or `smithy.api#noAuth` when the list is empty, with no
property overrides. `smithy.api#noAuth` is always supported, with no
identity and no signing, as Smithy-Java's `NoAuthAuthScheme`; so the core
corpus's operations, which declare no auth, run through the same pipeline.
The client design adds `AuthSchemeResolver`, its params and
`AuthSchemeOption` with their property overrides.

### D4 HttpBinding

`smithy.binding.httpbinding`: `HttpBinding`, `RequestSerializer` and
`ResponseDeserializer`, Smithy-Java's http-binding classes with their
method names: `requestSerializer()` and `responseDeserializer()`; the
serializer's `operation`, `payloadCodec`, `payloadMediaType`, `shapeValue`,
`endpoint`, `omitEmptyPayload` and `serializeRequest`; the deserializer's
`payloadCodec`, `payloadMediaType`, `outputShapeBuilder`,
`errorShapeBuilder`, `response` and `deserialize`. Each setter returns a
new value instead of changing the receiver, so a shared value never
changes.

It replaces the core's `HttpBindingFactory` seam, as decision D9 records:
`HttpBindingFactory` is removed; `HttpBindingClientProtocol` reaches one
`HttpBinding` through `httpBinding()`, Smithy-Java's protected accessor of
its `private final HttpBinding httpBinding = new HttpBinding()`: Nupp has no
protected member, so it is an interface method, which
`RestJsonClientProtocol` answers with a module-private shared `HttpBinding`,
and the interface's `bindings` field goes; its `createRequest` and
`deserializeResponse` use the serializer and deserializer as Smithy-Java's
do, Content-Type included; `HttpBindingErrorFactory` reads errors through a
`ResponseDeserializer` from its private `httpBinding`, set by a constructor
of an optional `HttpBinding` that defaults to a new one, as Smithy-Java's
two constructors do, and its public `bindings` field goes; and
`RestJsonClientProtocol` drops its public `bindings` field and its
constructor's `bindings` argument. All three are exported on main, so this
changes merged public surface, as D15 did for `ClientConfig`.

The slice routes what `GetItem` and `ItemNotFound` use: the
`smithy.api#http` method and URI pattern, `smithy.api#httpLabel`,
`smithy.api#httpQuery` and `smithy.api#httpHeader` members, and every
other member through the codec. Encoding and formatting are pinned by
`SliceGetItemRequest` and `SliceItemNotFound` (§D7). A member with
`httpPrefixHeaders`, `httpQueryParams`, `httpPayload` or
`httpResponseCode`, a list in a header or query, or a greedy label is
outside the slice: it is a `ProtocolError` naming the member, never a
silent drop. The binding design completes them.

### D5 SigV4 slice

`smithy.aws.sigv4`: `AwsCredentialsIdentity`, `SigV4Settings`,
`SigV4Signer` and `SigV4AuthScheme`, Smithy-Java's aws-auth-api and
aws-sigv4 names. `smithy.aws` exports all but `SigV4Signer` from its root,
since Smithy-Java's `SigV4Signer` is package-private and reached through
`SigV4AuthScheme.signer()`. `SigV4Settings` holds the `SIGNING_NAME` key
and the `REGION` and `CLOCK` keys of the `RegionSetting` and `ClockSetting`
it extends in Smithy-Java, each made once with `Context.key`.
`SigV4AuthScheme`'s `schemeId` is `aws.auth#sigv4`, its private signing
name the service's `aws.auth#sigv4` trait `name`, and its
`identityResolver` the first resolver whose `identityType` is
`aws.credentials`.

`SigV4Signer:sign` signs the request's headers by the SigV4 algorithm with
the context's region, signing name and clock. As for every service but S3,
the path is encoded again for the canonical request, Smithy-Java's
`DOUBLE_URL_ENCODE` default, so `/items/a%20b` signs as `/items/a%2520b`.
Every other byte is pinned by `SliceGetItemSigned` (§D7). The identity holds
no session token in the slice. `AwsCredentialsIdentity` keeps the secret key
in a private closure and returns it from `secretAccessKey()`, as
Smithy-Java's `AwsCredentialsIdentity.secretAccessKey()` does; the signer
reads it only there. No dump of the record holds the key: a field dump, such
as an assertion's failure text, shows the closure. So `tostring`,
`string.format`, string interpolation, an error, an `SdkError` text and a
Document built over the identity never hold it. Code that calls
`secretAccessKey()`, or reads the closure with the `debug` library, can; the
signer never logs. No assertion takes an identity or a value holding one,
except `test.eq(identity, other)` run inside `pcall` and followed by a check
that the captured failure text lacks the secret.

### D6 DynamicClient and the loaded views

`smithy.dynamic.client`: `DynamicClient`, Smithy-Java's dynamic-client
`DynamicClient`. Its loaded views are the core's §D5 contract: a
module-private `DynamicOperation` that implements `ApiOperation` and a
`DynamicApiService` that implements `ApiService`, built over the loaded
model and `SchemaRegistry.fromModel`. Neither is exported, since a caller
names an operation by its name; the dynamic design decides later whether to
export them. `DynamicClient`'s fields are all private. `model` and `service`
are Smithy-Java's `private final` fields, which have no accessor; only its
`Builder` has `model()` and `service()`.

`create` and the `ClientConfig` constructor stand in for Smithy-Java's
`DynamicClient.builder()`, as the architecture's `## Implementation
language` rules out builders. `create` takes that owned config, as its
landed signature in `packages/smithy-dynamic/src/smithy/dynamic/client.nupp`
states (D15), so it owns the transport from the call. It selects the
protocol by calling `protocols:select(service, ids)` with the IDs of the
service's traits in declared order, the form the core's `ProtocolRegistry`
takes. With no `endpointResolver` in the config it parses the service's
`smithy.rules#endpointRuleSet` with `FunctionTable.standard()` and builds a
`DecisionTreeEndpointResolver`. It then moves the config's transport into
the `ClientPipeline` constructor and keeps the config's other settings in
seven private fields for each `ClientCall`. It builds
`SchemaRegistry.fromModel` once, into the private `schemaRegistry`, as
Smithy-Java builds its `SchemaConverter` once and keeps it in
`schemaConverter`. It builds the private `operationNames`, the ID of each
operation the service contains by its name, once, as Smithy-Java fills
`operationNames` from `TopDownIndex.getContainedOperations(service)`: the
service's operations and each bound resource's lifecycle operations,
operations and collection operations, through nested resources. It reads the
shapes the service names, not the model's closure, which is empty for a
model assembled with no `LoadOptions.service`. It sorts the contained
operation IDs in `ShapeId.compareTo` order, case-insensitive first, and puts
each by its name, as Smithy-Java does over `getContainedOperations`, a
`TreeSet` in that order, so when two share a name, which a service's
`rename` allows, the greatest ID wins. A model whose schemas do not build is
refused as `serialization`, with the reason "model schemas do not build". It
cannot keep the config itself: once its transport has moved, the pinned
compiler refuses to keep the partly moved record (NUPP2602). The compiler's
own fix, an optional `transport` field, is not taken, since it would let a
`ClientConfig` with no transport exist and move that failure from client
creation to the first call. Only a parameter that takes the config may move
its transport out; a config held in a local refuses the move (NUPP2602). On
a refusal `create` closes the config, and with it the transport, before it
returns the `SdkError`.

Each loaded operation's `effectiveAuthSchemes` comes from the client's
service, as Smithy-Java's `DynamicOperation.create` takes
`ServiceIndex.getEffectiveAuthSchemes(service, operation, NO_AUTH_AWARE)`:
the operation's `smithy.api#auth` value, else the service's, keeping the
schemes the service carries, in that order; else every auth trait the
service carries, by shape ID; then `smithy.api#noAuth` when the list is
empty or the operation has `smithy.api#optionalAuth`. The view does not take
`OperationSchema.auth` from the registry, which finds an operation's service
only when the service lists it directly or the model selected it, so a
resource-bound operation in a model with no selected service would get no
schemes and go unsigned. Schemes come only from the service; none is dropped
silently.

`call` finds the operation by name in `operationNames`, coerces an input
Document that is not already of the input schema with `Value.construct` and
the default `ValueLimits`, builds the `ClientCall`, and runs the pipeline.
The output is the Document the operation's `SchemaGuidedDocumentBuilder`
built.

### D7 Oracle binding and the segment corpus

The binding is a test-only invoker in
`packages/smithy-conformance/tests/helpers/`, since `smithy.conformance` may
import no client package and no package may import `smithy.conformance`. The
oracle binding lands `OperationInvoker` and `InvocationRequest` unchanged;
the SigV4 leaf adds one field to `InvocationRequest`, as the auth paragraph
below says. The core's §D4 planned to make the request's transport a
borrowed field; that would forbid handing it to a client, which owns its
transport. So the runner keeps lending the transport it owns as it does
today, and the invoker hands the `ClientConfig` an owned test-only
forwarding transport in the helpers: its `send` forwards to the runner's
transport and its `close` does nothing. The invoker closes its
`DynamicClient` normally, with no `@unsafe`, and neither a refused create, a
raise nor a cancellation closes the runner's transport early, so the runner
still reads the requests and live responses and closes it once. Production
callers hand the transport itself and close the client. The invoker's
function literal hands each request to a module-level function that creates
the client, and passes it to a function that takes it, calls the operation
and closes it: at the pinned compiler a client that `create` returns inside
a function literal is not an owner, so its `close` is refused (NUPP2602).

For each case the invoker builds a `DynamicClient` over the case's model
with a `ProtocolRegistry` of `RestJsonClientProtocol` and the built-in
`SDK::Endpoint` set to the request's endpoint, and for the segment corpus
the SigV4 fixture identity, region and clock; it calls the operation and
maps an `SdkError` to `InvocationError(category, shape, document)`, the
shape being the modeled error's ID. The same invoker replaces the core's
test-only invoker for `core.restjson1`, with an endpoint resolver that
returns the request's endpoint, since that corpus has no ruleset.
`scripts/bootstrap.sh` adds `smithy-dynamic`'s sources to
`smithy-conformance`'s test roots.

A case's auth follows Smithy-Java's harness. A protocol test case may name
an `authScheme`, a shape ID, as Smithy-Java's `HttpMessageTestCase` reads it
for request and response cases alike. The harness uses no auth when a case
names none, and otherwise that scheme
(`HttpClientRequestProtocolTestProvider.java` lines 93-95 and
`HttpClientResponseProtocolTestProvider.java` lines 97-99). So the loader
reads `authScheme` into `HttpRequestTestCase` and `HttpResponseTestCase`, the
runner hands each case's to its invoker in a new `InvocationRequest` field,
`authScheme`, and `SliceGetItemSigned` names `aws.auth#sigv4`. Smithy-Java
sets a resolver for the call; the call reaches no `AuthSchemeResolver` (§D3),
so the invoker gives its client, under each auth trait ID its service names,
a scheme that signs nothing, and under the ID the case names the scheme
itself, `SigV4AuthScheme` once the SigV4 leaf lands. A case that names none
is not signed, and a case that names `aws.auth#sigv4` is. The client design's
`AuthSchemeResolver` lets the invoker use none directly then. These are three
added trailing fields of `smithy.conformance`, each defaulting to nil, so
every caller and test that builds the records keeps working; they change
three entries of `packages/smithy-conformance/surface.json`.

`packages/smithy-conformance/corpus/segment.json` is the slice model with
`smithy.test` traits on `GetItem` and `ItemNotFound`, in the core corpus's
form, and its source metadata naming the slice model. Its cases and scopes:

| Case | Kind | Scope | Asserts |
| --- | --- | --- | --- |
| `SliceGetItemRequest` | request | `segment.restjson1-success` | method, label, query and header of the traced input, no body |
| `SliceGetItemResponse` | response | `segment.restjson1-success` | the `200` body read into `GetItemOutput` |
| `SliceItemNotFound` | error | `segment.restjson1-modeled-error` | the `404` with `X-Amzn-Errortype` read into `ItemNotFound` |
| `SliceGetItemEndpoint` | request | `segment.direct-endpoint` | the resolved host and path under an endpoint with a base path |
| `SliceGetItemSigned` | request | `segment.sigv4-fixed-identity` | with `authScheme` `aws.auth#sigv4`, `x-amz-date`, `x-amz-content-sha256` and the exact `Authorization` for the fixture identity and clock |

The fixture identity is AWS's documented example key pair, `AKIDEXAMPLE`
and its example secret, with region `us-east-1` and the clock
`2026-11-29T00:00:00Z`; they are test fixtures, never a credential source.
The signed case's `Authorization` is computed outside the repository by an
independent SigV4 implementation, named with its version in the corpus's
source metadata; official signing vectors wait on open decision U1.

Each scope is one runner run over the corpus with a `TestFilter` whose
`skip` names the corpus's other cases. Until the binding and SigV4 leaves
land, the test lists `SliceGetItemRequest`, `SliceGetItemEndpoint` and
`SliceGetItemSigned` in `expectedFailures` with the reasons
`needs HTTP binding: httpLabel` and `needs SigV4`, and registers a
test-only `aws.auth#sigv4` scheme that returns the request unsigned; each
leaf removes its entries, and the SigV4 leaf replaces the stand-in with
`SigV4AuthScheme` for the case that names it.

The other segment scopes are package tests, not corpus cases:
`segment.model-load`, `segment.schema-operation-lookup` and
`segment.dynamic-input-coercion` in `smithy-dynamic`, and
`segment.pipeline-phase-order` and `segment.cleanup-close-cancel` in
`smithy-client`. Running all nine as `assess-sdk-behavior` leaves in
`Smithy Nupp` needs the Nupp SCP backend, open decision U2; the segment
checkpoint records that, and no task substitutes package tests for it.

## Algorithms

`ClientPipeline:execute(call)`, over the pipeline's protocol and
transport and the call's settings:

1. `request, problem = protocol:createRequest(operation, input,
   Endpoint(url = "/"))`; a problem is `serialization` with the
   `ProtocolError` reason.
2. `endpoint, problem = endpointResolver:resolveEndpoint(
   EndpointResolverParams(operation = nil, input = input, clientParameters
   = endpointParameters, builtIns = endpointBuiltIns))`; a problem is
   `endpoint` with the `EndpointError` kind as reason. `ApiOperation`
   exposes no `OperationSchema`, and the slice's ruleset reads no operation
   context parameter; the endpoints design adds context and static
   parameters.
3. The options are §D3's default. Take the first that is
   `smithy.api#noAuth`, or whose scheme is in `supportedAuthSchemes` and
   whose `identityResolver(identityResolvers)` is not nil; none is `auth`
   "no supported auth scheme".
4. For a scheme: `result = resolver:resolveIdentity(
   scheme:getIdentityProperties(context))`; a result with an error is
   `identity`.
5. `request, problem = protocol:setServiceEndpoint(request, endpoint)`; a
   problem is `endpoint`.
6. For a scheme: `signed, problem = scheme:signer():sign(request,
   identity, scheme:getSignerProperties(context))`; a problem is `signing`
   with the `AuthException` message.
7. `response, problem = transport:send(request, TransportOptions())`; a
   problem is `transport` with the `TransportError` kind.
8. `value, failure = protocol:deserializeResponse(operation,
   TypeRegistry.compose(operation:errorRegistry(), typeRegistry), request,
   response)`, then close the response; `failure` maps as §D2 says.
9. Return `value`.

Steps 2 to 8 are the attempt. A cancellation raised in any step closes a
live response and propagates unchanged.

`RequestSerializer:serializeRequest()`: read the operation's `smithy.api#http`;
route each member of the shape value by its trait as §D4 says; expand the
labels into the URI pattern; join the result to the endpoint; write the
unbound members with the codec, or no body; set Content-Type to the media
type when there is a body, or always when `omitEmptyPayload` is false.
`ResponseDeserializer:deserialize()`: read the header members from the
headers, then the body with the codec into the output or error builder.

`DynamicClient.create` and `call` follow §D6 in that order of steps.

## Lifecycle and failure

The client owns its transport from construction: the `ClientConfig`
constructor takes it, the client moves it into the `ClientPipeline`
constructor, and `DynamicClient:close` closes the pipeline and with it the
transport, once. The pipeline owns each response from `send` until it closes
it in step 8, on every path; the core's `HttpErrorDeserializer` reads an
error body in full before that close. A `DynamicClient` and its pipeline
settings are immutable and may be shared by concurrent calls through a
borrow; a `ClientCall` and the attempt's request, endpoint, identity and
signed request live for one `execute`. `StaticIdentityResolver`,
`SigV4Signer`, `SigV4AuthScheme`, `HttpBinding` and its serializers hold no
mutable state.

Failures are `SdkError` values with fixed reasons; only a cancellation or a
defect raises. No `SdkError`, `IdentityResult` error or `AuthException`
holds a body, a header value, a secret, a signature or the full URL, and
`AwsCredentialsIdentity` holds its secret in a private closure (§D5).

## Integration

| Exchanged type or contract | Producer | Consumer |
| --- | --- | --- |
| `ClientProtocol`, `ProtocolRegistry`, `ProtocolFailure` | core | `ClientPipeline`, `DynamicClient` |
| `ApiOperation`, `SchemaGuidedDocumentBuilder`, `TypeRegistry` | core | `DynamicClient`'s views, `ClientPipeline` |
| `HttpBindingClientProtocol`, `HttpBindingErrorFactory`, `RestJsonClientProtocol` | core, revised here (§D4) | the oracle binding; dynamic and generated clients |
| `EndpointResolver`, `DecisionTreeEndpointResolver`, `FunctionTable` | landed endpoint runtime | `ClientPipeline`, `DynamicClient` |
| `HttpTransport`, `InMemoryTransport` | landed `smithy.http` | `ClientConfig`, the oracle binding |
| `OperationInvoker`, `InvocationRequest`, `ProtocolTestRunner`, `HttpRequestTestCase`, `HttpResponseTestCase` | core; the oracle binding takes them unchanged, and the SigV4 leaf adds `authScheme` to `InvocationRequest`, `HttpRequestTestCase` and `HttpResponseTestCase` and has `ProtocolTestRunner` hand it on (§D7) | the oracle binding, the SigV4 leaf |
| `Context`, `ContextKey` | this design (§D2) | auth, SigV4; the client design completes them |
| `ClientConfig`, `ClientCall`, `ClientPipeline`, `SdkError` | this design (§D2) | dynamic and generated clients; the client design completes them |
| `smithy.client.auth` contracts | this design (§D3) | `smithy.aws`; the provider and client designs complete them |
| `HttpBinding`, `RequestSerializer`, `ResponseDeserializer` | this design (§D4) | the binding protocols; the binding design adds its extension families |
| `SigV4AuthScheme`, `SigV4Signer`, `AwsCredentialsIdentity`, `SigV4Settings` | this design (§D5) | the provider design |
| `DynamicClient` | this design (§D6) | the oracle binding, users; the dynamic design completes it |

Decisions D9 and D10 are in the architecture (PR #81), so the binding leaf
may replace `HttpBindingFactory`, and the auth contracts read the client's
`Context` until the client design defines the invocation context. This
design records no departure from Smithy-Java and posts no decision row.
One architecture edit is proposed, for after it merges: the
`smithy-nupp-rewrite-design-segment` task's acceptance line says `.smithy`
model companions, and the model input is Smithy JSON AST (§Files).

## Tests

- Pipeline (§D2): with recording doubles of the protocol, endpoint
  resolver, identity resolver, signer and transport, the phase trace is
  serialize, endpoint, auth selection, identity, set endpoint, sign, send,
  deserialize (`segment.pipeline-phase-order`); each step's failure gives
  its category, and no later step runs; a `smithy.api#noAuth` call resolves
  no identity and signs nothing; a scheme with no matching resolver is
  skipped for the next; a modeled error keeps its schema, value and request
  ID; the response is closed once on success, modeled error, failure and a
  cancellation raised by the signer, and the transport is closed once, by
  `close` (`segment.cleanup-close-cancel`); no `SdkError` text holds the
  test's secret, signature, header value or body.
- Context and auth (§D2, §D3): `put` and `get` keep other contexts
  unchanged; two keys with one name are different keys;
  `StaticIdentityResolver` returns its identity and type.
- HttpBinding (§D4): `SliceGetItemRequest` and `SliceItemNotFound` pass; a
  missing required label is a `ProtocolError` naming `id`; a member with a
  trait outside the slice is refused, not dropped; a setter leaves its
  receiver unchanged; `core.restjson1` reports `PASS` for the two
  `RestJsonSimpleScalarProperties` cases it listed as `XFAIL` and keeps its
  other statuses.
- SigV4 (§D5): `SliceGetItemSigned` passes; a missing `SigV4Settings` key
  and a non-AWS identity are `AuthException`s; `secretAccessKey()` returns
  the secret, and `tostring`, `string.format` and an error of the identity
  lack it. No assertion takes an identity or a value holding one, except
  `test.eq(identity, other)` run inside `pcall` and followed by a check that
  the captured failure text lacks the secret.
- DynamicClient (§D6): the slice loads and selects restJson1
  (`segment.model-load`); `GetItem` is found by name and an unknown name is
  `serialization` (`segment.schema-operation-lookup`); in a model assembled
  with no selected service, a client finds its own service's operations,
  resource-bound ones included, and not another service's, and a
  resource-bound operation takes the service's SigV4 scheme and is signed; a raw table input is
  coerced and a wrong-typed member is `serialization` before any send
  (`segment.dynamic-input-coercion`); the slice's ruleset resolves
  `SDK::Endpoint` and a call without it is `endpoint`; a model with no
  supported protocol, or no ruleset and no resolver, is refused at create
  and its transport is closed.
- Oracle binding (§D7): each `segment.*` corpus scope and `core.restjson1`
  run through the `DynamicClient` invoker, and the runner still reports a
  leaked response, also after a refused create or a raise inside the
  call; after the last leaf every segment case is `PASS`, with
  no `FAIL`, `ERROR` or `XPASS`.

## Oracles

| Role | Oracle | Cases |
| --- | --- | --- |
| restJson1 request and response | the segment corpus, in the `smithy.test` form `smithy-lang/smithy` publishes | `SliceGetItemRequest`, `SliceGetItemResponse`, `SliceItemNotFound` |
| endpoint resolution | the slice's ruleset through the landed resolver | `SliceGetItemEndpoint` |
| SigV4 signing | an independent SigV4 implementation's output for the fixture, named in the corpus metadata; official vectors wait on U1 | `SliceGetItemSigned` |
| modeled protocol breadth | the core's `core.restjson1` scope | its 78 results, run through the `DynamicClient` invoker |

Wire details the cases pin, such as encoding, header order and the
signature bytes, are left to the cases.

## Commands

| Evidence | Command |
| --- | --- |
| Stub build | `sh scripts/pkg.sh smithy-client check`, and the same for `smithy-binding`, `smithy-aws` and `smithy-dynamic` |
| Model validation | `sh scripts/pkg.sh smithy-model test`, which loads and validates `services/slice/model/slice.json` and its fixture copy |
| Package tests | `sh scripts/pkg.sh <package> test` |
| Pin, surface and boundaries | `nupp run src/smithy/compat/main.nupp verify` from `packages/smithy-compat`, as `scripts/check-all.sh` runs it |
| Everything `Smithy Nupp` runs | `sh scripts/check-all.sh` |
| Rewrite documents | `python3 .github/rewrite/check_rewrite_docs.py rewrites --specs specs` |

## Decisions implemented

- AR1, AR3, AR4, AR5, AR6 and AR8, as `## Requirements` cites them.
- D2 (dynamic-first bounded segment): the whole design.
- D3 (one `ClientPipeline`): `segment-pipeline` and `segment-oracle-binding`;
  `DynamicClient` reaches the wire only through `execute`.
- D5 (binding wraps codecs): `segment-http-binding`.
- D9 (`HttpBindingFactory` seam): `segment-http-binding` replaces it.
- D10 (`ClientProtocol` without `Context`): kept; §D3's schemes read the
  client's `Context` instead.
- Mappings R3, R4, R6 and R9 for the slice.

## Task order

The pipeline lands first, since every other leaf runs through it, and its
first leaf waits on the whole core spec through `Depends on spec:`.
`DynamicClient` needs the pipeline. The oracle binding needs
`DynamicClient`, and the architecture puts it before the binding and SigV4
leaves, so those two leaves each turn listed `XFAIL` cases into `PASS` and
prove themselves on the segment scopes. The binding and SigV4 leaves touch
different packages and run in parallel. The endpoint slice has no leaf of
its own: the decision-tree resolver landed before this rewrite, and the
`DynamicClient` leaf wires it to the ruleset this PR adds, so
`SliceGetItemEndpoint` waits only on the binding's label expansion.

## Breaking changes from previous version

None. Smithy Nupp has no released version, so removing `HttpBindingFactory`
and the `RestJsonClientProtocol` constructor change break no published
surface; each moves the next `0.y` minor under the architecture's
compatibility policy.

PRs: split

## Tasks

- [ ] `smithy-nupp-rewrite-segment-runtime` Build the segment runtime and bind the oracle
  - [ ] `smithy-nupp-rewrite-segment-pipeline` Run one call through ClientPipeline (AR3, AR4, AR6, §D2, §D3)
    - Depends on spec: `smithy-nupp-rewrite-design-core`
    - Door: one-way: `Context`, `ContextKey`, `SdkError`, `SdkErrorCategory`, `ClientConfig`, `ClientCall`, `ClientPipeline`, `Identity`, `IdentityResult`, `IdentityResolver`, `StaticIdentityResolver`, `Signer`, `SignResult`, `AuthException` and `AuthScheme` become exports of `smithy.client` that clients, `smithy.aws` and generated code call or implement, with the private fields their stubs declare.
    - `context.nupp`, `pipeline.nupp` and `auth.nupp` replace their stub bodies with §D2, §D3 and the `## Algorithms` steps; `smithy.client` exports them, and `packages/smithy-client/surface.json` is regenerated with the compat `surface --update` command.
    - Tests prove the pipeline, context and auth assertions in `## Tests`, `segment.pipeline-phase-order` and `segment.cleanup-close-cancel` included; `sh scripts/pkg.sh smithy-client test` passes.
    - It proves decision D3 and mapping R4 for one attempt; `smithy.client` still imports no `smithy.binding`, `smithy.dynamic` or `smithy.aws`, and the compat `verify` command passes. Rollback reverts this PR alone.
  - [ ] `smithy-nupp-rewrite-segment-dynamic-client` Call a loaded operation through DynamicClient (AR1, AR3, AR5, §D6)
    - Door: one-way: `DynamicClient` becomes the export of a new `smithy.dynamic` package root, with no public field, only the private fields its stub declares, in `packages/smithy-dynamic/surface.json`; `smithy.client`'s landed `ClientConfig` gains its §D2 constructor and `close` and loses the public `closeTransport` (D15), in `packages/smithy-client/surface.json`.
    - `pipeline.nupp` gives `ClientConfig` its §D2 constructor and `close` and makes the transport's cleanup a module-private function that `ClientPipeline` also uses; `create` takes the owned config, as its landed signature states; `packages/smithy-client/surface.json` is regenerated with the compat `surface --update` command, and `sh scripts/pkg.sh smithy-client test` passes with a test that a config closes its transport once, whether it is closed or moved into a pipeline. This task is the config's first caller, so the change lands here.
    - `client.nupp` replaces its stub bodies with §D6, with module-private `DynamicOperation` and `DynamicApiService` that meet the core's §D5 loaded-view contract; `packages/smithy-dynamic/src/smithy/dynamic/init.nupp` exports `DynamicClient` only, and `surface.json` is made with the compat `surface --update` command; `stubtest.nupp` is replaced.
    - Tests prove the DynamicClient assertions in `## Tests`, `segment.model-load`, `segment.schema-operation-lookup` and `segment.dynamic-input-coercion` included, with test doubles for the protocol, auth and transport; `sh scripts/pkg.sh smithy-dynamic test` passes.
    - It proves mapping R9 for the slice: `smithy.dynamic` imports no `smithy.aws` or `smithy.binding`, and the compat `verify` command passes. Rollback reverts this PR alone.
  - [ ] `smithy-nupp-rewrite-segment-oracle-binding` Run the segment scopes through the DynamicClient invoker (AR3, AR5, AR6, §D7)
    - `packages/smithy-conformance/corpus/segment.json` holds the five §D7 cases with the fixture identity, clock and the independent signer named in its metadata; `OperationInvoker`, `InvocationRequest` and `packages/smithy-conformance/surface.json` do not change in this task; the SigV4 leaf adds `authScheme` (§D7).
    - The test-only invoker in `packages/smithy-conformance/tests/helpers/` runs through `DynamicClient` for `core.restjson1` and each corpus scope of §D7, over the §D7 forwarding transport whose `close` does nothing, with no `@unsafe`, and `scripts/bootstrap.sh` and `scripts/test-bootstrap.sh` add `smithy-dynamic`'s sources to `smithy-conformance`'s test roots; `sh scripts/bootstrap.sh --verify` passes.
    - `core.restjson1` reports the same status for every case as before, and a leaked response is still `FAIL`; `segment.restjson1-success` reports `SliceGetItemResponse` `PASS` and `SliceGetItemRequest` `XFAIL`, `segment.restjson1-modeled-error` reports `PASS`, and `segment.direct-endpoint` and `segment.sigv4-fixed-identity` report their case `XFAIL` with the §D7 reasons; `sh scripts/pkg.sh smithy-conformance test` passes.
    - It proves decision D3 for the oracle: no runner source names a client type. Rollback reverts this PR alone.
- [ ] `smithy-nupp-rewrite-segment-slices` Build the binding and SigV4 slices (**PARALLEL**)
  - [ ] `smithy-nupp-rewrite-segment-http-binding` Route the slice's members with HttpBinding (AR4, §D4)
    - Door: one-way: `HttpBinding`, `RequestSerializer` and `ResponseDeserializer` become exports of `smithy.binding`, with the private fields their stubs declare, and `HttpBindingFactory` is removed; `HttpBindingClientProtocol` loses its `bindings` field and gains `httpBinding()`, `HttpBindingErrorFactory` loses its public `bindings` field for a private `httpBinding` and a constructor of an optional `HttpBinding`, and `RestJsonClientProtocol` loses its public `bindings` field and its constructor its `bindings` argument; this changes merged public surface in `packages/smithy-binding/surface.json` and `packages/smithy-aws/surface.json`.
    - `httpbinding.nupp` replaces its stub bodies with §D4 and `## Algorithms`; the protocol code and every landed caller take the new types; `packages/smithy-binding/surface.json` and `packages/smithy-aws/surface.json` are regenerated.
    - The conformance helpers drop the body-only binding and the expected-failures helper; `core.restjson1` reports `PASS` for its two `RestJsonSimpleScalarProperties` cases and the same status for every other case; the binding's entries leave the segment test's `expectedFailures`.
    - Tests prove the HttpBinding assertions in `## Tests`; `sh scripts/pkg.sh smithy-binding test`, `sh scripts/pkg.sh smithy-aws test` and `sh scripts/pkg.sh smithy-conformance test` pass.
    - It proves decisions D5 and D9 and mapping R3 for the slice. Rollback reverts this PR alone.
  - [ ] `smithy-nupp-rewrite-segment-sigv4` Sign the slice's request with SigV4 (AR4, AR6, §D5)
    - Door: one-way: `AwsCredentialsIdentity`, `SigV4Settings` and `SigV4AuthScheme` become exports of `smithy.aws`, with the private fields and the `AwsCredentialsIdentity:secretAccessKey()` accessor their stubs declare; `SigV4Signer` stays a module record that the root does not export. The landed `smithy.conformance` gains an `authScheme: model.ShapeId?` field, nil by default, on `HttpRequestTestCase`, `HttpResponseTestCase` and `InvocationRequest` (§D7), in `packages/smithy-conformance/surface.json`.
    - `sigv4.nupp` replaces its stub bodies with §D5; `smithy.aws` exports the three names, and `packages/smithy-aws/surface.json` is regenerated.
    - `smithy.conformance` reads a case's `authScheme` into `HttpRequestTestCase` and `HttpResponseTestCase`, an entry that is not a shape ID is a trait `CorpusError`, which `corpustest` covers, `ProtocolTestRunner` hands each case's to `InvocationRequest`, and `packages/smithy-conformance/surface.json` is regenerated with the compat `surface --update` command, which adds the three fields and no other entry; `corpus/segment.json` names `aws.auth#sigv4` on `SliceGetItemSigned` alone.
    - The test-only invoker gives the client `SigV4AuthScheme` under the ID a case names, and a scheme that signs nothing under each other auth trait ID its service names, so `SliceGetItemSigned` is signed and the other four cases are not; the `aws.auth#sigv4` stand-in and the SigV4 entries leave the segment test; tests prove the SigV4 assertions in `## Tests`, and a test that a case that names no scheme is not signed and one that names it is; `sh scripts/pkg.sh smithy-aws test` and `sh scripts/pkg.sh smithy-conformance test` pass.
    - It proves mapping R6 for the slice: identity and signing run after the endpoint is final, and no dump of the identity holds the secret. No assertion takes an identity or a value holding one, except `test.eq(identity, other)` run inside `pcall` and followed by a check that the captured failure text lacks the secret. Rollback reverts this PR alone.
- [ ] `smithy-nupp-rewrite-segment-scopes` Pass every segment scope with no listed failure (AR5, §D7)
  - The segment test lists no `expectedFailures` and registers no SigV4 stand-in; every `segment.*` corpus scope reports only `PASS`, and `core.restjson1` reports no `FAIL`, `ERROR` or `XPASS`; `sh scripts/pkg.sh smithy-conformance test` and `sh scripts/check-all.sh` pass.
  - It proves decision D2: loaded `GetItem` runs through `DynamicClient`, `ClientPipeline`, restJson1, the decision-tree endpoint and SigV4 over `InMemoryTransport`. Rollback reverts this PR alone.
