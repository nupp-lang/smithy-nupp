# Smithy Nupp rewrite: core schema design

Schemas, values, the typed context, error facts and the data stream members in `smithy.schema`, and the retry contract in `smithy.retry`. It answers AR1.2 and AR7.3 of `smithy-nupp-rewrite-architecture`.

## Requirements
### Requirement S1: One converter
1. `SchemaConverter` SHALL be the one converter from the shapes of a loaded `Model` to schemas. It SHALL build a shape's schema on first use, with the schemas it reaches, so that loaded and generated schemas share one identity, one set of extension keys and one traversal (AR1.2).
2. Loading the SDK SHALL build no schema, and a converter SHALL never build a shape that no asked-for shape reaches (AR1.2).
### Requirement S2: Values
1. `BigDecimal` SHALL be the one exact decimal type: it compares by value, bounds its digits on parse, and checks the range of every `bigInteger` and `bigDecimal` value (AR1.2).
2. A `Document` SHALL keep every Smithy data model value through a serializer and a deserializer (AR1.2).
### Requirement S3: Context and error facts
1. `Context` and `ContextKey` SHALL live in `smithy.schema`, so shared signers and auth schemes read them without importing the client (AR1.2).
2. An error schema SHALL give its HTTP status and its fault as Smithy-Java's `ModeledException` and `ErrorFault` do (AR1.2).
### Requirement S4: Retry contract
1. `smithy.retry` SHALL hold the retry contract of Smithy-Java's `retries-api`, and `noRetries` SHALL allow the first attempt and fail every refresh (AR7.3).

## Scope
This design owns the `runtime-schemas` and `runtime-values` areas of the architecture's `## Major component contracts`, the `Schemas and values` and `Retry contract` rows of `## Components`, and the Smithy-Java reference mapping for `core/src/main/java/software/amazon/smithy/java/core/schema/Schema.java`. Its packages are `smithy.retry` at level 0, which imports no rewrite package, and `smithy.schema` at level 1, which imports `smithy.model` and, by the architecture's D11, `smithy.http`. It builds on the `smithy.model` and `smithy.http` stubs of `smithy-nupp-rewrite-design-core-model` and `smithy-nupp-rewrite-design-http`, and redefines none of their symbols.

Most of `smithy.schema` is landed and stays as it is: `Schema`, `MemberSchema`, `OperationSchema`, `SchemaRegistry` with its descriptors, `TraitKey` and `TraitKeys`, `SchemaExtensionKey`, the serializer stack, the `Document` family, `TypeRegistry`, `Value`, `ApiOperation` and `ApiService` with their stream members, and `SchemaGuidedDocumentBuilder`. This design adds `SchemaConverter`, `BigDecimal`, `errorFault`, `httpStatusCode` and the data stream members of the serde interfaces. It moves `Context` from `smithy.client`, and it adds `smithy.retry`.

Out of scope: `StandardRetryStrategy` and `AdaptiveRetryStrategy`, which `smithy-nupp-rewrite-build-retries` builds; `SdkError`, which stays in `smithy.client` by the architecture's D8; generated schemas, which `smithy-nupp-rewrite-design-codegen` emits through `SchemaRegistry.build`.

Not designed here: the event stream members of the serde interfaces, which `smithy-nupp-rewrite-design-streaming` designs; the shared timestamp bound, which `smithy-nupp-rewrite-build-codecs-json` puts in the codec helpers.

## Files
Packages: `smithy.schema` at `packages/smithy-schema/` and `smithy.retry` at `packages/smithy-retry/`. The landed files keep their code, with these changes in this PR:
- The landed `Context` module of `smithy.client` moves to `packages/smithy-schema/src/smithy/schema/context.nupp` unchanged, and `smithy.client` stops exporting `Context` and `ContextKey`. Its users in `smithy-client`, `smithy-aws`, `smithy-dynamic` and `smithy-conformance` import them from `smithy.schema`.
- `packages/smithy-schema/src/smithy/schema/serialization.nupp` gains `writeDataStream` and `readDataStream`, with Smithy-Java's default bodies, so no landed serializer changes.
- `scripts/bootstrap.sh`, `scripts/check-all.sh` and `scripts/test-bootstrap.sh` add `smithy-retry`, and give `smithy-schema` and `smithy-codec` the `smithy-http` root that D11 needs. `bootstrap.sh` regenerates the three manifests.

