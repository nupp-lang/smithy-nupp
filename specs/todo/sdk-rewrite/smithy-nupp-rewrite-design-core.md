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
   extensions, and no core package SHALL import `smithy.client`,
   `smithy.dynamic`, `smithy.aws`, `smithy.transport` or generated services
   (AR4.1, AR4.2).
4. The oracle runner SHALL close every transport and response it opens
   exactly once, and SHALL report malformed cases and invoker failures as
   results, not crashes (AR6.1, AR6.2).
5. Each revised public name or signature SHALL be listed with its effect on
   the `0.y` surface and proved by the `smithy.compat` surface check
   (AR7.1, AR7.2).
6. Every task SHALL use the pinned compiler, land in its own PR, and pass
   its owned commands and `Smithy Nupp` (AR8.1, AR8.2).

## Scope

This design owns the core areas in the architecture's
`## Major component contracts`: `model-ingestion`, `runtime-schemas`,
`runtime-values`, `http-message-primitives`, `codec-primitives`,
`protocol-implementations` and `testing-conformance`. It carries reference
mappings R1 and R2 and the protocol half of R3. It owns the codec's
`JsonCodec` schema extension and no HTTP binding extension: both binding
extension families, `HttpBindingSerializer` and `HttpBindingDeserializer`
belong to `smithy-nupp-rewrite-design-binding`, and the segment design
names the slice of them `GetItem` uses.

Files in core packages that belong to other areas stay with their owners:
`packages/smithy-http/src/smithy/http/transport.nupp`, `transfer.nupp`,
`checksum.nupp` and `eventstream.nupp` belong to the transport design, and
`packages/smithy-endpoints` belongs to the endpoints design. This design
neither changes nor re-owns them.

### D1 Landed contract audit

Each row records the area's landed source, its verdict against the
architecture and Smithy-Java, and the design section that changes it.
"Unchanged" means the landed source is the contract and this design adds no
stub for it.

| Area | Landed source | Evidence | Verdict |
| --- | --- | --- | --- |
| `model-ingestion` | `packages/smithy-model/src/smithy/model/` (`ModelAssembler`, `ModelSource`, `LoadOptions`, `LoadLimits`, `ValidatedResult`, `ValidationEvent`, `ModelProvenance`) | PRs #4 and #8; `packages/smithy-model/surface.json`; loader, closure, malformed and determinism tests | Unchanged |
| `runtime-schemas` | `packages/smithy-schema/src/smithy/schema/schema.nupp`, `registry.nupp`, `traits.nupp`, `extension.nupp`, `operation.nupp`, `typeregistry.nupp` | PR #15; identity, registry, extension and type registry tests | Revised: `ApiOperation` and `ApiService` are missing (§D5) |
| `runtime-values` | `packages/smithy-schema/src/smithy/schema/value.nupp`, `document.nupp`, `serialization.nupp` | PR #15; value, document and redaction tests | Unchanged |
| `http-message-primitives` | `packages/smithy-http/src/smithy/http/request.nupp`, `response.nupp`, `headers.nupp`, `body.nupp`, `testing/memory.nupp` | PR #17; body, headers and memory tests | Unchanged |
| `codec-primitives` | `packages/smithy-codec/src/smithy/codec/codec.nupp`, `json.nupp` | PR #23; JSON codec tests and `bench/jsoncodec.bench.nupp` | Revised: `JsonPolicy` is Smithy-Java's `JsonSettings` (§D7) |
| `protocol-implementations` | `packages/smithy-codec/src/smithy/protocol/` (`ClientProtocol`, `HttpClientProtocol`, `HttpBindingClientProtocol`, `HttpErrorDeserializer`, `RestJson1Protocol`, `ProtocolRegistry`) | PR #23; restJson1 and registry tests over `tests/fixtures/restjson1.json` | Revised: operation type, `payloadCodec` and the restJson1 protocol's name (§D6) |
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
| `packages/smithy-codec/src/smithy/codec/jsonsettings.nupp` | stub | spec |

