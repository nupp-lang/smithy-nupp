# Smithy Nupp rewrite: HTTP bindings design

The two schema extensions of HTTP binding and the request serializer and response deserializer that wrap the body codec, in `smithy.binding`, with the codec contract moved into `smithy.schema`. It answers AR4.1 of `smithy-nupp-rewrite-architecture`.

## Requirements
### Requirement B1: Two extensions
1. HTTP binding SHALL own two schema extensions: a member's route, from its binding traits, and an operation's binding, from its `smithy.api#http` trait, each derived on first use and published once on the schema (AR4.1).
### Requirement B2: The wrapper serde
1. `RequestSerializer` and `ResponseDeserializer` SHALL route bound members to the URI, query, headers and status, and every other member through the body codec, which never sees an HTTP location (AR4.1).
2. A member whose binding they don't route SHALL fail with a `SerdeError` naming the member and no value, never a silent drop (AR4.1).
### Requirement B3: Only its row
1. `httpbinding.nupp` and `extensions.nupp`, the shared binding, SHALL import only `smithy.http`, `smithy.model` and `smithy.schema`, as Smithy-Java's `http-binding` depends only on `core` and `http-api`, so the binding names the codec contract from `smithy.schema`, an endpoint by its URI text and a failure by `SerdeError`. The client protocol part, `protocol.nupp`, keeps its `smithy.client` and `smithy.endpoints` imports until `smithy-nupp-rewrite-build-protocols-binding` moves it to `smithy.clientbinding`, and the binding rules file lists them until then, as increment 2 of the architecture's `## Levels` says (AR4.1).

## Scope
This design owns the `http-bindings-schema-extensions` area of the architecture's `## Major component contracts`, the `HTTP bindings` row of `## Components` and the Smithy-Java reference mapping for `http/http-binding/src/main/java/software/amazon/smithy/java/http/binding/HttpBinding.java`. Its package is `smithy.binding` at level 2, which imports `smithy.http`, `smithy.model` and `smithy.schema`. It builds on the `smithy.schema` stubs of `smithy-nupp-rewrite-design-core-schema`, whose revision gives `smithy.schema` the codec contract, and the HTTP messages of `smithy-nupp-rewrite-design-http`, and redefines none of their symbols.

It audits the landed `smithy.binding`. It keeps `HttpBinding`, `RequestSerializer` and `ResponseDeserializer` and what they route. It changes `RequestSerializer.endpoint` to take the endpoint's URI text, and their failures from the client's `ProtocolError` to `SerdeError`, which the client protocol part maps back. It moves `Codec`, `MessageSerializer`, `MessageDeserializer` and `SerdeError` from `smithy.codec` into `smithy.schema`, with every importer. It adds the two extensions, `memberBindingOf` and `operationBindingOf`, in a module `smithy.binding` doesn't export.

Out of scope: a plan type over the two extensions, or a third, combined extension, which the architecture's contract row rules out; Smithy-Java's per-structure `StructBindings` cache, which the build keeps internal.

Not designed here: moving the client protocol part, `HttpBindingClientProtocol` and `HttpBindingErrorFactory`, into `smithy.clientbinding`, which `smithy-nupp-rewrite-build-protocols-binding` does; the server direction of HTTP binding, request deserialization and response serialization, which `smithy-nupp-rewrite-build-server-protocols-base` builds internally on these extensions; the bindings the landed serializer leaves outside, `httpPrefixHeaders`, `httpQueryParams`, `httpPayload`, `httpResponseCode`, greedy labels and list headers, which `smithy-nupp-rewrite-build-protocols-binding` adds to the restJson1 protocol tests.