| Path | Holds | Lands with |
| --- | --- | --- |
| `packages/smithy-schema/src/smithy/schema/converter.nupp` | stub | spec |
| `packages/smithy-schema/src/smithy/schema/bigdecimal.nupp` | stub | spec |
| `packages/smithy-schema/src/smithy/schema/errors.nupp` | stub | spec |
| `packages/smithy-retry/src/smithy/retry/init.nupp` | stub | spec |
| `packages/smithy-retry/tests/contracttest.nupp` | build | spec |
| `scripts/depcheck/rules/smithy-schema.txt` | build | spec |
| `scripts/depcheck/rules/smithy-retry.txt` | build | spec |

- `packages/smithy-schema/src/smithy/schema/init.nupp` exports `Context`, `ContextKey`, `SchemaConverter`, `ErrorFault`, `errorFault`, `httpStatusCode` and `BigDecimal` beside the landed exports. `packages/smithy-schema/surface.json`, `packages/smithy-client/surface.json` and the new `packages/smithy-retry/surface.json` record the changes.
- `packages/smithy-retry/tests/contracttest.nupp` checks the contract's values without calling a stub, so the package's test step runs before `noRetries` lands.

## Symbols and signatures
The stubs give every signature; this section says what they can't.

- `SchemaConverter` (`converter.nupp`): Smithy-Java's `SchemaConverter`, the one converter. It holds its model privately. Its cache is keyed by shape ID, so a recursive shape resolves to the schema being built, and a schema is published only once it is whole. The landed `SchemaRegistry.fromModel` builds through it, so there is one conversion path. Smithy-Java's static `createDocumentBuilder` is the landed `SchemaGuidedDocumentBuilder`, which needs no second door.
- `BigDecimal` (`bigdecimal.nupp`): the exact decimal type for values Smithy-Java holds as `java.math.BigInteger` and `BigDecimal`. Serializers and Documents keep passing big numbers as text, by the architecture's D16. `BigDecimal.parse` reads that text into a sign, digits and an exponent. `compareTo` compares by value, as Java's does, so `1.50` equals `1.5`. Parsing refuses more than `maxDigits` digits, so a hostile text can't take unbounded memory.
- `errorFault` and `httpStatusCode` (`errors.nupp`): Smithy-Java's `ErrorFault.ofHttpStatusCode` and `ModeledException.getHttpStatusCode`, as functions, because Nupp puts no function on a string union. A modeled error is a value of its error schema, a `Document` or a generated record, and the client's `SdkError` carries it (D8).
- `Context` and `ContextKey` (`context.nupp`, moved): Smithy-Java's `Context` and `Context.Key`, unchanged by the move. A `Context` is mutable, and one belongs to one call.
- `ShapeSerializer.writeDataStream` and `ShapeDeserializer.readDataStream` (`serialization.nupp`): Smithy-Java's members of the same names. They carry an `HttpBody`, the data stream that D11 keeps in `smithy.http`. The default write does nothing and the default read raises, as Smithy-Java's do. HTTP binding overrides both.
- `smithy.retry` (`retry/init.nupp`): Smithy-Java's `retries-api` with `Duration` as whole milliseconds and each exception as an error value. `TokenAcquisitionFailed` is `TokenAcquisitionFailedException`, `RetrySafety` is a string union, and `RetryToken` is an empty marker, as in Smithy-Java. `RetryStrategy.toBuilder` is left out: a strategy is built by its constructor with named arguments, as D3 builds the pipeline. `AcquireInitialTokenFlags` is the one constant `IS_LONG_POLLING`.

## Contracts
### D1: The converter
`SchemaConverter.getSchema` builds what it is asked for, and no more.

| Input | Expected |
| --- | --- |
| `getSchema` of structure `A` with a member targeting `B`, twice | The same `Schema` both times; `B`'s schema is built; no other shape's is |
| `getSchema` of a structure that targets itself | One schema whose member targets the same schema |
| Two converters over one model, `getSchema` of `A` on each | Equal IDs, members and traits; two separate schemas |
| A member target missing from the model | nil and a `RegistryError` naming the member; a later call fails the same way |
| `SchemaRegistry.fromModel` and `SchemaRegistry.build` of the same shapes' descriptors | Schemas with equal IDs, members, traits and extension keys |
| Loading `smithy.schema` and building a client of one service | No schema of any other service is built |