`scripts/bootstrap.sh` generates every package `nupp.lua`; this PR gives
`smithy-conformance` the source roots `smithy-model`, `smithy-schema` and
`smithy-http`, and `scripts/test-bootstrap.sh` expects them. `casestest.nupp` exists so the package's `test` command has a case to run
while the other bodies are stubs; the corpus task replaces it with its own
tests. The `ApiOperation` and `JsonSettings` modules are not exported from
their package `init.nupp` until their tasks wire them, so the landed
`surface.json` files of `smithy-schema` and `smithy-codec` do not change in
this PR.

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
`packages/smithy-codec/tests/fixtures/restjson1.json`, whose `source` names
`smithy-lang/smithy` at `e346e442ca51d3674b71639b5665bd2cc7d83c62`; the 16
cases that fixture lists under `skipped` become `TestFilter.skip` entries
with the same reasons.

### D3 Oracle comparators

`smithy.conformance.assertions`: `Mismatch`, `assertUriEquals`,
`assertHostEquals`, `assertHeadersEqual`, `assertBodyEquals`,
`assertDocumentEquals`, `assertRequestMatches` and `assertResponseMatches`,
the roles of Smithy-Java's `Assertions` and `ComparisonUtils`. Each returns
a list of mismatches, empty on a match, instead of throwing.

### D4 Oracle runner and invoker boundary

`smithy.conformance.runner`: `InvocationRequest`, `InvocationError`,
`InvocationOutcome`, `OperationInvoker`, `TestStatus`,
`ProtocolTestResult`, `ProtocolTestReport` and `ProtocolTestRunner`.
`OperationInvoker` is a function value. The runner never names a client
type, so `smithy.conformance` imports only `smithy.model`, `smithy.schema`
and `smithy.http`. Its one production invoker is the segment's binding of
`DynamicClient` over `ClientPipeline.execute`; this design's tests use a
test-only invoker over `RestJson1Protocol` and `InMemoryTransport` in
`packages/smithy-conformance/tests/helpers/`, which no production code
imports; the runner task gives `smithy-conformance` those helpers and the
`smithy-endpoints` and `smithy-codec` sources as test roots in
`scripts/bootstrap.sh`, which the boundary check does not scan as source.

The runner task adds one rule to `defaults()` in
`packages/smithy-compat/src/smithy/compat/boundaries.nupp`:
`smithy.conformance` may not import `smithy.client`, `smithy.dynamic`,
`smithy.aws`, `smithy.transport` or `smithy.codegen`.

### D5 ApiOperation and ApiService

`smithy.schema.apioperation`: `ApiService` and `ApiOperation`, with
Smithy-Java's method names (`schema`, `inputSchema`, `outputSchema`,
`errorSchemas`, `errorRegistry`, `effectiveAuthSchemes`, `service`,
`inputBuilder`, `outputBuilder`, `name`, `idempotencyTokenMember`,
`inputStreamMember`, `outputStreamMember`). The landed `OperationSchema`
record implements `ApiOperation`, so `SchemaRegistry:operation` keeps its
signature and the loaded path gains the interface. `smithy.schema` exports
both names. Smithy-Java's `boundResource`, event builder suppliers and
`ApiResource` are out of scope: no preview operation binds a resource or an
event stream.

### D6 Protocol contract revision

These signatures replace the landed ones in
`packages/smithy-codec/src/smithy/protocol/protocol.nupp`,
`httpbinding.nupp`, `httperror.nupp` and `restjson1.nupp`. Every other
member keeps its landed signature.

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
    deserializeResponse: function(self: ClientProtocol, operation: schema.ApiOperation, response: http.HttpResponse): (any?, ProtocolFailure?)
end

-- HttpBindingClientProtocol: payloadCodec moves up to ClientProtocol;
-- isSuccess, createRequest, deserializeResponse and createError take
-- schema.ApiOperation in place of schema.OperationSchema.
-- HttpErrorDeserializer.createError takes schema.ApiOperation.

export record RestJsonClientProtocol is HttpBindingClientProtocol
    constructor(self, codec: Codec, bindings: HttpBindingFactory, requestIdHeader: string?)
    function errorCode(headers: http.Headers, body: schema.Document?): string?