## Files
Package: `smithy.binding` at `packages/smithy-binding/`. These changes land in this PR:
- `packages/smithy-schema/src/smithy/schema/codec.nupp` holds the codec contract, moved unchanged from the removed `codec.nupp` of `smithy.codec`, and `smithy.schema` exports it. `packages/smithy-codec/src/smithy/codec/init.nupp` stops exporting it and the re-exported `ShapeSerializer` and `ShapeDeserializer`, and `json.nupp` requires it from `smithy.schema`. The other importers, `smithy.client`'s `http.nupp` and `protocol.nupp`, `smithy.aws`'s `restjson.nupp`, `smithy.binding`'s two modules and the tests of the codec, client, binding, aws and dynamic packages, name it from `smithy.schema`.
- `packages/smithy-binding/src/smithy/binding/httpbinding.nupp` stops importing `smithy.endpoints` and `smithy.client`: `RequestSerializer.endpoint` takes a URI text, and every failure is a `SerdeError`. `protocol.nupp` passes the endpoint's URL and maps each `SerdeError` to a `ProtocolError` with the same reason, the member the path names and the `SerdeError` as its cause. `tests/httpbindingtest.nupp` follows.
- `scripts/depcheck/rules/smithy-binding.txt` names the row, the two landed imports of `protocol.nupp` until it moves, and a `tests:` line for the JSON codec.
- `smithy.client`'s package doc and `smithy-compat`'s `smithy.codec` boundary rule, with its test, say what `smithy.codec` holds now.

| Path | Holds | Lands with |
| --- | --- | --- |
| `packages/smithy-binding/src/smithy/binding/extensions.nupp` | stub | spec |
| `packages/smithy-schema/src/smithy/schema/codec.nupp` | build | spec |
| `scripts/depcheck/rules/smithy-binding.txt` | build | spec |

- `packages/smithy-binding/surface.json`, `packages/smithy-schema/surface.json` and `packages/smithy-codec/surface.json` record the changes.

## Symbols and signatures
The stubs give every signature; this section says what they can't.