### D2: Exact decimals
`BigDecimal` reads decimal text exactly and compares by value.

| Input | Expected |
| --- | --- |
| `parse("1.50")` and `parse("15E-1")` | Each is sign 1, digits `"15"`, exponent -1; `compareTo` gives 0 |
| `parse("-0.000")` | Sign 0, digits `"0"`; equal to `parse("0")` |
| `parse("12345678901234567890123")` | `isInteger()` is true; `toString()` is the same text |
| `parse("1e400", 3)` | nil and a message naming the exponent |
| `parse("1.2.3")` | nil and a message naming offset 4 |
| `parse` of 1001 digits with no `maxDigits` | nil and a message naming the digit count |
| A `bigDecimal` member with `smithy.api#range` min `0.5` and value `"0.49"` | One `smithy.api#range` validation error |
| A `bigInteger` member with value `"1.5"` | A validation error, since the value isn't an integer |

### D3: Error facts
An error schema gives its fault and its status.

| Input | Expected |
| --- | --- |
| `errorFault(404)`, `errorFault(503)`, `errorFault(302)` | `"client"`, `"server"`, `"other"` |
| `errorFault(399)` and `errorFault(600)` | `"other"` |
| An error schema with `smithy.api#httpError` 429 | `httpStatusCode` is 429 |
| `smithy.api#error` `"client"` and no `httpError` | 400 |
| `smithy.api#error` `"server"` and no `httpError` | 500 |
| A schema with neither trait | 500 |

### D4: Data streams in serde
The serde interfaces carry a streaming member's body.

| Input | Expected |
| --- | --- |
| `writeDataStream` on a serializer that doesn't override it | Nothing is written; no error |
| `readDataStream` on a deserializer that doesn't override it | Raises `cannot read a data stream from this deserializer` |
| `ApiOperation:inputStreamMember()` of an operation whose input has a `smithy.api#streaming` blob member | That member |

### D5: The retry contract
A strategy issues tokens, and `noRetries` allows exactly one attempt.

| Input | Expected |
| --- | --- |
| `noRetries():acquireInitialToken(AcquireInitialTokenRequest(scope = "s"))` | A token and `delayMs` 0 |
| `refreshRetryToken` of that token on `noRetries()` | nil and `TokenAcquisitionFailed` with message `No retries available` and `delayMs` 0 |
| `recordSuccess` of that token | A response holding a token |
| `noRetries():maxAttempts()` | 1 |
| `AcquireInitialTokenRequest(scope = "s")` | `flags` is 0 |
| `RefreshRetryTokenRequest(token = t, failure = f)` | `suggestedDelayMs` is nil |

## Lifecycle and failure
A schema is immutable once published, and its extension slots are written once, as the landed `extension.nupp` holds. A converter's cache lives as long as the converter. A failed build caches nothing and publishes no partial schema. `BigDecimal` values are immutable. A `Context` is mutable and belongs to one call; the pipeline makes one per call, and nothing shares one across calls. A retry token belongs to the call that acquired it, and a strategy may raise on a token used twice. `TokenAcquisitionFailed` and `RegistryError` carry no value bytes or credentials.

## Integration
- `smithy-nupp-rewrite-design-core-client` builds the pipeline on `ApiOperation`, `Context`, the serde interfaces and the retry contract. It wraps a modeled error in `SdkError`, which implements `RetryInfo`.
- `smithy-nupp-rewrite-build-retries` implements `RetryStrategy` with the standard and adaptive strategies.
- `smithy-nupp-rewrite-design-contracts` moves the auth contracts out of the client and reads `Context` from `smithy.schema`.
- `smithy-nupp-rewrite-design-bindings` overrides `writeDataStream` and `readDataStream` in HTTP binding.
- `smithy-nupp-rewrite-design-codegen` emits generated schemas through `SchemaRegistry.build`, the path `SchemaConverter` shares.
- `smithy-nupp-rewrite-design-dynamic-client` loads schemas through `SchemaConverter`.