end
```

`deserializeResponse` reads `operation:outputBuilder()` where the landed
code took a `builder` argument, as Smithy-Java's protocol does; a nil
builder reads a Document, as the landed nil `builder` did.
`RestJsonClientProtocol` is Smithy-Java's name for the landed
`RestJson1Protocol`, with the same behavior. `smithy.protocol` exports it
and no longer exports `RestJson1Protocol`.

### D7 JsonSettings

`smithy.codec.jsonsettings.JsonSettings` replaces `JsonPolicy` with the same
fields and defaults. `JsonCodec.new(settings: JsonSettings): JsonCodec`
replaces `JsonCodec.new(policy: JsonPolicy)`, and the field
`JsonCodec.policy` becomes `JsonCodec.settings`. `smithy.codec` exports
`JsonSettings` and no longer exports `JsonPolicy`.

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
   error schema; a validation error fails with `kind = "trait"`.
5. Drop entries whose `appliesTo` is `"server"`. Keep an entry whose
   protocol is not in `filter.protocols`, or whose ID is in `filter.skip`,
   as an `IgnoredTestCase` with its reason; fail on a case ID seen twice
   with `kind = "duplicate-id"`.

`ProtocolTestRunner:run(scope, corpus)`, for each operation, then each
case in trait order:

1. An ignored case is `UNSUPPORTED` with its reason.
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
| `ApiOperation`, `ApiService` | core (§D5); generated operations from the codegen design | protocols (§D6), binding, client pipeline, dynamic client |
| `ClientProtocol`, `HttpBindingFactory` | core (§D6) | binding implements `HttpBindingFactory`; the client pipeline calls `ClientProtocol` |
| `RestJsonClientProtocol` | core (§D6) | segment, dynamic and generated clients, through `ProtocolRegistry` |
| `JsonSettings`, `JsonCodec` | core (§D7) | protocols and binding |
| `OperationInvoker`, `InvocationRequest`, `InvocationOutcome` | core (§D4) | segment binds `DynamicClient` over `ClientPipeline.execute` |
| `ProtocolTestRunner`, `ProtocolTestReport` | core (§D4) | segment `segment.*` scopes, the checkpoint, `assess-sdk-behavior` |
| `InMemoryTransport`, `ScriptedExchange` | core (landed) | runner, segment, client and transport tests |

Proposed architecture edits, which belong in a revision of
`smithy-nupp-rewrite-architecture` and are not decided here:

- `## Runtime schemas` says `smithy.schema` owns an interned `ShapeId`.
  The landed `ShapeId` lives in `smithy.model` with text equality, as
  Smithy-Java's `ShapeId` lives in `smithy-model` with value equality;
  schemas, not IDs, are interned. The edit names `smithy.model` as the
  owner and drops "interned" for `ShapeId`.
- `## Migration increments`, `## Segment` and the checkpoint task name
  `ScriptedTransport`; the landed scripted transport is
  `smithy.http.testing.memory.InMemoryTransport`. The edit uses the landed
  name.
- Smithy-Java places `HttpBindingClientProtocol` beside `HttpBinding` in
  `client-http-binding` and `RestJsonClientProtocol` in
  `aws-client-restjson`. The landed protocols sit in `smithy.protocol`
  inside `packages/smithy-codec` and reach the binding through
  `HttpBindingFactory`, because `smithy-codec` builds before
  `smithy-binding`. The edit records this as a decision with that reason,
  or moves the protocols; the package move is a one-way door for the
  binding design.
- Smithy-Java's `ClientProtocol.createRequest` takes a client `Context`.
  `smithy.protocol` cannot import `smithy.client` under
  `## Dependency direction`, so per-call values reach a protocol only
  through its arguments. The edit records this as a decision.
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
- Runner (§D4): with the test-only invoker, the `core.restjson1` scope
  reports no `FAIL`, `ERROR` or `XPASS`; an invoker that raises gives
  `ERROR`; an invoker that leaks a response gives `FAIL`; an
  `expectedFailures` entry that passes gives `XPASS`; every transport is
  closed once; the `smithy.compat` boundary check fails a fixture where
  `smithy.conformance` imports `smithy.client`.
