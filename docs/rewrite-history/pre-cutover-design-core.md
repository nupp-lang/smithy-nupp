# Smithy Nupp core design

This design audits the foundation that destination PRs #2 to #23 landed
(t01 to t08b, through commit `cbaaad53bf59fb791eac32e0d473d7fd24f3eaa3`) and
completes it for the core areas the architecture assigns here. Landed source
is the evidence for every contract this design keeps. It lands stubs only
for the contracts that are missing or revised, and it adds tasks only where
the code and the architecture differ. Paths cite the tree at `a090c01`
unless a row says otherwise.

## Requirements

1. The core SHALL keep one model, schema, trait, value and document system
   for loaded and generated shapes, and SHALL add `ApiOperation` and
   `ApiService` as the one operation view that protocols and the pipeline
   read (AR1.1, AR1.2).
2. Every core package SHALL stay Nupp, and its public names SHALL follow
   Smithy-Java's for the same responsibility (AR2.1, AR2.2).
3. Codec, protocol and HTTP binding metadata SHALL stay in typed schema
   extensions. No package this design owns whole (`smithy-model`,
   `smithy-schema`, `smithy-http`, `smithy-codec`, `smithy-conformance`)
   SHALL import `smithy.client`, `smithy.dynamic`, `smithy.aws`,
   `smithy.transport` or generated services; the core's protocol modules
   inside `smithy-client`, `smithy-binding` and `smithy-aws` keep those
   packages' architecture edges (AR4.1, AR4.2).
4. The oracle runner SHALL close every transport and response it opens
   exactly once, and SHALL report malformed cases and invoker failures as
   results, not crashes (AR6.1, AR6.2).
5. Each revised public name or signature SHALL be listed with its effect on
   the `0.y` surface. A name a package root exports SHALL be proved by that
   package's `smithy.compat` surface snapshot; a name in a module no root
   exports yet, such as `smithy.protocol` before §D8, SHALL be proved by
   its package's `check` and tests until a task exports it from a root
   (AR7.1, AR7.2).
6. Every task SHALL use the pinned compiler, land in its own PR, and pass
   its owned commands and `Smithy Nupp` (AR8.1, AR8.2).

## Scope

This design owns the core areas in the architecture's
`## Major component contracts`: `model-ingestion`, `runtime-schemas`,
`runtime-values`, `http-message-primitives`, `codec-primitives`,
`protocol-implementations` and `testing-conformance`. It carries reference
mappings R1, R2 and R11 and the protocol half of R3. The landed JSON
codec reads `jsonName` and `timestampFormat` per member on each call and
holds no schema extension, and this design adds none. It owns no HTTP
binding extension: both binding
extension families, `HttpBindingSerializer` and `HttpBindingDeserializer`
belong to `smithy-nupp-rewrite-design-binding`, and the segment design
names the slice of them `GetItem` uses.

Files in core packages that belong to other areas stay with their owners:
`packages/smithy-http/src/smithy/http/transport.nupp`, `transfer.nupp`,
`checksum.nupp` and `eventstream.nupp` belong to the transport design, and
`packages/smithy-endpoints` belongs to the endpoints design. This design
neither changes nor re-owns them.

`protocol-implementations` stays owned here wherever its code lives. After
§D8 its modules sit in `smithy-client`, `smithy-binding` and `smithy-aws`;
owning those modules does not make this design an owner of the client,
binding or provider areas, whose designs add their own modules beside them.

### D1 Landed contract audit

Each row records the area's landed source, its verdict against the
architecture and Smithy-Java, and the design section that changes it.
"Unchanged" means the landed source is the contract and this design adds no
stub for it.

| Area | Landed source | Evidence | Verdict |
| --- | --- | --- | --- |
| `model-ingestion` | `packages/smithy-model/src/smithy/model/` (`ModelAssembler`, `ModelSource`, `LoadOptions`, `LoadLimits`, `ValidatedResult`, `ValidationEvent`, `ModelProvenance`) | PRs #4 and #8; `packages/smithy-model/surface.json`; loader, closure, malformed and determinism tests | Unchanged |
| `runtime-schemas` | `packages/smithy-schema/src/smithy/schema/schema.nupp`, `registry.nupp`, `traits.nupp`, `extension.nupp`, `operation.nupp`, `typeregistry.nupp` | PR #15; identity, registry, extension and type registry tests | Revised: `ApiOperation`, `ApiService` and Smithy-Java's `SchemaGuidedDocumentBuilder` are missing, and `TypeRegistry` holds only generated builders (§D5) |
| `runtime-values` | `packages/smithy-schema/src/smithy/schema/value.nupp`, `document.nupp`, `serialization.nupp` | PR #15; value, document and redaction tests | Unchanged |
| `http-message-primitives` | `packages/smithy-http/src/smithy/http/request.nupp`, `response.nupp`, `headers.nupp`, `body.nupp`, `testing/memory.nupp` | PR #17; body, headers and memory tests | Unchanged |
| `codec-primitives` | `packages/smithy-schema/src/smithy/schema/codec.nupp` (moved from `smithy.codec` by `smithy-nupp-rewrite-design-bindings`), `json.nupp` | PR #23; JSON codec tests and `bench/jsoncodec.bench.nupp` | Revised: `JsonPolicy` is Smithy-Java's `JsonSettings` (§D7) |
| `protocol-implementations` | `packages/smithy-codec/src/smithy/protocol/` (`ClientProtocol`, `HttpClientProtocol`, `HttpBindingClientProtocol`, `HttpErrorDeserializer`, `RestJson1Protocol`, `ProtocolRegistry`) | PR #23; restJson1 and registry tests over `tests/fixtures/restjson1.json` | Revised: operation type and `payloadCodec` (§D6); package placement and the restJson1 protocol's name (§D8) |
| `testing-conformance` | `packages/smithy-conformance/nupp.lua` only | No source landed | Missing: the oracle (§D2, §D3, §D4) |

The audit found these landed choices that match Smithy-Java and the
architecture, so no task changes them: schema identity is reference
equality within a `SchemaRegistry`; a `MemberSchema` is itself a `Schema`
whose own traits win over its target's; extension values publish once into
write-once `ExtensionSlot`s; `Codec` never sees an HTTP location; the
protocol hierarchy is `HttpClientProtocol` -> `HttpBindingClientProtocol`
-> restJson1, as Smithy-Java's; `SerdeError` and `ProtocolError` carry a
member path and never a value; unknown union members keep `$unknown`; and
`ProtocolRegistry` is an explicit table with no import-time registration.

## Files

| Path | Holds | Lands with |
| --- | --- | --- |
| `scripts/bootstrap.sh` | build | spec |
| `scripts/test-bootstrap.sh` | build | spec |
| `packages/smithy-conformance/nupp.lua` | build | spec |
| `packages/smithy-conformance/surface.json` | build | spec |
| `packages/smithy-conformance/src/smithy/conformance/init.nupp` | stub | spec |
| `packages/smithy-conformance/src/smithy/conformance/cases.nupp` | stub | spec |
| `packages/smithy-conformance/src/smithy/conformance/corpus.nupp` | stub | spec |
| `packages/smithy-conformance/src/smithy/conformance/assertions.nupp` | stub | spec |
| `packages/smithy-conformance/src/smithy/conformance/runner.nupp` | stub | spec |
| `packages/smithy-conformance/tests/casestest.nupp` | build | spec |
| `packages/smithy-conformance/corpus/restjson1.json` | oracle | `smithy-nupp-rewrite-core-oracle-corpus` |
| `packages/smithy-schema/src/smithy/schema/apioperation.nupp` | stub | spec |
| `packages/smithy-schema/src/smithy/schema/documentbuilder.nupp` | stub | spec |
| `packages/smithy-codec/src/smithy/codec/jsonsettings.nupp` | stub | spec |

`scripts/bootstrap.sh` generates every package `nupp.lua`; this PR gives
`smithy-conformance` the source roots `smithy-model`, `smithy-schema` and
`smithy-http`, and `scripts/test-bootstrap.sh` expects them. `casestest.nupp` exists so the package's `test` command has a case to run
while the other bodies are stubs; the corpus task adds `corpustest.nupp` beside
it, and the `rewrite-docs` check needs `casestest.nupp` to stay. The `ApiOperation`, `SchemaGuidedDocumentBuilder` and `JsonSettings` modules are
not exported from their package `init.nupp` until their tasks wire them,
and the error-factory stub sat in `smithy.protocol.errorfactory`, a
module no package root exported, so the landed `surface.json` files of
`smithy-schema` and `smithy-codec` did not change in this PR. Its names
now live in `smithy.client.http` and `smithy.binding.protocol` (§D8).

## Symbols and signatures

The stub files carry the complete signatures, behavior and error docs of
every new symbol; this section names them and gives in full only the
signatures that change in place, which cannot be stubbed without breaking
landed code that this PR must keep passing.

### D2 Oracle case corpus and loader

`smithy.conformance.cases`: `HttpRequestTestCase`, `HttpResponseTestCase`,
`IgnoredTestCase` and `HttpTestOperation`, one record per Smithy
`smithy.test#httpRequestTests` and `smithy.test#httpResponseTests` entry,
with the trait's member names. `smithy.conformance.corpus`:
`TestFilter`, `CorpusError` and `ProtocolTestCorpus.load`, which assembles
Smithy JSON AST sources through `ModelAssembler`, builds a
`SchemaRegistry` with `SchemaRegistry.fromModel`, and reads the test traits
of the selected service's operations and their errors.