## Tests
- `schematest/converter`: the cases of D1.
- `schematest/loadedGeneratedParity`: a schema from `SchemaConverter` and one from `SchemaRegistry.build` of hand-written descriptors, the generated path, have equal identity, members, traits and extension keys.
- `schematest/noEagerBuild`: requiring `smithy.schema` builds no schema, and `getSchema` of one operation builds only the schemas it reaches, counted through the registry.
- `schematest/introspection`: a program lists the operations of a loaded service and the members of each input from schemas alone.
- `schematest/bigDecimal`: the cases of D2, and a property test that `parse(x:toString())` compares equal to `x` for generated values.
- `schematest/documentRoundTrip`: a `Document` of every Smithy data model value, big numbers and an explicit null included, written and read back through the Document serializer and deserializer, is equal to the original.
- `schemafuzz/documentRoundTrip`: a round trip fuzz target over `Document` values, seeded with `-0`, `NaN`, infinity and negative infinity, the largest and smallest value of each number type, a 1000-digit `bigDecimal`, and a union nested in a union of the same schema, which decodes what it encodes to an equal value.
- `schematest/errorFacts`: the cases of D3.
- `schematest/dataStreams`: the cases of D4.
- `retrytest/noRetries`: the cases of D5.
- `contracttest/contractValuesKeepTheirFieldsAndDefaults`: the value cases of D5, which run before `noRetries` lands.
- Covers `A4`: `smithy-nupp-rewrite-core-schema-converter`, `schematest/loadedGeneratedParity`
- Covers `A9`: `smithy-nupp-rewrite-core-schema-decimal`, `schematest/documentRoundTrip`
- Covers `A12`: `smithy-nupp-rewrite-core-schema-converter`, `schematest/noEagerBuild`
- Covers `C8`: `smithy-nupp-rewrite-core-schema-converter`, `schematest/introspection`

## Oracles
- SEP test cases: `shared/schema-serde/new-document-type-test-cases.json` at `7dcea731f5927d0bfa954cae8edc9744e20f0d82`, under `seps/accepted/`. Each case ID is the source path and the case's index. These cases go on a pass list, so they wait for the oracle runner, which waits on this spec's code. So the architecture's oracle table names `smithy-nupp-rewrite-design-foundation` as their owner, and `smithy-nupp-rewrite-build-oracle-runner` runs them, as Open items 1 says. This design's tasks put no case on a pass list.
- Schemas, decimals, error facts, the context and the retry contract: no other oracle covers them; `## Tests` carries them.

## Commands
- Stub build: `sh scripts/pkg.sh packages/smithy-schema check` and `sh scripts/pkg.sh packages/smithy-retry check`.
- Tests: `sh scripts/pkg.sh packages/smithy-schema test` and `sh scripts/pkg.sh packages/smithy-retry test`.
- Manifests: `sh scripts/bootstrap.sh --verify` and `sh scripts/test-bootstrap.sh`.
- Public surface: `nupp run src/smithy/compat/main.nupp surface --root ../..` from `packages/smithy-compat`.
- Spec checks: `python3 .github/rewrite/check_rewrite_docs.py rewrite --specs specs`.

## Decisions implemented
- AR1.2: one converter, one identity and lazy builds.
- AR7.3: the retry contract that the standard and adaptive strategies implement.
- The architecture's D8: `SdkError` stays in the client, and the schema gives error facts.
- The architecture's D9: `Context` lives in `smithy.schema`.
- The architecture's D11: `smithy.schema` imports `smithy.http` for data streams.
- The architecture's D16: big numbers pass as text, and `BigDecimal` reads them.

## Task order
The retry contract is level 0 and needs nothing else, so it lands first, in its own phase. The converter, decimals and error facts are level 1. They change different files of `smithy.schema`, so they land side by side in the next phase. The converter waits on the core model's code, because it reads the `smithy.model` shapes and traits whose remaining parts that spec's tasks build.

## Breaking changes from previous version
None. The packages are pre-release, so moving `Context` out of `smithy.client` breaks no released API.

## Open items
1. The `shared/schema-serde/new-document-type-test-cases.json` cases on the pass list, through `Document` and the JSON codec: `smithy-nupp-rewrite-build-oracle-runner`.
2. The one timestamp bound every codec checks: `smithy-nupp-rewrite-build-codecs-json`.
3. The event stream members of `ShapeSerializer` and `ShapeDeserializer`: `smithy-nupp-rewrite-design-streaming`.