- ApiOperation (§D5): a loaded `OperationSchema` and a hand-built
  generated-style operation answer every method alike for the same model;
  `idempotencyTokenMember` and the stream members find and miss as the
  traits say.
- Protocol revision (§D6): the landed restJson1 tests pass through
  `RestJsonClientProtocol` with `ApiOperation`; `payloadCodec` returns the
  JSON codec; the `core.restjson1` scope gives the same statuses before and
  after.
- JsonSettings (§D7): the landed JSON codec tests pass with `JsonSettings`
  and the default values are unchanged.

## Oracles

| Role | Oracle | Cases |
| --- | --- | --- |
| restJson1 request serialization | `smithy-lang/smithy` restJson1 `httpRequestTests` at `e346e442ca51d3674b71639b5665bd2cc7d83c62` | the 26 request cases of `packages/smithy-codec/tests/fixtures/restjson1.json`, scope `core.restjson1` |
| restJson1 response parsing | the same source's `httpResponseTests` | the 27 response cases, scope `core.restjson1` |
| restJson1 modeled errors | the same source's error `httpResponseTests` | the 11 error cases, scope `core.restjson1` |
| Skipped cases | the fixture's `skipped` list | 16 cases, reported `UNSUPPORTED` with their recorded reasons |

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

D1 (Nupp-native runtime): all new code is Nupp. D3 (one `ClientPipeline`):
the oracle runs only through an injected invoker whose production binding
is `DynamicClient` over `ClientPipeline.execute`, and `ApiOperation` is the
one operation view both client kinds pass to protocols. D4 (schema-owned
extensions): no task adds a cache outside a schema extension. D5 (binding
wraps codecs): protocols keep reaching bindings only through
`HttpBindingFactory`. Requirements AR1, AR2, AR4, AR6, AR7 and AR8, as
`## Requirements` maps them.

## Task order

The oracle comes first, as the architecture's core task requires: the
corpus and the comparators depend only on the case records this PR lands,
so they run in parallel, and the runner needs both. The corrections run
after the oracle so that the protocol revision is proved by the
`core.restjson1` scope before and after its change. `ApiOperation` and
`JsonSettings` touch different packages and run in parallel; the protocol
revision needs `ApiOperation`. The segment's first implementation leaf
waits on this whole spec through `Depends on spec:`, so it builds on the
revised protocol contract, not the landed one.

## Breaking changes from previous version

None. Smithy Nupp has no released version, so the renames of
`JsonPolicy` and `RestJson1Protocol` and the protocol signature changes
break no published surface; each is recorded in `## Symbols and signatures`
and moves the next `0.y` minor under the architecture's compatibility
policy.

PRs: split

## Tasks

- [ ] `smithy-nupp-rewrite-core-oracle` Prepare the protocol test oracle
  - [ ] `smithy-nupp-rewrite-core-oracle-inputs` Load and compare protocol test cases (**PARALLEL**)
    - [ ] `smithy-nupp-rewrite-core-oracle-corpus` Build the restJson1 corpus and its loader (AR1, AR6, AR8, §D2)
      - `packages/smithy-conformance/corpus/restjson1.json` holds every request, response and error case of `packages/smithy-codec/tests/fixtures/restjson1.json` as `smithy.test` traits, with that fixture's source commit, and the 16 skipped cases with their reasons.
      - `ProtocolTestCorpus.load` and `ProtocolTestCorpus:operation` replace their stub bodies with the D2 algorithm, keeping every stub signature.
      - Tests prove the corpus loads with 26 request, 27 response and 11 error cases, and each `CorpusError` kind in `## Tests`; `sh scripts/pkg.sh smithy-conformance test` passes.
      - It imports only `smithy.model`, `smithy.schema` and `smithy.http`; rollback reverts this PR alone.
    - [ ] `smithy-nupp-rewrite-core-oracle-assertions` Build the protocol test comparators (AR6, AR8, §D3)
      - Every function in `packages/smithy-conformance/src/smithy/conformance/assertions.nupp` replaces its stub body, keeping its signature.
      - Tests prove each comparator assertion in `## Tests`, including reordered JSON keys, numeric equality, the 256-byte bound and a sensitive member's `***`; `sh scripts/pkg.sh smithy-conformance test` passes.
      - It changes no other package; rollback reverts this PR alone.
  - [ ] `smithy-nupp-rewrite-core-oracle-runner` Run protocol test cases through an injected invoker (AR3, AR4, AR6, AR8, §D4)
    - `ProtocolTestRunner:run`, `ProtocolTestReport:count` and `ProtocolTestReport:passed` replace their stub bodies with the D4 algorithm, keeping every stub signature.
    - A test-only invoker in `packages/smithy-conformance/tests/helpers/` over `RestJson1Protocol` and `InMemoryTransport` runs scope `core.restjson1` with no `FAIL`, `ERROR` or `XPASS`.
    - Tests prove the `ERROR`, leaked-response `FAIL`, `XPASS` and single-close cases in `## Tests`.
    - `packages/smithy-compat/src/smithy/compat/boundaries.nupp` forbids `smithy.conformance` from importing `smithy.client`, `smithy.dynamic`, `smithy.aws`, `smithy.transport` and `smithy.codegen`, with a boundary test fixture; the compat `verify` command and `sh scripts/pkg.sh smithy-compat test` pass.
    - It proves decision D3 for the oracle: no source under `packages/smithy-conformance/src/` names a client type. Rollback reverts this PR alone.