The corpus is `packages/smithy-conformance/corpus/restjson1.json`: one JSON
AST model whose operations and errors carry the protocol test traits, the
form `smithy-lang/smithy` publishes them in. Its cases come from
`packages/smithy-aws/tests/fixtures/restjson1.json`, whose `source` names
`smithy-lang/smithy` at `e346e442ca51d3674b71639b5665bd2cc7d83c62`; the 16
cases that fixture lists under `skipped` become `TestFilter.skip` entries
with the same reasons. The corpus holds those 16 cases too, with the shapes
they name, so the 14 that step 5 keeps can be reported; it records the source commit and the
reasons in the model's metadata, under `smithy.nupp.conformance#source` and
`smithy.nupp.conformance#skipped`, a map from case ID to reason that the
runner's scope reads to build `filter.skip`. Two of the 16 are `server-only`,
which step 5 below drops, so 14 are reported. The fixture keeps only `params`, `body` and `code`
for its request and response cases, so the corpus task copies each case's
`method`, `uri`, `queryParams`, `headers` and `bodyMediaType` from the
upstream file its `source.path` names at that commit, and keeps upstream
`params` whole, header-bound members included.

### D3 Oracle comparators

`smithy.conformance.assertions`: `Mismatch`, `assertUriEquals`,
`assertHostEquals`, `assertHeadersEqual`, `assertBodyEquals`,
`assertDocumentEquals`, `assertRequestMatches` and `assertResponseMatches`,
the roles of Smithy-Java's `Assertions` and `ComparisonUtils`. Each returns
a list of mismatches, empty on a match, instead of throwing.
`assertUriEquals` follows the Smithy compliance-test spec
([HTTP request test case](https://smithy.io/2.0/additional-specs/http-protocol-compliance-tests.html))
where Smithy-Java's differs, as the decision row under `## Integration` records: `queryParams` applies no constraint on additional query parameters,
so each listed parameter must be present with its value and others are
allowed, where Smithy-Java requires the whole query to equal the list. A
case that must forbid or require a parameter says so with `forbidQueryParams`
and `requireQueryParams`.

### D4 Oracle runner and invoker boundary

`smithy.conformance.runner`: `InvocationRequest`, `InvocationError`,
`InvocationOutcome`, `OperationInvoker`, `TestStatus`,
`ProtocolTestResult`, `ProtocolTestReport` and `ProtocolTestRunner`.
`OperationInvoker` is a function value. The runner never names a client
type, so `smithy.conformance` imports only `smithy.model`, `smithy.schema`
and `smithy.http`. Its one production invoker is the segment's binding of
`DynamicClient` over `ClientPipeline.execute`; this design's tests use a
test-only invoker over the landed restJson1 protocol and `InMemoryTransport` in
`packages/smithy-conformance/tests/helpers/`, which no production code
imports; the runner task gives `smithy-conformance` those helpers and the
sources the restJson1 protocol needs as test roots in
`scripts/bootstrap.sh`, which the boundary check does not scan as source.

The runner owns each case's `InMemoryTransport` and lends it through
`InvocationRequest.transport`. The stub gives that field and the
`OperationInvoker` parameter no borrow contract, and the pinned compiler
refuses to store an owner in a plain field or pass a borrow-bearing record
to a parameter without `borrows` (NUPP2603). So the runner releases the
owner from static tracking with `@unsafe own.release` for the call and
adopts it back with `own.adopt` to close it, as `StreamBody` does with its
reader. The runtime checks still hold: the runner reads `liveResponses()`
and closes the transport once on every path. The segment design, which
binds the production invoker, revises the contract to
`function(borrows request: InvocationRequest): InvocationOutcome` with a
borrowed `transport` field and removes the `@unsafe` lending in the same
task. That changes the stub signatures of `OperationInvoker` and
`InvocationRequest`, exports of `smithy.conformance`, so the segment design
(#29) carries its own `Door: one-way:` line for it on the task that makes
the change.

The test-only invoker builds `RestJsonClientProtocol` from
`smithy.aws.restjson`, so `smithy-conformance` compiles the `smithy-aws`
sources and those of the packages it imports; when the runner task landed,
the protocol was `smithy-codec`'s `RestJson1Protocol`. There
`HttpBindingClientProtocol:createRequest`'s call of `length()` on the
`HttpBody` union did not type-check (NUPP2005), though `smithy-codec`'s
own check, where the module then lived, passed. The runner task narrows
the union with `is` before the call, with the same behavior; that is its
one change outside `smithy-conformance`, `smithy-compat` and the scripts.
The same fault appeared in `smithy-http`
once `smithy.schema` exported `ApiOperation`: the ApiOperation and
JsonSettings PR (#71) narrows `body:close()` in `HttpResponse:dispose` and
`request.body:replayable()` in `InMemoryTransport:send` the same way. All
three are union method calls that compile in their own package and fail only
when `smithy-conformance` compiles them, which points at the pinned compiler.
A later call of a method on `HttpBody` in a module `smithy-conformance`
compiles narrows it the same way.

No binding code exists before the segment, so the test-only invoker builds
the protocol over a test-only body-only binding in the same helpers folder,
an `HttpBindingFactory` with these rules:

- `serializeRequest` takes the method and URI from the operation's
  `smithy.api#http` trait, expands no label, and writes every input member
  that has none of `httpHeader`, `httpPrefixHeaders`, `httpQuery`,
  `httpQueryParams`, `httpLabel`, `httpPayload` or `httpResponseCode` as
  the JSON body through the protocol's codec; a structure with no such
  member writes no body.
- `deserializeResponse` reads the JSON body into the target's members that
  have none of those traits, and ignores headers and status.

A case passes under these rules only when it exercises no HTTP binding
trait. So the runner task's test filter lists in `expectedFailures`, with
the reason `needs HTTP binding: <trait>`, exactly the cases whose `params`
set a member with one of those traits, and the request cases whose
operation URI has a label: a label only shapes the request, so a response
or error case of a labeled operation passes and is not listed;
the helper computes that list from the corpus, never by hand. `skip` and
`expectedFailures` are keyed by case ID alone, so an ID that a request case
and a response case share applies to both; the helper computes the list per
case and fails its own test, naming the ID, when the two cases of a shared ID
disagree. In a labeled operation the label rule lists the request case of
a shared ID. The response or error case is listed only when its own
`params` set a member with an HTTP binding trait. When it does, both cases
are listed and they agree. When it does not, they disagree, and the
helper's test fails where listing the ID would run that case as `XPASS`.
The corpus has no labeled operation, and the binding design removes the
label rule with the list. The corpus holds 16 shared IDs. The 12 pairs
that run set the same `params` on the same shape, so they agree; the
other 4 are skipped, and one of them, the `server-only`
`RestJsonServersDontSerializeNullStructureValues`, has
different `params` and is dropped. The run then
reports those cases `XFAIL` and every other case `PASS`, and an `XPASS`
fails it. The segment and binding designs remove the list when the real
binding lands. `RestJsonClientProtocol` builds its own
`HttpBindingErrorFactory` from the binding it is given (§D6), so the helper
supplies only the binding. Before the segment lands `DynamicOperation`,
the helper also holds a test-only `ApiOperation` over the corpus model and
registry that meets the §D5 loaded-view contract, which the invoker passes
to the protocol after §D6.

The runner task adds one rule to `defaults()` in
`packages/smithy-compat/src/smithy/compat/boundaries.nupp`:
`smithy.conformance` may not import `smithy.client`, `smithy.dynamic`,
`smithy.aws`, `smithy.transport` or `smithy.codegen`.

### D5 ApiOperation, ApiService and the loaded views

`smithy.schema.apioperation`: `ApiService` and `ApiOperation`, with
Smithy-Java's method names (`schema`, `inputSchema`, `outputSchema`,
`errorSchemas`, `errorRegistry`, `effectiveAuthSchemes`, `service`,
`inputBuilder`, `outputBuilder`, `name`, `idempotencyTokenMember`,
`inputStreamMember`, `outputStreamMember`). As in Smithy-Java,
`ApiOperation.schema()` is the operation shape's own schema and
`ApiService.schema()` the service shape's. `smithy.schema` exports both.
Smithy-Java's `boundResource`, `getOperation`, event builder suppliers and
`ApiResource` are out of scope: no preview operation binds a resource or an
event stream, and no caller looks an operation up through its service.

Errors follow Smithy-Java's split between the two methods:

- `errorSchemas()` lists the operation's own modeled errors, in
  declaration order, and never the service's.
- `errorRegistry()` is a `TypeRegistry` of builders for the operation's
  errors composed first with the service's errors, as Smithy-Java's
  `TypeRegistry.compose(operationErrors, serviceErrors)`.

So for a model whose service declares an error, a generated operation and
a loaded one give the same `errorSchemas()` (operation errors only) and
the same `errorRegistry()` IDs (operation errors, then service errors),
and `HttpErrorDeserializer` matches a service-level error through the
call's registry, composed from `errorRegistry()`, on both paths (§D6).

The loaded views are Smithy-Java's `DynamicOperation`, which implements
`ApiOperation`, and its module-local `DynamicApiService`, which implements
`ApiService`. As Smithy-Java's `DynamicClient` is built from the `Model`
and its `ServiceShape`, both views are built over the loaded `model.Model`
and the `SchemaRegistry` that `SchemaRegistry.fromModel` builds from it:
the registry supplies schemas, and the model supplies what the registry
does not record, such as the service shape's `errors`. They belong to the
`dynamic-clients` area, which the architecture's mapping R9 places in
`smithy.dynamic`, so this design neither stubs nor implements them: the
segment design lands them as part of its `DynamicClient` slice. This
design fixes the contract they must meet:

- `schema()`, `inputSchema()` and `outputSchema()` are the registry's
  interned schemas; `effectiveAuthSchemes()` is the operation's landed
  `auth`; `service()` returns a `DynamicApiService` over the registry's
  schema for the operation's landed `service` ID.
- `errorSchemas()` is the landed `OperationSchema.errors`, which
  `SchemaRegistry` already lowers from the operation's own errors.
- `errorRegistry()` maps each operation error, then each error the
  service shape declares, to a `SchemaGuidedDocumentBuilder` of its
  schema. The service's errors come from the model, as Smithy-Java's
  `ServiceShape#getErrors`: the target of each entry in
  `model:shape(serviceId).properties.errors`, where the landed loader keeps
  a service's `errors` property; each target's schema is the registry's,
  since a service's closure includes its errors. No registry field or
  signature changes for this; `inputBuilder()` and `outputBuilder()` return a new
  `SchemaGuidedDocumentBuilder` of the input and output schemas, as
  Smithy-Java's `SchemaConverter.createDocumentBuilder` does.

The test-only loaded operation in the conformance helpers (§D4) is built
the same way, over `ProtocolTestCorpus.model` and
`ProtocolTestCorpus.registry`.

The landed `OperationSchema` stays a schema-layer record, as Smithy-Java
keeps operation data in its schema graph and builds `DynamicOperation` on
top. Its fields, `service: model.ShapeId` included, and
`SchemaRegistry:operation` keep their landed signatures; nothing in this
design renames them.

Two core contracts make the loaded views buildable, and both are this
design's (runtime-values and runtime-schemas, mapping R1, which places
Smithy-Java's `dynamic-schemas` in `smithy.schema`):

- `SchemaGuidedDocumentBuilder` (`smithy.schema.documentbuilder`,
  stubbed), Smithy-Java's `dynamic-schemas` builder: a
  `ShapeBuilder<Document>` that builds a schema-backed structure Document.
  Its state is Smithy-Java's state: three private fields, the target
  structure or union it builds, the service shape ID, and a `values` store
  with one slot per member index of the target; Smithy-Java's member
  consumers are helpers, not state. Its constructor takes the target and the
  service, as Smithy-Java's does, and refuses a target that is not a
  structure or union. Where Smithy-Java allocates one array slot per member,
  the constructor starts `values` empty, since a Nupp table needs no size,
  and each member's slot is filled when it is set. The stub,
  `packages/smithy-schema/src/smithy/schema/documentbuilder.nupp`, gives the
  constructor's and fields' types. As in Smithy-Java, the builder keeps the
  service and passes it on. Smithy-Java's javadoc names it the default
  namespace of a relative shape ID in a document member's discriminator, but
  its `StructDocument.convertDocument` threads it without reading it, and
  the landed `Document` has no default-namespace hook. So nothing reads it
  until a later task gives `Document` that hook. Members read, set or
  corrected land in `values`, and `build` returns them. `build` raises for a
  union with neither a known nor an unknown member set, as Smithy-Java's
  raises for a union with no value; a union that holds only an unknown
  member builds. The compat surface snapshot lists a record's fields,
  private ones included, and no constructor, so #61's regenerated
  `surface.json` lists the three private fields with the stubbed methods.
  Two differences from Smithy-Java are recorded as decision rows under `##
  Integration`: a union's unknown member is kept under `$unknown` in the
  slot after the last member of `values`, and `errorCorrection` fills each
  required member that has no default with its Smithy error-correction
  value; a required union or document member stays absent. The builder's
  `$unknown` is the structure Document `{tag = name}`, the member's wire
  name only, as Smithy-Java's generated unknown variant holds only the name:
  a `ShapeDeserializer` reports an unknown member by name and does not read
  its value. That is narrower than the landed `Value.construct`, whose
  `$unknown` also keeps the member's value, because it reads the whole input
  Document.
- `TypeRegistry` takes builders of any value: `Factory` becomes
  `function(): ShapeBuilder<any>`, so `TypeRegistryBuilder:putType`
  accepts either kind, `createBuilder` returns `ShapeBuilder<any>?`, and
  `deserialize` returns `any?`, so one registry
  holds generated builders or Document builders, as Smithy-Java's
  `TypeRegistry.createBuilder(id, type)` does. This changes landed
  signatures in `typeregistry.nupp`, so it is given here, not stubbed.

### D6 Protocol contract revision

These signatures replace the landed ones in
`packages/smithy-codec/src/smithy/protocol/protocol.nupp`,
`registry.nupp`, `httpbinding.nupp`, `httperror.nupp` and
`restjson1.nupp`, following Smithy-Java's `ClientProtocol`,
`HttpBindingClientProtocol` and `HttpErrorDeserializer`. Every other member
keeps its landed signature.

```nupp
export interface HttpBindingFactory
    serializeRequest: function(self: HttpBindingFactory, operation: schema.ApiOperation, input: schema.SerializableShape, codec: Codec, endpoint: endpoints.Endpoint): (http.HttpRequest?, ProtocolError?)
    deserializeResponse: function(self: HttpBindingFactory, target: schema.Schema, response: http.HttpResponse, codec: Codec, builder: schema.ShapeBuilder<any>?): (any?, ProtocolError?)
end

export interface ClientProtocol
    @readonly id: model.ShapeId
    payloadCodec: function(self: ClientProtocol): Codec
    createRequest: function(self: ClientProtocol, operation: schema.ApiOperation, input: schema.SerializableShape, endpoint: endpoints.Endpoint): (http.HttpRequest?, ProtocolError?)
    setServiceEndpoint: function(self: ClientProtocol, request: http.HttpRequest, endpoint: endpoints.Endpoint): (http.HttpRequest?, ProtocolError?)
    deserializeResponse: function(self: ClientProtocol, operation: schema.ApiOperation, typeRegistry: schema.TypeRegistry, request: http.HttpRequest, response: http.HttpResponse): (any?, ProtocolFailure?)
end

-- ProtocolRegistry: factories take the service, as Smithy-Java's
-- ProtocolSettings carry it.
--   factories: {[string]: function(service: model.ShapeId): ClientProtocol}
--   function select(self, service: model.ShapeId, serviceProtocols: {model.ShapeId}): (ClientProtocol?, ProtocolError?)
-- HttpBindingClientProtocol: payloadCodec moves up to ClientProtocol;
-- isSuccess and createRequest take schema.ApiOperation; deserializeResponse
-- and createError take (operation, typeRegistry, request, response).
-- RestJson1Protocol: constructor(self, service: model.ShapeId, codec, bindings, requestIdHeader: string?);
-- its landed static errorCode(headers, body) is removed (see below).

export interface HeaderErrorExtractor
    hasHeader: function(self: HeaderErrorExtractor, headers: http.Headers): boolean
    resolveId: function(self: HeaderErrorExtractor, headers: http.Headers, serviceNamespace: string, registry: schema.TypeRegistry): model.ShapeId?
    errorCode: function(self: HeaderErrorExtractor, headers: http.Headers): string?
end

export interface ErrorPayloadParser
    extractErrorType: function(self: ErrorPayloadParser, document: schema.Document, namespace: string): model.ShapeId?
    function parsePayload(self, codec: Codec, knownErrorFactory: KnownErrorFactory, serviceId: model.ShapeId, typeRegistry: schema.TypeRegistry, operation: schema.ApiOperation, response: http.HttpResponse, payload: string): ProtocolFailure?
end
export const DEFAULT_ERROR_PAYLOAD_PARSER: ErrorPayloadParser

export record HttpErrorDeserializer
    @readonly codec: Codec
    @readonly serviceId: model.ShapeId
    @readonly knownErrorFactory: KnownErrorFactory? = nil
    @readonly unknownErrorFactory: UnknownErrorFactory? = nil
    @readonly headerErrorExtractor: HeaderErrorExtractor? = nil
    @readonly errorPayloadParser: ErrorPayloadParser? = nil
    @readonly requestIdHeader: string? = nil
    @readonly maxBodyBytes: integer? = nil
    function createError(self, operation: schema.ApiOperation, typeRegistry: schema.TypeRegistry, response: http.HttpResponse): ProtocolFailure
end
```

As in Smithy-Java, the pipeline passes `typeRegistry`, its call's
`TypeRegistry.compose(operation:errorRegistry(), clientRegistry)`, through
`deserializeResponse` to `createError`, and every lookup below uses that
composed registry, so a service error is found through the operation's
`errorRegistry()` part (§D5). `serviceId` and its namespace come from the
protocol's construction, as Smithy-Java's `serviceId(...)` builder call,
not from the operation.

`createError` follows Smithy-Java's `HttpErrorDeserializer.createError`:

1. Read the body in full, bounded by `maxBodyBytes`, and close the
   response, then pass a buffered copy on. Smithy-Java has no such bound;
   it is the landed AR6 limit, and the only step with no Smithy-Java
   counterpart. Past the bound, `createError` builds the failure itself,
   without `unknownErrorFactory`: the landed `ProtocolFailure` with the
   status, the request ID, `errorCode(headers)` when the error header is
   present (else nil), no schema or value, and `parseError` reason
   `error body exceeds maxBodyBytes`, as the landed code and its test do.
2. Header path, when `headerErrorExtractor:hasHeader(headers)`: the code
   is `errorCode(headers)`, and the ID is `resolveId(headers, namespace,
   typeRegistry)`. A builder from `typeRegistry:createBuilder(id)` is read
   by `knownErrorFactory:createError(codec, buffered, builder)`; no ID or no
   builder gives the unknown-error failure, and the body is not consulted
   for a code. A failed read is not swallowed here, as Smithy-Java lets it
   propagate: the result carries the matched `schema` and the read's
   `ProtocolError` as `parseError`. A read that raises the Document
   deserializer's serde error, the table `{path, trait, message}`, is a
   failed read whose `ProtocolError` reason holds its `message`; any other
   raise, cancellation included, propagates unchanged.
3. Empty body with no error header: the unknown-error failure.
4. Body path: `errorPayloadParser:parsePayload(...)` decodes the body with
   `codec`, takes the ID from `extractErrorType(document, namespace)`, sets
   the code to that ID's name, and when the registry has a builder reads it
   through `knownErrorFactory:createErrorFromDocument(...)`. A decode
   failure, an unparsable discriminator, a failed read or no builder gives
   the unknown-error failure, as Smithy-Java ignores `SerializationException`
   and `DiscriminatorException` there. Of raised values, only the serde
   error of step 2 is caught; any other raise propagates unchanged.
   Smithy-Java's `parsePayload` sets `RESPONSE_ERROR_CODE` as soon as it has
   an ID, even with no builder. The Nupp `parsePayload` returns nil then and
   carries no context, so `createError` reads the ID again with
   `extractErrorType`, under the same catch rule, and passes its name to
   step 5 as the code.
5. The unknown-error failure is `unknownErrorFactory:createError(status,
   code, requestId, response)`; the default returns the landed unmodeled
   `ProtocolFailure`. The code argument stands in for Smithy-Java's
   `RESPONSE_ERROR_CODE` context entry.

Three Nupp forms carry the same steps. `UnknownErrorFactory` takes the
status, from which Smithy-Java derives its `ErrorFault`, and returns a
`ProtocolFailure`, the Nupp error value, where Smithy-Java returns a
`CallException`. `HeaderErrorExtractor.errorCode` stays required, as
landed, where Smithy-Java defaults it to null, and the no-binding default
known factory is declared in the module that declares `KnownErrorFactory`,
because the pinned compiler refuses a cross-module override of an
interface default (NUPP2118). So `smithy.protocol.errorfactory` exports it
as the constant `DEFAULT_KNOWN_ERROR_FACTORY: KnownErrorFactory` for
`HttpErrorDeserializer`, where Smithy-Java's `DEFAULT_KNOWN_FACTORY` is a
private static. Its record stays local, and `smithy.protocol`'s
`init.nupp` does not re-export the constant. `requestIdHeader` and
`maxBodyBytes` are landed additions with no Smithy-Java counterpart.

The two code paths resolve IDs differently, as Smithy-Java's do:

| Path | Smithy-Java source | Rule |
| --- | --- | --- |
| Header | `AmznErrorHeaderExtractor.resolveId` and `toShapeId` | Drop everything from the first `:`. If the rest has `#`, try it as an absolute ID and use it when the registry has it; then take the part after `#`. Try `<namespace>#<name>`; use it when the registry has it; else nil. |
| Header code | `AmznErrorHeaderExtractor.errorCode`, `ErrorTypeUtils.removeNamespaceAndUri` | Drop everything up to the first `#`, then from the first `:`. |
| Body | `DEFAULT_ERROR_PAYLOAD_PARSER`: `parseDiscriminator(removeNamespaceAndUri(readTypeAndCode(document)), namespace)` | Read `__type`, else `code`; drop everything up to the first `#`, then from the first `:`; the ID is always `<namespace>#<name>`, so a body never names another namespace. |

Smithy-Java's `RestJsonClientProtocol` has no code-reading function, so
the landed public static `RestJson1Protocol.errorCode(headers, body)` is
removed, and the landed `ErrorPayloadParser.extractErrorType(body):
string?` default gives way to the required Smithy-Java form above. Code
reading lives only in `AmznErrorHeaderExtractor:errorCode` and
`resolveId` and in `DEFAULT_ERROR_PAYLOAD_PARSER:extractErrorType`.
`testErrorCodeSanitization` in `packages/smithy-aws/tests/restjson1test.nupp`
keeps its 11 upstream `errors.smithy` cases from the fixture and checks
them through those readers instead: for a header case
`AmznErrorHeaderExtractor:errorCode` gives the fixture's `expect` and
`resolveId` gives `aws.protocoltests.restjson#FooError` (the
different-namespace case through the service-namespace fallback); for a
body case `extractErrorType(document, "aws.protocoltests.restjson")`
gives that ID, whose name is the `expect`. The new strip order changes no
`expect` value: none of the 11 codes has a `#` after its `:`. The test's
slice checks follow the same readers, with the header winning only
because `createError` takes the header path first.

This changes landed behavior. The landed matcher compared the bare name
with every operation error in any namespace, and stripped `:` before `#`.
Now a header code matches an error in another namespace only when it names
it absolutely, a body code matches only in the service namespace, and the
strip order is Smithy-Java's. The restJson1 cases are unchanged by it,
since their errors share the service's namespace. A body that does not
decode now gives the unknown-error failure, as in Smithy-Java, where the
landed code returned a `parseError`.

`ProtocolFailure` gains `@readonly value: any? = nil`, the built error,
and keeps `schema` as `builder:schema()` and `document` as the value when
it is a Document. `KnownErrorFactory`, with Smithy-Java's
`createErrorFromDocument` default, `UnknownErrorFactory` and
`HttpBindingErrorFactory`, the binding's implementation, are stubbed in
`smithy.protocol.errorfactory`. With no `knownErrorFactory`, the
deserializer uses `DEFAULT_KNOWN_ERROR_FACTORY`, which reads the body with
`codec` into the builder without HTTP bindings, as Smithy-Java's
`DEFAULT_KNOWN_FACTORY`. `RestJson1Protocol`
builds its error deserializer with `serviceId = service` and
`HttpBindingErrorFactory(bindings = bindings)`. With this seam,
`HttpErrorDeserializer` names no binding type, so §D8 can put it in
`smithy.client.http` and `HttpBindingErrorFactory` in
`smithy.binding.protocol` without an import from `smithy.client` into
`smithy.binding`, as Smithy-Java's `client-http` and `client-http-binding`
split them.

`deserializeResponse` reads into `operation:outputBuilder()` where the
landed code took a `builder` argument, as Smithy-Java's protocol does; a
loaded operation's builder is a `SchemaGuidedDocumentBuilder`, so its
output is the Document the landed nil `builder` produced. The only
Smithy-Java parameter the protocol signatures leave out is `Context`,
listed under `## Integration`. `RestJson1Protocol` keeps its name in this
revision; §D8 moves and renames it.

### D8 Protocol package placement

Decision, made by the owner on PR #54: the protocol code moves out of
`smithy.protocol` in `packages/smithy-codec` into the Nupp packages that
match Smithy-Java's modules. The codec contracts stay where Smithy-Java's
`core` keeps them.

| Smithy-Java module and symbols | Nupp package and module | Symbols that move there |
| --- | --- | --- |
| `client-core`: `ClientProtocol`, `ClientProtocolFactory` | `smithy-client`, `smithy.client.protocol` | `ClientProtocol`, `ProtocolError`, `ProtocolFailure`, `ProtocolRegistry` |
| `client-http`: `HttpClientProtocol`, `HttpErrorDeserializer`, `AmznErrorHeaderExtractor` | `smithy-client`, `smithy.client.http` | `HttpClientProtocol`, `HttpErrorDeserializer`, `KnownErrorFactory`, `UnknownErrorFactory`, `HeaderErrorExtractor`, `AmznErrorHeaderExtractor`, `ErrorPayloadParser`, `DEFAULT_ERROR_PAYLOAD_PARSER` |
| `client-http-binding`: `HttpBindingClientProtocol`, `HttpBindingErrorFactory`, beside `http-binding` | `smithy-binding`, `smithy.binding.protocol` | `HttpBindingClientProtocol`, `HttpBindingErrorFactory`, `HttpBindingFactory` |
| `aws-client-restjson`: `RestJsonClientProtocol` | `smithy-aws`, `smithy.aws.restjson` | `RestJsonClientProtocol`, renamed from `RestJson1Protocol` |
| `core` serde `Codec` and `ShapeSerializer`; `json-codec` `JsonCodec` | `smithy-schema` and `smithy-codec`, unchanged | none |

`client-http` gets no package of its own: the architecture lists none, and
`smithy-http` cannot hold it, because `HttpClientProtocol` implements
`ClientProtocol` in `smithy-client`, which imports `smithy-http`. So it is
a module of `smithy-client`. `smithy.client` and `smithy.client.http`
export the moved names, `smithy.binding` exports `HttpBindingClientProtocol`,
`HttpBindingErrorFactory` and `HttpBindingFactory`, and `smithy.aws` exports `RestJsonClientProtocol`.
`DEFAULT_KNOWN_ERROR_FACTORY` moves into `smithy.client.http` with
`KnownErrorFactory`, as an export of that module that `smithy.client`
does not re-export.
`smithy.protocol` is removed, and `smithy-codec` keeps only `smithy.codec`,
whose source roots shrink to `smithy-model` and `smithy-schema`: it drops
`smithy-http` and `smithy-endpoints`, which only `smithy.protocol` needed.

The package graph stays acyclic with one order change: `smithy-client`
builds before `smithy-binding`, because the binding package now imports
`smithy.client`.

The edges below use the architecture's `## Dependency direction` key,
`A -> B`: B imports A, with the left side exactly B's `src_roots` in
`scripts/bootstrap.sh` once the move lands. The move changes only these
lines; every other package keeps its roots.

```text
smithy.model, smithy.schema -> smithy.codec
smithy.model, smithy.schema, smithy.http, smithy.endpoints, smithy.codec -> smithy.client
smithy.model, smithy.schema, smithy.http, smithy.endpoints, smithy.codec, smithy.client -> smithy.binding
smithy.model, smithy.schema, smithy.http, smithy.endpoints, smithy.codec, smithy.binding, smithy.client -> smithy.aws
```

`smithy-conformance`'s test roots, which the runner task points at the
landed restJson1 protocol in `smithy-codec`, move with it: after the move
they hold `smithy-aws` and the packages it imports, so the test-only
invoker builds on `RestJsonClientProtocol`.

No moved `smithy.client` module names a binding type: after §D6,
`HttpErrorDeserializer` reads modeled errors through `KnownErrorFactory`,
and only `smithy.binding.protocol` names `HttpBindingFactory`. So every
`smithy.binding` to `smithy.client` edge points one way.

The fixed order in `scripts/bootstrap.sh` and `scripts/check-all.sh`
becomes `smithy-model smithy-compat smithy-schema smithy-http smithy-codec
smithy-endpoints smithy-client smithy-binding smithy-dynamic
smithy-transport smithy-aws smithy-endpoint-compiler smithy-codegen
smithy-conformance`. `smithy.client` imports neither `smithy.binding` nor
`smithy.aws`, and no generic package gains an import of `smithy.aws`.

`HttpBindingFactory` moves unchanged as the seam between
`HttpBindingClientProtocol` and the binding code. Smithy-Java's
`HttpBindingClientProtocol` holds an `HttpBinding` from `http-binding`
directly. `HttpBinding` and its serializers belong to
`http-bindings-schema-extensions`, so the segment design, the first to
build binding code, replaces `HttpBindingFactory` with `HttpBinding` inside
`smithy.binding`; this design defines no binding symbol.

Rationale: Smithy-Java is the structural reference (AR2.2), and the landed
placement in `smithy-codec` existed only because that package builds
before `smithy-binding`. Rejected alternative: keep `smithy.protocol` in
`smithy-codec` behind `HttpBindingFactory` and record the difference; it
splits a protocol from its binding code and puts an AWS protocol in a
generic package. Consequence: `smithy.binding` depends on `smithy.client`,
a restJson1 client needs `smithy-aws`, and the generic `DynamicClient`
receives its protocol through a `ProtocolRegistry` it is given, never by
importing `smithy.aws`. Validation: the `smithy.compat` boundary check
gains the rules below, and scope `core.restjson1` reports the same status
for every case before and after the move.

- `smithy.codec` may not import `smithy.http`, `smithy.endpoints`,
  `smithy.client` or `smithy.binding`.
- `smithy.client` may not import `smithy.binding` or `smithy.dynamic`.

The architecture already places the protocols this way: #55 (`24a693b`)
revised its `## Components`, `## Dependency direction`, mappings R3 and R11
and `## Major component contracts` to match this decision.

### D7 JsonSettings

`smithy.codec.jsonsettings.JsonSettings` replaces `JsonPolicy` with the same
fields and defaults. `JsonCodec.new(settings: JsonSettings): JsonCodec`
replaces `JsonCodec.new(policy: JsonPolicy)`, and the field
`JsonCodec.policy` becomes `JsonCodec.settings`. The constructor of
`JsonShapeSerializer`, which takes the policy today, takes `JsonSettings`;
`JsonShapeDeserializer` has no public constructor, and its private reader
takes the settings from `JsonCodec:createDeserializer`. `smithy.codec`
exports `JsonSettings` and no longer exports `JsonPolicy`.

## Algorithms

`ProtocolTestCorpus.load(sources, service, filter)`:

1. Add each source to `ModelAssembler.create(LoadOptions(service = service, ...))`
   and assemble; a broken result fails with `kind = "model"`, naming the
   first `ERROR` event's source label.
2. Build the registry with `SchemaRegistry.fromModel`; a `RegistryError`
   fails with `kind = "shape"`.
3. For each operation of the service in model order, read
   `smithy.test#httpRequestTests` and `smithy.test#httpResponseTests`; for
   each error the operation names, read `smithy.test#httpResponseTests`
   and set `error` to the error's shape ID. A trait entry with a missing
   required member or a wrong JSON type fails with `kind = "trait"` and the
   entry's `id`.
4. Construct `params` with `Value.construct` against the input, output or
   error schema, after replacing each string `"NaN"`, `"Infinity"` or
   `"-Infinity"` at a float or double position with that number, as
   smithy-java's `ProtocolTestDocument` does, since `Value.construct`
   accepts only numbers there; a validation error fails with
   `kind = "trait"`.
5. Drop entries whose `appliesTo` is `"server"`. Keep an entry whose
   protocol is not in `filter.protocols`, or whose ID is in `filter.skip`,
   as an `IgnoredTestCase` with its reason; fail on a request case ID seen
   twice, or a response or error case ID seen twice, with
   `kind = "duplicate-id"`. A request case and a response case may share an
   ID, as 12 pairs in the fixture do.

`ProtocolTestRunner:run(scope, corpus)`, for each operation, then each
case in trait order:

1. An ignored case is `UNSUPPORTED` with its reason and its kind.
   `IgnoredTestCase` holds only the case ID and reason, as Smithy-Java's
   holds only the ID, so the runner reads the kind back from the trait
   entries by ID, in request, response, error order. The landed lookup
   also counts entries whose `appliesTo` is `"server"`, which step 5 of
   §D2 dropped, so it can name the wrong kind when a dropped case shares
   the ID of an ignored one; no corpus case does today.
   `smithy-nupp-rewrite-core-protocol-contract` makes the lookup skip
   `appliesTo: "server"` entries, with no public change.
2. A request case scripts one `ScriptedExchange(status = 200)`; a response
   or error case scripts `ScriptedExchange(status = code, headers, body)`.
   The runner creates a fresh `InMemoryTransport` from the script.
3. It builds `InvocationRequest` with the corpus model, service and
   operation, `params` for a request case or an empty structure for a
   response case, the endpoint `https://` plus `host` (default
   `example.com`), and the transport, and calls the invoker. A raised error
   becomes `ERROR` with a fixed reason; the error text is not kept.
4. A request case compares `transport:sent()[1]` with
   `assertRequestMatches`; no recorded request, or more than one, is a
   mismatch. A response case compares the outcome with
   `assertResponseMatches`.
5. It closes the transport and reads `liveResponses()` before close; a
   response the invoker left undisposed adds a mismatch.
6. No mismatch is `PASS`, or `XPASS` when the ID is in
   `filter.expectedFailures`; a mismatch is `FAIL`, or `XFAIL` when the ID
   is in `filter.expectedFailures`.

`assertBodyEquals(mediaType, expected, actual)`: with no expected body,
return no mismatch. For `application/json` or a media type ending in
`+json`, decode both with `serde.json` and compare the values recursively:
objects by key set and value, arrays by position, numbers by numeric value.
An actual body that does not parse is one mismatch. Any other media type
compares bytes.

## Lifecycle and failure

The runner owns each case's `InMemoryTransport` and closes it once, after
the comparison, on every path including an invoker error. The invoker
borrows the transport and must dispose each response it receives; the
runner turns a leaked response into a mismatch rather than closing it
silently, so a pipeline that leaks fails its case. The corpus, its model
and its registry are immutable after load and may be shared by concurrent
runs; a runner holds no mutable state, so runs in parallel coroutines need
no lock. Every comparator is pure and allocates only its mismatch list.

Failures are values: `CorpusError` for an unloadable corpus,
`ProtocolTestResult` with `ERROR` for an invoker that raised, and
`Mismatch` for a difference. A `Mismatch` keeps at most 256 bytes of each
of its expected and actual texts, and `assertDocumentEquals` writes `***`
for both texts of a member whose schema has `smithy.api#sensitive`. Error
reasons are fixed strings, so no invoker error text reaches a report.

`ApiOperation` values are immutable and their schemas belong to the
registry that built them, so they live as long as that registry. The D6 and
D7 revisions add no state and change no lifetime.

## Integration

| Exchanged type or contract | Producer | Consumer |
| --- | --- | --- |
| `ApiOperation`, `ApiService` | core (§D5); generated operations from the codegen design, and `DynamicOperation` and `DynamicApiService` from the segment in `smithy.dynamic` | protocols (§D6), binding, client pipeline |
| `SchemaGuidedDocumentBuilder`, `TypeRegistry` | core (§D5) | `DynamicOperation`'s builders and error registry; `HttpErrorDeserializer` |
| `ClientProtocol`, `ProtocolRegistry` in `smithy.client` | core (§D6, §D8) | the client pipeline calls `ClientProtocol`; clients select through `ProtocolRegistry` |
| `KnownErrorFactory`, `UnknownErrorFactory` in `smithy.client.http` | core (§D6, §D8) | `HttpErrorDeserializer` calls them; `smithy.binding` implements `KnownErrorFactory` |
| `HttpBindingClientProtocol`, `HttpBindingErrorFactory`, `HttpBindingFactory` in `smithy.binding` | core (§D6, §D8) | protocols that extend `HttpBindingClientProtocol`; the segment replaces `HttpBindingFactory` with the binding area's `HttpBinding` |
| `RestJsonClientProtocol` in `smithy.aws` | core (§D8) | segment, dynamic and generated clients, through a `ProtocolRegistry` the provider builds |
| `JsonSettings`, `JsonCodec` | core (§D7) | protocols and binding |
| `OperationInvoker`, `InvocationRequest`, `InvocationOutcome` | core (§D4) | segment binds `DynamicClient` over `ClientPipeline.execute` |
| `ProtocolTestRunner`, `ProtocolTestReport` | core (§D4) | segment `segment.*` scopes, the checkpoint, `assess-sdk-behavior` |
| `InMemoryTransport`, `ScriptedExchange` | core (landed) | runner, segment, client and transport tests |

Proposed architecture edits, which belong in a revision of
`smithy-nupp-rewrite-architecture` and are not decided here. They are
posted on #27; the protocol placement of §D8 already merged in #55.

- `## Runtime schemas` says `smithy.schema` owns an interned `ShapeId`.
  The landed `ShapeId` lives in `smithy.model` with text equality, as
  Smithy-Java's `ShapeId` lives in `smithy-model` with value equality;
  schemas, not IDs, are interned. The edit names `smithy.model` as the
  owner and drops "interned" for `ShapeId`.
- `## Migration increments`, `## Segment` and the checkpoint task name
  `ScriptedTransport`; the landed scripted transport is
  `smithy.http.testing.memory.InMemoryTransport`. The edit uses the landed
  name.
- Smithy-Java's `ClientProtocol.createRequest` takes a client `Context`.
  The core keeps the landed signature without one. `ClientProtocol` now
  lives in `smithy.client`, so the client design, which owns the
  invocation context, may add it as a revision of this contract.
- Five Smithy-Java departures need decision rows. Two have the reason
  "missing feature": the `HttpBindingFactory` seam stands in for
  `HttpBinding` until the segment builds binding code, and `ClientProtocol`
  omits `Context` until the client design defines one. The third has the
  reason "a bug": `assertUriEquals` lets a case's `queryParams` allow extra
  query parameters, as the Smithy compliance-test spec says, where
  Smithy-Java's `Assertions.assertQueryParamsEquals` requires the two sets
  to be equal. The spec's `queryParams` entry reads "`queryParams` applies
  no constraints on additional query parameters"
  (https://smithy.io/2.0/additional-specs/http-protocol-compliance-tests.html,
  HTTP request test case, `queryParams`). The fourth has the reason "missing
  feature": Smithy-Java's `SchemaGuidedDocumentBuilder.errorCorrection` is a
  `TODO` that returns the builder unchanged, while this design's fills each
  required member that has no default, so a loaded output with a missing
  required member matches a generated one, whose builders correct it. The
  fifth has the reason "a bug": Smithy-Java's `SchemaGuidedDocumentBuilder`
  drops an unknown union member, since its member consumer stores by member
  index only, and its `build` then raises for that union; its generated
  unions keep the member as `$unknown`, so its loaded and generated values
  differ. This design's builder keeps it under `$unknown`, as the landed
  `Value` and JSON codec do, in the slot of `values` after the last member,
  with no other field. These rows are proposals only, posted on #27 as D9 to
  D13
  (https://github.com/nupp-lang/smithy-nupp/issues/27#issuecomment-7628179869),
  and are not in the architecture yet. It must take the first two in a
  reviewed revision before the segment's binding tasks start; the segment
  design names that revision as their prerequisite. This spec does not
  depend on any of them, because its tasks build no binding code.
- `model-ingestion` reads Smithy JSON AST only; the IDL is not supported.
  The edit states that JSON AST is the preview's model input format.

## Tests

- Corpus (§D2): the restJson1 corpus loads with every case of the
  `restjson1.json` fixture and the same skip reasons; a model with a broken
  shape, a trait entry with a missing `method`, a duplicate case ID and a
  `params` value of the wrong type each fail with the named `CorpusError`
  kind; `appliesTo: "server"` entries are dropped.
- Comparators (§D3): each comparator passes on an equal input and reports
  one mismatch for each changed part; JSON bodies equal with reordered keys
  and `1` against `1.0`; mismatch texts stop at 256 bytes; a sensitive
  member's mismatch holds `***`.
- Runner (§D4): with the test-only invoker over the body-only binding, the
  `core.restjson1` scope reports every case that exercises no HTTP binding
  trait `PASS` and every other case `XFAIL` with its trait, and no `FAIL`,
  `ERROR` or `XPASS`; the computed `expectedFailures` list equals the cases
  whose `params` set a binding-trait member or whose URI has a label; an invoker that raises gives
  `ERROR`; an invoker that leaks a response gives `FAIL`; an
  `expectedFailures` entry that passes gives `XPASS`; every transport is
  closed once; the `smithy.compat` boundary check fails a fixture where
  `smithy.conformance` imports `smithy.client`.
- ApiOperation (§D5): a test-only implementation answers `name`,
  `idempotencyTokenMember` and the stream members by the traits, finding
  and missing as they say, whether `smithy.api#streaming` sits on the
  member's target or on the member itself.
- Document builder (§D5): `SchemaGuidedDocumentBuilder` deserializes the
  slice's `GetItemOutput` from JSON into a Document equal to the one
  `Document.ofStruct` gives, keeps an unknown union member under
  `$unknown`, fills required members in `errorCorrection` and leaves a
  required union member absent, raises on a target that is not a
  structure or union and on `build` of a union with no known or unknown
  member, and builds a union that holds only an unknown member; a
  `TypeRegistry` composed from generated-style and Document factories
  returns each by ID, operation entries first.
- Protocol revision (§D6): the landed restJson1 tests pass with
  `ApiOperation`; `payloadCodec` returns the JSON codec; a modeled error
  reads through the `KnownErrorFactory` it was given and an unmatched one
  through `UnknownErrorFactory`, and `httperror.nupp` names no
  `HttpBindingFactory`; for a model whose service declares an error, a
  test-only loaded operation built over that model and its registry, and a
  hand-built generated-style operation, give the same `errorSchemas()`
  (operation errors only), the same `errorRegistry()` IDs, and the same
  `ProtocolFailure` code and schema for that service error; code
  resolution follows the §D6 table: a header `other.ns#Foo` resolves to
  that ID when the registry has it, else to `<service ns>#Foo`; a header
  `Foo` resolves in the service namespace; a body `__type` of
  `other.ns#Foo:http://x` resolves to `<service ns>#Foo`, and to the
  unknown-error failure when only `other.ns#Foo` exists; a body `Foo`
  resolves in the service namespace; a body that does not decode gives the
  unknown-error failure; a header with no matching error never reads the
  body; the
  `core.restjson1` scope gives the same statuses before and after.
- Protocol move (§D8): the moved restJson1 and registry tests pass in
  their new packages through `RestJsonClientProtocol`; the boundary check
  fails a fixture where `smithy.codec` imports `smithy.client`; `smithy.protocol` no longer
  resolves; the new `surface.json` snapshots of `smithy-client`,
  `smithy-binding` and `smithy-aws` list every moved name with its D6
  signature; the `core.restjson1` scope gives the same statuses before and
  after.
- Build order (§D8): the boundary check fails a fixture where
  `smithy.client` imports `smithy.binding`, and the generated manifests
  match the new order.
- JsonSettings (§D7): the landed JSON codec tests pass with `JsonSettings`
  and the default values are unchanged.

## Oracles

| Role | Oracle | Cases |
| --- | --- | --- |
| restJson1 request serialization | `smithy-lang/smithy` restJson1 `httpRequestTests` at `e346e442ca51d3674b71639b5665bd2cc7d83c62` | the 26 request cases of `packages/smithy-aws/tests/fixtures/restjson1.json`, scope `core.restjson1` |
| restJson1 response parsing | the same source's `httpResponseTests` | the 27 response cases, scope `core.restjson1` |
| restJson1 modeled errors | the same source's error `httpResponseTests` | the 11 error cases, scope `core.restjson1` |
| Skipped cases | the fixture's `skipped` list | 14 cases, reported `UNSUPPORTED` with their recorded reasons; the 2 `server-only` entries are dropped by §D2 step 5 |

With the body-only binding the `core.restjson1` scope reports 62 `PASS`,
2 `XFAIL` and 14 `UNSUPPORTED` of its 78 results. The 2 `XFAIL` are the
request and response cases of `RestJsonSimpleScalarProperties`, with the
reason `needs HTTP binding: httpHeader`; the other cases that set a
header-bound member are among the skipped.

Wire details these cases pin, such as header list joining, timestamp
formats and JSON member names, are left to the cases. The segment's
`segment.*` scopes are the segment design's oracle and run through the same
runner.

## Commands

| Evidence | Command |
| --- | --- |
| Stub build of a package | `sh scripts/pkg.sh smithy-conformance check`, and the same for `smithy-schema` and `smithy-codec` |
| Package tests | `sh scripts/pkg.sh <package> test` |
| Model validation | `sh scripts/pkg.sh smithy-model test`, whose loader, closure and malformed tests assemble and validate `services/slice/model/slice.json` and the fixtures |
| Pin, surface and boundaries | `nupp run src/smithy/compat/main.nupp verify` from `packages/smithy-compat`, as `scripts/check-all.sh` runs it |
| Everything `Smithy Nupp` runs | `sh scripts/check-all.sh` |
| Rewrite documents | `python3 .github/rewrite/check_rewrite_docs.py rewrites --specs specs` |

## Decisions implemented

Each claim names the task that proves it.

- D1 (Nupp-native runtime): `core-api-operation` proves it, building its
  new and revised modules with the pinned compiler through `bin/nupp`.
- D3 (one `ClientPipeline`): `core-oracle-runner` proves the oracle runs
  only through an injected invoker, and `core-protocol-contract` that
  loaded and generated-style operations give protocols one `ApiOperation`
  view with the same error answers.
- D4 (schema-owned extensions): `core-json-settings` proves the negative
  invariant for codec state: `JsonCodec` and `JsonSettings` hold only
  immutable settings and no table keyed by schema.
- D5 (binding wraps codecs): `core-protocol-move` proves
  `HttpBindingClientProtocol` sits with the binding code and passes its
  codec to it, as Smithy-Java's does (§D8).
- Mappings: `core-document-builder` proves R1, `core-protocol-contract` R2,
  and `core-protocol-move` R11 and the protocol half of R3.

Requirements AR1, AR2, AR4, AR6, AR7 and AR8 are carried out as
`## Requirements` maps them.

## Task order

The oracle comes first, as the architecture's core task requires: the
corpus and the comparators depend only on the case records this PR lands,
so they run in parallel, and the runner needs both. The corrections run
after the oracle so that the protocol revision is proved by the
`core.restjson1` scope before and after its change. `ApiOperation` and
`JsonSettings` and `SchemaGuidedDocumentBuilder` run in parallel; the
protocol revision needs all three, since error matching reads
`errorRegistry()` and loaded outputs build through the document builder. The build-order change then moves
`smithy-client` ahead of `smithy-binding` while both packages are still
empty, so the code move that follows changes no script order. The package
move comes last so that it is a
pure relocation of reviewed signatures, proved by the same
`core.restjson1` statuses, and it lands before the segment builds any
binding, client or `smithy-aws` code, which the segment's
`Depends on spec:` on this spec guarantees. The segment's first implementation leaf
waits on this whole spec through `Depends on spec:`, so it builds on the
revised protocol contract, not the landed one.

## Breaking changes from previous version

None. Smithy Nupp has no released version, so the renames of
`JsonPolicy` and `RestJson1Protocol`, the protocol and `TypeRegistry`
signature changes and the removal of `smithy.protocol`
break no published surface; each is recorded in `## Symbols and signatures`
and moves the next `0.y` minor under the architecture's compatibility
policy.

PRs: split

## Tasks

- [x] `smithy-nupp-rewrite-core-oracle` Prepare the protocol test oracle
  - [x] `smithy-nupp-rewrite-core-oracle-inputs` Load and compare protocol test cases (**PARALLEL**)
    - [x] `smithy-nupp-rewrite-core-oracle-corpus` Build the restJson1 corpus and its loader (AR1, AR6, AR8, §D2)
      - `packages/smithy-conformance/corpus/restjson1.json` holds every request, response and error case of `packages/smithy-aws/tests/fixtures/restjson1.json` as `smithy.test` traits, with that fixture's source commit, and the 16 skipped cases with their reasons.
      - `ProtocolTestCorpus.load` and `ProtocolTestCorpus:operation` replace their stub bodies with the D2 algorithm, keeping every stub signature.
      - Tests prove the corpus loads with 26 request, 27 response and 11 error cases, and each `CorpusError` kind in `## Tests`; `sh scripts/pkg.sh smithy-conformance test` passes.
      - It imports only `smithy.model`, `smithy.schema` and `smithy.http`; rollback reverts this PR alone.
    - [x] `smithy-nupp-rewrite-core-oracle-assertions` Build the protocol test comparators (AR6, AR8, §D3)
      - Every function in `packages/smithy-conformance/src/smithy/conformance/assertions.nupp` replaces its stub body, keeping its signature.
      - Tests prove each comparator assertion in `## Tests`, including reordered JSON keys, numeric equality, the 256-byte bound and a sensitive member's `***`; `sh scripts/pkg.sh smithy-conformance test` passes.
      - It changes no other package; rollback reverts this PR alone.
  - [x] `smithy-nupp-rewrite-core-oracle-runner` Run protocol test cases through an injected invoker (AR3, AR4, AR6, AR8, §D4)
    - `ProtocolTestRunner:run`, `ProtocolTestReport:count` and `ProtocolTestReport:passed` replace their stub bodies with the D4 algorithm, keeping every stub signature.
    - `packages/smithy-conformance/tests/helpers/` holds the D4 body-only `HttpBindingFactory` and a test-only invoker over `RestJsonClientProtocol`, that binding and `InMemoryTransport`, and computes `expectedFailures` from the corpus by the D4 rule, failing its own test when the request and response cases of a shared ID disagree; `scripts/bootstrap.sh` gives `smithy-conformance` those helpers and the `smithy-endpoints`, `smithy-codec`, `smithy-client`, `smithy-binding` and `smithy-aws` sources as test roots.
    - Scope `core.restjson1` reports `PASS` for every case that exercises no HTTP binding trait and `XFAIL` with its trait for the rest, and no `FAIL`, `ERROR` or `XPASS`.
    - The doc comment on `assertUriEquals` in `packages/smithy-conformance/src/smithy/conformance/assertions.nupp` no longer cites Smithy-Java for its query rule, as §D3 says.
    - Tests prove the `ERROR`, leaked-response `FAIL`, `XPASS` and single-close cases in `## Tests`.
    - `packages/smithy-compat/src/smithy/compat/boundaries.nupp` forbids `smithy.conformance` from importing `smithy.client`, `smithy.dynamic`, `smithy.aws`, `smithy.transport` and `smithy.codegen`, with a boundary test fixture; the compat `verify` command and `sh scripts/pkg.sh smithy-compat test` pass.
    - It proves decision D3 for the oracle: no source under `packages/smithy-conformance/src/` names a client type. Rollback reverts this PR alone.
- [x] `smithy-nupp-rewrite-core-corrections` Align the landed contracts with Smithy-Java
  - [x] `smithy-nupp-rewrite-core-corrections-base` Add the missing operation view, document builder and settings name (**PARALLEL**)
    - [x] `smithy-nupp-rewrite-core-api-operation` Add ApiOperation and ApiService (AR1, AR2, AR7, §D5)
      - Door: one-way: `ApiOperation` and `ApiService` become exports of `smithy.schema` that protocols, bindings, clients, generated operations and `smithy.dynamic`'s `DynamicOperation` implement or call.
      - The four default methods of `ApiOperation` replace their stub bodies, `smithy.schema` exports `ApiOperation` and `ApiService`, and `packages/smithy-schema/surface.json` is regenerated with the compat `surface --update` command; `OperationSchema` and `SchemaRegistry` keep every landed field and signature.
      - Tests prove the `ApiOperation` assertions in `## Tests` through a test-only implementation; `sh scripts/pkg.sh smithy-schema test` passes.
      - It proves decision D1. Rollback reverts this PR alone.
    - [x] `smithy-nupp-rewrite-core-document-builder` Add SchemaGuidedDocumentBuilder and widen TypeRegistry (AR1, AR2, AR7, §D5)
      - Door: one-way: `SchemaGuidedDocumentBuilder` becomes an export of `smithy.schema`, with Smithy-Java's constructor `constructor(self, target: Schema, service: model.ShapeId)` and three private fields the surface snapshot lists, `target: Schema`, `service: model.ShapeId` and `values: {Document?}`, and `TypeRegistry`'s `Factory`, `createBuilder` and `deserialize` signatures, and with them `TypeRegistryBuilder:putType`'s factory, widen to any value; `DynamicOperation`, generated clients and `HttpErrorDeserializer` build values through them.
      - `SchemaGuidedDocumentBuilder` replaces its stub bodies, `TypeRegistry` takes the §D5 signatures, `smithy.schema` exports the builder, and `packages/smithy-schema/surface.json` is regenerated, listing the builder with exactly the private fields `target`, `service` and `values` and its stubbed methods, as the `Door:` line names them.
      - Tests prove the document-builder assertions in `## Tests`, and the landed `TypeRegistry` tests pass with generated-style builders; `sh scripts/pkg.sh smithy-schema test` passes.
      - `packages/smithy-schema/tests/apioperationtest.nupp` adds the stream-member case in `## Tests` whose `smithy.api#streaming` sits on the member itself.
      - It proves mapping R1: loaded values and generated values use one `ShapeBuilder` and `TypeRegistry` path. Rollback reverts this PR alone.
    - [x] `smithy-nupp-rewrite-core-json-settings` Rename JsonPolicy to JsonSettings (AR2, AR7, §D7)
      - Door: one-way: `smithy.codec` replaces the export `JsonPolicy` with `JsonSettings`, and `JsonCodec.new` and the `JsonShapeSerializer` constructor take it.
      - `JsonCodec` and `JsonShapeSerializer` take `JsonSettings` as D7 gives, and `JsonShapeDeserializer`'s private reader gets it from `JsonCodec:createDeserializer`; `JsonPolicy` is removed; `smithy.codec` exports `JsonSettings`; `packages/smithy-codec/surface.json` is regenerated.
      - The landed JSON codec and restJson1 tests pass unchanged in behavior: `sh scripts/pkg.sh smithy-codec test` runs the JSON codec tests and, since the move, `sh scripts/pkg.sh smithy-aws test` the restJson1 tests.
      - It proves decision D4 for the codec: `JsonCodec` and `JsonSettings` hold only immutable settings and add no table keyed by schema outside a schema extension.
      - The JSON codec benchmark is not rerun: no algorithm changes. Rollback reverts this PR alone.
  - [x] `smithy-nupp-rewrite-core-protocol-contract` Revise the protocol contract to Smithy-Java's shape (AR2, AR3, AR7, §D6)
    - Door: one-way: `ClientProtocol`, `HttpBindingFactory`, `HttpBindingClientProtocol` and `HttpErrorDeserializer` signatures change, `HeaderErrorExtractor` gains `resolveId`, `ErrorPayloadParser` takes Smithy-Java's `extractErrorType` and `parsePayload`, `DEFAULT_ERROR_PAYLOAD_PARSER` and `DEFAULT_KNOWN_ERROR_FACTORY` are new exports, the public static `RestJson1Protocol.errorCode` is removed, `ProtocolRegistry` factories and `RestJson1Protocol` take the service, `ProtocolFailure` gains `value`, error codes resolve by Smithy-Java's header and body rules (a body code only in the service namespace), and `KnownErrorFactory`, `UnknownErrorFactory` and `HttpBindingErrorFactory` are added; binding, client, dynamic and generated code call them.
    - The signatures in D6 replace the landed ones in place in `smithy.protocol`, `payloadCodec` moves to `ClientProtocol`, `deserializeResponse` reads `operation:outputBuilder()`, `HttpErrorDeserializer` takes `knownErrorFactory` and `unknownErrorFactory` in place of the `bindings` argument, and `HttpBindingErrorFactory:createError` replaces its stub body.
    - `HttpErrorDeserializer` follows the §D6 steps and code-resolution table over the composed `typeRegistry` it is given, `HeaderErrorExtractor` gains `resolveId`, `ErrorPayloadParser` takes Smithy-Java's `extractErrorType` and `parsePayload`, `DEFAULT_ERROR_PAYLOAD_PARSER` is exported, `smithy.protocol.errorfactory` exports `DEFAULT_KNOWN_ERROR_FACTORY`, `ProtocolRegistry` factories and `RestJson1Protocol` take the service, and `ProtocolFailure` gains `value`.
    - Every landed implementer of a changed interface takes the new signatures: `AmznErrorHeaderExtractor` and the `HeaderErrorExtractor`, `HttpBindingFactory` and `ProtocolRegistry` stand-ins in `packages/smithy-aws/tests/restjson1test.nupp` and `packages/smithy-client/tests/registrytest.nupp`; `testErrorBodyParseFailure` expects the unknown-error failure, as §D6 says; `RestJson1Protocol.errorCode` is removed and `testErrorCodeSanitization` checks the same 11 fixture cases through `AmznErrorHeaderExtractor:errorCode`, `resolveId` and `DEFAULT_ERROR_PAYLOAD_PARSER:extractErrorType` with the §D6 expected IDs.
    - The conformance helpers gain a test-only `ApiOperation` over the corpus model and registry that meets the §D5 loaded-view contract, reading service errors from the model; the test-only invoker and body-only binding take the new signatures, and scope `core.restjson1` reports the same status for every case as before the change.
    - The runner's ignored-case kind lookup skips `appliesTo: "server"` entries, and the expected-failures helper lists a labeled operation's request cases only, as §D4 says, with no change to `packages/smithy-conformance/surface.json`; tests prove an ignored case that shares the ID of a dropped `server` case reports its own kind, and a response case of a labeled operation is not listed.
    - In `packages/smithy-schema/src/smithy/schema/documentbuilder.nupp`, the constructor's doc comment says it starts `values` empty, as §D5 says, not that it sizes it; the builder's doc comment says an unknown union member's `$unknown` holds only `{tag = name}`; `sh scripts/pkg.sh smithy-schema test` passes.
    - A test over a model whose service declares an error proves a test-only loaded operation built from that model and its registry and a hand-built generated-style operation give the same `errorSchemas()`, `errorRegistry()` IDs and `ProtocolFailure` code and schema for it, and proves each header and body code-resolution case in `## Tests`.
    - The protocol names were exported from no package root before the move, so the proof of the new signatures is each package's `check` plus the landed restJson1 and registry tests passing through them: since the move, `sh scripts/pkg.sh smithy-client check`, `sh scripts/pkg.sh smithy-binding check` and `sh scripts/pkg.sh smithy-aws check`, the restJson1 tests in `sh scripts/pkg.sh smithy-aws test` and the registry tests in `sh scripts/pkg.sh smithy-client test`, while `sh scripts/pkg.sh smithy-codec test` runs only `jsoncodectest.nupp`; `sh scripts/pkg.sh smithy-conformance test` passes, and `packages/smithy-codec/surface.json` does not change.
    - It proves mapping R2 and the operation half of decision D3; rollback reverts this PR alone.
  - [x] `smithy-nupp-rewrite-core-protocol-build-order` Build smithy-client before smithy-binding (AR4, AR8, §D8)
    - `scripts/bootstrap.sh`, `scripts/check-all.sh` and `scripts/test-bootstrap.sh` use the D8 package order, and `smithy-binding`'s source roots add `smithy-client`; `sh scripts/bootstrap.sh --verify`, `sh scripts/test-bootstrap.sh` and `sh scripts/check-all.sh` pass.
    - `packages/smithy-compat/src/smithy/compat/boundaries.nupp` forbids `smithy.client` from importing `smithy.binding` and `smithy.dynamic`, with a failing fixture; the compat `verify` command and `sh scripts/pkg.sh smithy-compat test` pass.
    - It moves no source file and changes no public name; rollback reverts this PR alone.
  - [x] `smithy-nupp-rewrite-core-protocol-move` Move the protocols to Smithy-Java's packages (AR2, AR4, AR7, §D8)
    - Door: one-way: `smithy.protocol` is removed, its names become exports of `smithy.client`, `smithy.client.http`, `smithy.binding` and `smithy.aws`, and `RestJsonClientProtocol` replaces `RestJson1Protocol`; every client, binding and provider imports them from there.
    - Each symbol moves to the package and module the D8 table names, with its D6 signature unchanged except the rename; `packages/smithy-codec/src/smithy/protocol/` is gone, and the restJson1 and registry tests and `tests/fixtures/restjson1.json` move with their code.
    - `scripts/bootstrap.sh` and `scripts/test-bootstrap.sh` give `smithy-codec` only the `smithy-model` and `smithy-schema` source roots and point `smithy-conformance`'s test roots at `smithy-aws`; `sh scripts/bootstrap.sh --verify` passes.
    - `smithy.client`, `smithy.binding` and `smithy.aws` export the moved names from their roots, and their new `surface.json` snapshots, made with the compat `surface --update` command, list each moved name with its D6 signature; `packages/smithy-codec/surface.json` keeps only `smithy.codec`'s names.
    - `packages/smithy-compat/src/smithy/compat/boundaries.nupp` forbids `smithy.codec` from importing `smithy.http`, `smithy.endpoints`, `smithy.client` and `smithy.binding`, with a failing fixture, and the compat `verify` command passes.
    - `DEFAULT_KNOWN_ERROR_FACTORY` moves with `KnownErrorFactory`, as §D8 says, and one `serdeMessage` helper, not exported from `smithy.client`, replaces the two copies in `httperror.nupp` and `errorfactory.nupp`.
    - Tests prove a cancellation raised inside a known-factory read, on the header path and on the body path, propagates out of `HttpErrorDeserializer:createError` unchanged.
    - Scope `core.restjson1` reports the same status for every case as before the move, through the test-only invoker now built on `RestJsonClientProtocol`, and `sh scripts/check-all.sh` passes.
    - It proves mapping R11, the protocol half of mapping R3, and decision D5. Rollback reverts this PR alone, since no later task builds on the new packages before it merges.