<!-- task-graph -->
```mermaid
graph TD
  subgraph phase_smithy_nupp_rewrite_core_schema_level_0["smithy-nupp-rewrite-core-schema-level-0 Fill the retry contract stub"]
    smithy_nupp_rewrite_core_schema_retry["smithy-nupp-rewrite-core-schema-retry Implement noRetries"]
  end
  subgraph phase_smithy_nupp_rewrite_core_schema_level_1["smithy-nupp-rewrite-core-schema-level-1 Fill the schema stubs"]
    smithy_nupp_rewrite_core_schema_converter["smithy-nupp-rewrite-core-schema-converter Implement SchemaConverter and build fromModel through it"]
    smithy_nupp_rewrite_core_schema_decimal["smithy-nupp-rewrite-core-schema-decimal Implement BigDecimal and check big-number ranges through it"]
    smithy_nupp_rewrite_core_schema_errors["smithy-nupp-rewrite-core-schema-errors Implement the error facts and test the data stream defaults"]
  end
  spec_smithy_nupp_rewrite_design_core_model[["spec smithy-nupp-rewrite-design-core-model"]]
  smithy_nupp_rewrite_core_schema_retry --> smithy_nupp_rewrite_core_schema_converter
  smithy_nupp_rewrite_core_schema_retry --> smithy_nupp_rewrite_core_schema_decimal
  smithy_nupp_rewrite_core_schema_retry --> smithy_nupp_rewrite_core_schema_errors
  spec_smithy_nupp_rewrite_design_core_model --> smithy_nupp_rewrite_core_schema_converter
```
<!-- /task-graph -->

## Tasks
- [ ] `smithy-nupp-rewrite-core-schema-level-0` Fill the retry contract stub (**PHASE**)
  - [ ] `smithy-nupp-rewrite-core-schema-retry` Implement `noRetries`
    - Implements: S4.1, AR7.3, §D5
    - Replaces every stub body in `packages/smithy-retry/src/smithy/retry/init.nupp`, keeping each stub signature.
    - Uses: `smithy.retry`
    - `retrytest/noRetries` proves the cases of D5; the pre-ready checks pass.
    - Rollback: revert the PR; the stub stays and still builds.
- [ ] `smithy-nupp-rewrite-core-schema-level-1` Fill the schema stubs (**PARALLEL**) (**PHASE**)
  - [ ] `smithy-nupp-rewrite-core-schema-converter` Implement `SchemaConverter` and build `fromModel` through it
    - Depends on spec: `smithy-nupp-rewrite-design-core-model`
    - Implements: S1.1, S1.2, AR1.2, §D1
    - Replaces every stub body in `packages/smithy-schema/src/smithy/schema/converter.nupp`, keeping each stub signature.
    - Changes `packages/smithy-schema/src/smithy/schema/registry.nupp`: `SchemaRegistry.fromModel` builds through `SchemaConverter`, keeping its signature.
    - Uses: `smithy.schema`, `smithy.model`
    - `schematest/converter`, `schematest/loadedGeneratedParity`, `schematest/noEagerBuild` and `schematest/introspection` prove D1, `A4`, `A12` and `C8`; the landed schema, codec and dynamic client tests keep passing.
    - Rollback: revert the PR; the stub stays and still builds, and `fromModel` keeps its landed path.
  - [ ] `smithy-nupp-rewrite-core-schema-decimal` Implement `BigDecimal` and check big-number ranges through it
    - Implements: S2.1, S2.2, AR1.2, §D2
    - Replaces every stub body in `packages/smithy-schema/src/smithy/schema/bigdecimal.nupp`, keeping each stub signature.
    - Changes `packages/smithy-schema/src/smithy/schema/value.nupp`: the range and integer checks of `bigInteger` and `bigDecimal` values compare through `BigDecimal`.
    - Uses: `smithy.schema`
    - `schematest/bigDecimal`, `schematest/documentRoundTrip` and the `schemafuzz/documentRoundTrip` fuzz target prove D2 and `A9`; the pre-ready checks pass.
    - Rollback: revert the PR; the stub stays and still builds, and big numbers skip range checks as before.
  - [ ] `smithy-nupp-rewrite-core-schema-errors` Implement the error facts and test the data stream defaults
    - Implements: S3.1, S3.2, AR1.2, §D3, §D4
    - Replaces every stub body in `packages/smithy-schema/src/smithy/schema/errors.nupp`, keeping each stub signature.
    - Uses: `smithy.schema`
    - `schematest/errorFacts` and `schematest/dataStreams` prove D3 and D4, and the moved `Context` passes the client's `contexttest`; the pre-ready checks pass.
    - Rollback: revert the PR; the stub stays and still builds.