- `MemberBinding`, `OperationBinding`, `memberBindingOf` and `operationBindingOf` (`extensions.nupp`): Smithy-Java's package-private `MemberBinding` and `OperationBinding` records and its package-private `memberBindingOf` and `operationBindingOf` lookups (`HttpBindingSchemaExtensions.java`). They stay internal here too: `smithy.binding` doesn't export the module, and the server protocols' shared base, `smithy.serverbase`, requires `smithy.binding.extensions` to read them, as Smithy-Java's `server-core` reaches them through the same package. No `surface.json` lists them.
- `MemberBinding` differs from Smithy-Java's in two fields. `kind` is Smithy-Java's `Binding` values as a string union. `wireName` is nil for a body member, as Smithy-Java's is null, and Smithy-Java's `headerName` is the same text, so it isn't a second field.
- `OperationBinding` differs from Smithy-Java's in three fields. It holds the method and path where Smithy-Java holds the `HttpTrait`. It holds the query literals as one list of key and value pairs where Smithy-Java holds `queryLiteralKeys` and `queryLiteralEntries`. Its `defaultStatus` is Smithy-Java's `defaultResponseStatus`.
- Smithy-Java keeps one `SchemaExtensionKey` with three record kinds, `MemberBinding`, `StructBindings` and `OperationBinding`. Here the two kinds the server direction reads each have their own key, as AR4.1 gives HTTP binding two extensions. The structure kind is a cache of member routes, so it stays inside the module.
- `HttpBinding`, `RequestSerializer` and `ResponseDeserializer` (`httpbinding.nupp`): Smithy-Java's types of the same names, landed. `RequestSerializer.endpoint` takes the endpoint's URI text, as Smithy-Java's takes a `SmithyUri`. `serializeRequest` and `deserialize` return a `SerdeError`, as Smithy-Java's raise core's `SerializationException`. Its `path` is the member's name for a member's failure, the codec's path for a body that doesn't parse, and empty for any other failure. Its `reason` is a fixed text.
- The codec contract (`smithy.schema`'s `codec.nupp`): the core schema design's revision gives its rules.

## Contracts
### D1: Member routes
`memberBindingOf` reads a member's binding traits and target. These cases pin each kind.

| Input | Expected |
| --- | --- |
| A member with `smithy.api#httpHeader` `"X-Token"` and a string target | kind `header`, wireName `X-Token`, isList false |
| The same with a list of strings target | kind `header`, isList true |
| A member with `smithy.api#httpQuery` `"version"` | kind `query`, wireName `version` |
| A member with `smithy.api#httpLabel` named `id` | kind `label`, wireName `id` |
| A member with `smithy.api#httpPayload` and a blob target with `smithy.api#mediaType` | kind `payload`, wireName nil, hasMediaType true |
| A member with `smithy.api#httpResponseCode` | kind `status` |
| A member with `smithy.api#httpPrefixHeaders` `"x-meta-"` | kind `prefixHeaders`, wireName `x-meta-` |
| A member with `smithy.api#httpQueryParams` | kind `queryParams` |
| A member with no binding trait named `name` | kind `body`, wireName nil |
| A timestamp header with `smithy.api#timestampFormat` `"epoch-seconds"` | timestampFormat `epoch-seconds` |
| A schema that is not a member | nil and a fixed text |
| `memberBindingOf` of one member, twice | The same value, derived once |

### D2: Operation bindings
`operationBindingOf` reads the operation's `smithy.api#http` trait.

| Input | Expected |
| --- | --- |
| `{"method":"GET","uri":"/things/{id}?fixed=1"}` | method `GET`, path `/things/{id}`, queryLiterals `{{"fixed","1"}}`, defaultStatus 200 |
| `{"method":"POST","uri":"/things","code":201}` | method `POST`, path `/things`, no query literals, defaultStatus 201 |
| `"/a?x&y=2"` | queryLiterals `{{"x",""},{"y","2"}}`, in that order |
| An operation with no `smithy.api#http` trait | nil and a fixed text |
| A URI with an unclosed label | nil and a fixed text |

### D3: Endpoint and failures
The landed serializer and deserializer keep their routes; these cases pin what this design changes.

| Input | Expected |
| --- | --- |
| `endpoint("https://h.example/base")` and an operation with path `/things/{id}`, id `a b` | The URI `https://h.example/base/things/a%20b` |
| `endpoint("/")` | A request relative to `/`, as the pipeline's unresolved endpoint gives |
| `endpoint("not a url")` | `SerdeError` with path `""` and reason `endpoint URL does not parse` |
| A missing required label `id` | `SerdeError` with path `id`, reason `a required label is missing` |
| A response body `{"result":` | `SerdeError` with reason `the response body does not parse`, holding no body byte |
| A header member `X-Total` whose value doesn't parse | `SerdeError` with path `total`, holding no header value |
| The same failures through `HttpBindingClientProtocol` | `ProtocolError` with the same reason, the member the path names or none, and the `SerdeError` as its cause |

### D4: The codec contract's place
The move keeps every behavior; these cases pin where the names are.

| Input | Expected |
| --- | --- |
| `require("smithy.schema").Codec`, `MessageSerializer`, `MessageDeserializer`, `SerdeError` | All four, the types the JSON codec implements |
| `require("smithy.codec")` | `JsonCodec` and `JsonSettings`, and none of the four |
| `JsonCodec.new(settings):createSerializer()` | A `MessageSerializer` of `smithy.schema` |

## Lifecycle and failure
An extension value is immutable and published once on its schema; a schema is shared by every call, so a value is too. A `RequestSerializer` or `ResponseDeserializer` returns a new value from each setter, as the landed code does. Every failure is a `SerdeError` value with a fixed reason that holds no member value, header value or body byte. Nothing in `smithy.binding` holds a resource to close; the response deserializer reads a body it doesn't close.

## Integration
- `smithy-nupp-rewrite-build-protocols-binding` moves `HttpBindingClientProtocol` and `HttpBindingErrorFactory` into `smithy.clientbinding` and builds the client protocol base on these types.
- `smithy-nupp-rewrite-build-server-protocols-base` builds the server direction internally on `memberBindingOf` and `operationBindingOf`, requiring `smithy.binding.extensions`.
- `smithy-nupp-rewrite-build-codecs-json` builds the JSON codec on the codec contract in `smithy.schema`.

## Tests
- `extensionstest/memberBindings`: the cases of D1, in `packages/smithy-binding/tests/extensionstest.nupp`.
- `extensionstest/operationBindings`: the cases of D2.
- `extensionstest/roundTrip`: a seeded round trip property test over generated inputs of a test model with a label, a query, headers and a body member, seeded with `-0`, `NaN`, infinity, negative infinity, the largest and smallest value of each number type and a union nested in a union of the same schema: each request the serializer writes reads back through the routes to an equal input.
- `httpbindingtest/*`: the landed tests, with the D3 cases, in `packages/smithy-binding/tests/httpbindingtest.nupp`.
- `jsoncodectest/*`: the landed tests, with the D4 cases, in `packages/smithy-codec/tests/jsoncodectest.nupp`.
- Covers `A7`: `smithy-nupp-rewrite-build-protocols-aws`, `bindingtest/selection`

## Oracles
- The member and operation bindings are pinned by the modeled protocol tests of the HTTP protocols, which the protocol tasks put on their pass lists. The modeled operation host SEP's cases, `shared/modeled_operation_host_trait.md § Appendix A: Test Cases` at `7dcea731f5927d0bfa954cae8edc9744e20f0d82`, are this row's, as the architecture's oracle table says; `smithy-nupp-rewrite-bindings-extensions` puts them on the pass list.
- The local case suites check is not run: there is no `REWRITE_CASES` checkout on this host.

## Commands
- Stub build: `sh scripts/pkg.sh packages/smithy-binding check`.
- Tests: `sh scripts/pkg.sh packages/smithy-binding test`, `sh scripts/pkg.sh packages/smithy-codec test` and `sh scripts/pkg.sh packages/smithy-client test`.
- Manifests: `sh scripts/bootstrap.sh --verify` and `sh scripts/test-bootstrap.sh`.
- Public surface: `nupp run src/smithy/compat/main.nupp surface --root ../..` from `packages/smithy-compat`.
- Spec checks: `python3 .github/rewrite/check_rewrite_docs.py rewrite --specs specs`.

## Decisions implemented
- AR4.1: HTTP binding owns two schema extensions, and its serializer and deserializer wrap the body codec.

## Task order
The extensions need only the schemas, so they land in one phase at the package's level. The client protocol base and the server direction build on them in the levels above.

## Breaking changes from previous version
None. The packages are pre-release, so the codec contract's move and the binding's new endpoint and failure types break no released API.

<!-- task-graph -->
```mermaid
graph TD
  subgraph phase_smithy_nupp_rewrite_bindings_level_2["smithy-nupp-rewrite-bindings-level-2 Fill the HTTP binding extension stubs"]
    smithy_nupp_rewrite_bindings_extensions["smithy-nupp-rewrite-bindings-extensions Implement the member route and operation binding extensions"]
  end
  spec_smithy_nupp_rewrite_design_core_schema[["spec smithy-nupp-rewrite-design-core-schema"]]
  spec_smithy_nupp_rewrite_design_http[["spec smithy-nupp-rewrite-design-http"]]
  spec_smithy_nupp_rewrite_design_core_schema --> smithy_nupp_rewrite_bindings_extensions
  spec_smithy_nupp_rewrite_design_http --> smithy_nupp_rewrite_bindings_extensions
```
<!-- /task-graph -->

## Tasks
- [ ] `smithy-nupp-rewrite-bindings-level-2` Fill the HTTP binding extension stubs (**PHASE**)
  - [ ] `smithy-nupp-rewrite-bindings-extensions` Implement the member route and operation binding extensions
    - Depends on spec: `smithy-nupp-rewrite-design-core-schema`
    - Depends on spec: `smithy-nupp-rewrite-design-http`
    - Implements: B1.1, B2.1, B2.2, B3.1, AR4.1, §D1, §D2, §D3, §D4
    - Replaces every stub body in `packages/smithy-binding/src/smithy/binding/extensions.nupp`, keeping each stub signature and the module unexported.
    - Changes `packages/smithy-binding/src/smithy/binding/httpbinding.nupp`: the serializer and deserializer read each member's route and the operation's binding through the extensions.
    - Uses: `smithy.binding`, `smithy.schema`, `smithy.model`, `smithy.http`, `JsonCodec` in `packages/smithy-codec/src/smithy/codec/json.nupp`
    - Adds `packages/smithy-binding/tests/extensionstest.nupp`.
    - `extensionstest/memberBindings`, `extensionstest/operationBindings` and `extensionstest/roundTrip` prove D1 and D2; the landed `httpbindingtest` and `jsoncodectest` prove D3 and D4 and keep passing; the modeled operation host SEP's cases are on the pass list and pass; the pre-ready checks pass.
    - Rollback: revert the PR; the stubs stay and still build, and the serializer keeps its landed routes.