- [ ] `smithy-nupp-rewrite-core-corrections` Align the landed contracts with Smithy-Java
  - [ ] `smithy-nupp-rewrite-core-corrections-base` Add the missing operation view and settings name (**PARALLEL**)
    - [ ] `smithy-nupp-rewrite-core-api-operation` Add ApiOperation and ApiService (AR1, AR2, AR7, §D5)
      - Door: one-way: `ApiOperation` and `ApiService` become exports of `smithy.schema` that protocols, bindings, clients and generated operations implement or call.
      - The four default methods of `ApiOperation` replace their stub bodies; `OperationSchema` implements `ApiOperation`; `smithy.schema` exports `ApiOperation` and `ApiService`, and `packages/smithy-schema/surface.json` is regenerated with the compat `surface --update` command.
      - Tests prove the loaded and generated-style parity and the member lookups in `## Tests`; `sh scripts/pkg.sh smithy-schema test` passes.
      - `SchemaRegistry:operation` keeps its signature; rollback reverts this PR alone.
    - [ ] `smithy-nupp-rewrite-core-json-settings` Rename JsonPolicy to JsonSettings (AR2, AR7, §D7)
      - Door: one-way: `smithy.codec` replaces the export `JsonPolicy` with `JsonSettings` and `JsonCodec.new` takes it.
      - `JsonCodec` takes `JsonSettings` as D7 gives; `JsonPolicy` is removed; `smithy.codec` exports `JsonSettings`; `packages/smithy-codec/surface.json` is regenerated.
      - The landed JSON codec and restJson1 tests pass unchanged in behavior, and `sh scripts/pkg.sh smithy-codec test` passes.
      - The JSON codec benchmark is not rerun: no algorithm changes. Rollback reverts this PR alone.
  - [ ] `smithy-nupp-rewrite-core-protocol-contract` Revise the protocol contract to Smithy-Java's shape (AR2, AR3, AR7, §D6)
    - Door: one-way: `ClientProtocol`, `HttpBindingFactory` and `HttpErrorDeserializer` signatures change, and `RestJsonClientProtocol` replaces the export `RestJson1Protocol`; binding, client, dynamic and generated code call them.
    - The signatures in D6 replace the landed ones, `payloadCodec` moves to `ClientProtocol`, `deserializeResponse` reads `operation:outputBuilder()`, and `packages/smithy-codec/surface.json` is regenerated.
    - The test-only oracle invoker uses `RestJsonClientProtocol`, and scope `core.restjson1` reports the same status for every case as before the change.
    - The landed restJson1 and registry tests pass through the new signatures, and `sh scripts/pkg.sh smithy-codec test` and `sh scripts/pkg.sh smithy-conformance test` pass.
    - It proves mapping R2 and the protocol half of R3; rollback reverts this PR alone.
