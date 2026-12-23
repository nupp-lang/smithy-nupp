# Smithy Nupp rewrite: core schema design

Schemas, values, the typed context, error facts and the data stream members in `smithy.schema`, and the retry contract in `smithy.retry`. It answers AR1.2 and AR7.3 of `smithy-nupp-rewrite-architecture`.

## Requirements
### Requirement S1: One converter
1. `SchemaConverter` SHALL be the one converter from the shapes of a loaded `Model` to schemas. It SHALL build a shape's schema on first use, with the schemas it reaches, so that loaded and generated schemas share one identity, one set of extension keys and one traversal (AR1.2).
2. Loading the SDK SHALL build no schema, and a converter SHALL never build a shape that no asked-for shape reaches (AR1.2).
### Requirement S2: Values
1. `BigDecimal` SHALL be the one exact decimal type, carrying every `bigInteger` and `bigDecimal` value through serializers, deserializers and Documents for every codec. It SHALL compare by value, bound its digits on parse, and check the range of every such value (AR1.2).
2. A `Document` SHALL keep every Smithy data model value through a serializer and a deserializer (AR1.2).
### Requirement S3: Context and error facts
1. `Context` and `ContextKey` SHALL live in `smithy.schema`, so shared signers and auth schemes read them without importing the client (AR1.2).
2. An error schema SHALL give its HTTP status and its fault as Smithy-Java's `ModeledException` and `ErrorFault` do (AR1.2).
### Requirement S4: Retry contract
1. `smithy.retry` SHALL hold the retry contract of Smithy-Java's `retries-api`, and `noRetries` SHALL allow the first attempt and fail every refresh (AR7.3).

## Scope
This design owns the `runtime-schemas` and `runtime-values` areas of the architecture's `## Major component contracts`, the `Schemas and values` and `Retry contract` rows of `## Components`, and the Smithy-Java reference mapping for `core/src/main/java/software/amazon/smithy/java/core/schema/Schema.java`. Its packages are `smithy.retry` at level 0, which imports no rewrite package, and `smithy.schema` at level 1, which imports `smithy.model` and, by the architecture's D11, `smithy.http`. It builds on the `smithy.model` and `smithy.http` stubs of `smithy-nupp-rewrite-design-core-model` and `smithy-nupp-rewrite-design-http`, and redefines none of their symbols.

Most of `smithy.schema` is landed and stays as it is: `Schema`, `MemberSchema`, `OperationSchema`, `SchemaRegistry` with its descriptors, `TraitKey` and `TraitKeys`, `SchemaExtensionKey`, the serializer stack, the `Document` family, `TypeRegistry`, `Value`, `ApiOperation` and `ApiService` with their stream members, and `SchemaGuidedDocumentBuilder`. This design adds `SchemaConverter`, `BigDecimal`, `errorFault`, `httpStatusCode`, `TraitKeys.httpError` and the data stream members of the serde interfaces, and moves every big-number member of the serde interfaces and Documents from decimal text to `BigDecimal`. It moves `Context` from `smithy.client`, and it adds `smithy.retry`. This spec's revision moves the codec contract, `Codec`, `MessageSerializer`, `MessageDeserializer` and `SerdeError`, from `smithy.codec` into `smithy.schema`, as Smithy-Java keeps `Codec` and `SerializationException` in core's `serde` package, so HTTP binding names a codec without importing a codec package; `smithy-nupp-rewrite-design-bindings` moves the code in its pull request.

Out of scope: `StandardRetryStrategy` and `AdaptiveRetryStrategy`, which `smithy-nupp-rewrite-build-retries` builds; `SdkError`, which stays in `smithy.client` by the architecture's D8; generated schemas, which `smithy-nupp-rewrite-design-codegen` emits through `SchemaRegistry.build`.

Not designed here: the event stream members of the serde interfaces, which `smithy-nupp-rewrite-design-streaming` designs; the shared timestamp bound, which `smithy-nupp-rewrite-build-codecs-json` puts in the codec helpers; whether a retry strategy refuses a second owner, as Smithy-Java's `Claimable` does, which `smithy-nupp-rewrite-build-retries` decides with the stateful strategies it builds.

## Files
Packages: `smithy.schema` at `packages/smithy-schema/` and `smithy.retry` at `packages/smithy-retry/`. The landed files keep their code, with these changes in this PR:
- The landed `Context` module of `smithy.client` moves to `packages/smithy-schema/src/smithy/schema/context.nupp` unchanged, and `smithy.client` stops exporting `Context` and `ContextKey`. Its users in `smithy-client`, `smithy-aws`, `smithy-dynamic` and `smithy-conformance` import them from `smithy.schema`.
- `packages/smithy-schema/src/smithy/schema/serialization.nupp` gains `writeDataStream` and `readDataStream`, with Smithy-Java's default bodies, so no landed serializer changes for them.
- `packages/smithy-schema/src/smithy/schema/bigdecimal.nupp` lands as working code, not a stub, because the big-number members now carry it: `writeBigInteger`, `writeBigDecimal`, `readBigInteger` and `readBigDecimal` of the serde interfaces, `asBigInteger` and `asBigDecimal` of `Document`, and `BigNumberDocument.value` take `BigDecimal` where they took decimal text, as stages.md's core schema rule says the one exact decimal type carries big numbers for every codec. Their implementations in `packages/smithy-schema/src/smithy/schema/document.nupp`, `packages/smithy-codec/src/smithy/codec/json.nupp` and `packages/smithy-binding/src/smithy/binding/httpbinding.nupp` change with them, and `packages/smithy-schema/tests/bigdecimaltest.nupp` proves D2. The JSON codec reads a big number from the text of its token in the message, through the serde document that `serde.json.decodedocument` returns, so no digit is lost to a float, and it reads a message whose number is past the float range, which `serde.json.pull` refuses, the same way. HTTP binding writes a big number's `toString` into a label, query or header and reads it back with `parse`. A big-number `Document`'s `asLong` reads every digit. `packages/smithy-schema/src/smithy/schema/value.nupp` takes a `BigDecimal` as a big number's value in its type check, and writes it by its text in the uniqueItems comparison and in `Value.redact`. The comparators of `packages/smithy-conformance/src/smithy/conformance/assertions.nupp` compare two `BigDecimal` values with `compareTo` and write one by its text.
- `packages/smithy-schema/src/smithy/schema/traits.nupp` gains `TraitKeys.httpError`, as Smithy-Java's `TraitKey.HTTP_ERROR_TRAIT`, which `httpStatusCode` reads.
- The two `Context` tests of `packages/smithy-client/tests/contexttest.nupp` move to `packages/smithy-schema/tests/contexttest.nupp`, beside the moved code; the client keeps its identity resolver test.
- `scripts/bootstrap.sh`, `scripts/check-all.sh` and `scripts/test-bootstrap.sh` add `smithy-retry`, put `smithy-http` before `smithy-schema` in their dependency order, and give `smithy-schema` and `smithy-codec` the `smithy-http` root that D11 needs. `bootstrap.sh` regenerates the three manifests.

| Path | Holds | Lands with |
| --- | --- | --- |
| `packages/smithy-schema/src/smithy/schema/converter.nupp` | stub | spec |
| `packages/smithy-schema/src/smithy/schema/errors.nupp` | stub | spec |
| `packages/smithy-retry/src/smithy/retry/init.nupp` | stub | spec |
| `packages/smithy-retry/tests/contracttest.nupp` | build | spec |
| `packages/smithy-schema/tests/bigdecimaltest.nupp` | build | spec |
| `scripts/depcheck/rules/smithy-schema.txt` | build | spec |
| `scripts/depcheck/rules/smithy-retry.txt` | build | spec |

- `packages/smithy-schema/src/smithy/schema/init.nupp` exports `Context`, `ContextKey`, `SchemaConverter`, `ErrorFault`, `errorFault`, `httpStatusCode` and `BigDecimal` beside the landed exports. `packages/smithy-schema/surface.json`, `packages/smithy-client/surface.json`, `packages/smithy-codec/surface.json` and the new `packages/smithy-retry/surface.json` record the changes.
- `packages/smithy-retry/tests/contracttest.nupp` checks the contract's values without calling a stub, so the package's test step runs before `noRetries` lands.
- With this spec's revision, `packages/smithy-schema/src/smithy/schema/codec.nupp` holds the codec contract, and `init.nupp` exports `Codec`, `MessageSerializer`, `MessageDeserializer` and `SerdeError`. `smithy.codec` stops exporting them and its re-exports of `ShapeSerializer` and `ShapeDeserializer`, and keeps `JsonCodec`, `JsonSettings` and the JSON serializer and deserializer. `smithy-nupp-rewrite-design-bindings` lands this move with every importer that names a moved record, as its task's `Changes` bullet lists.

## Symbols and signatures
The stubs give every signature; this section says what they can't.

- `SchemaConverter` (`converter.nupp`): Smithy-Java's `SchemaConverter`, the one converter. It holds its model privately. Its cache is keyed by shape ID, so a recursive shape resolves to the schema being built, and a schema is published only once it is whole. Like Smithy-Java's, it converts shapes to `Schema`s and nothing else: an operation's `OperationSchema` comes from `SchemaRegistry.fromModel`, which makes one converter over the model, asks it for every shape of the model's closure, and builds each operation's `OperationSchema` from the converter's schemas of its input, output and errors, with the service, auth and endpoint rules the landed `describe` reads. The landed `SchemaRegistry.build` of generated descriptors makes the same schemas, so there is one conversion path. A program lists a loaded service's operations by reading the registry's `operations` map and each `OperationSchema.input.members`, from schemas alone. Smithy-Java's static `createDocumentBuilder` is the landed `SchemaGuidedDocumentBuilder`, which needs no second door.
- `BigDecimal` (`bigdecimal.nupp`): the one exact decimal type, for values Smithy-Java holds as `java.math.BigInteger` and `BigDecimal`. A bigInteger value is a `BigDecimal` whose `isInteger()` is true, so one type carries both. Its sign, digits and exponent are private, and it keeps them in one normal form, so equal values have equal parts. Its methods take Java's `BigDecimal` names: `parse` for `new BigDecimal(String)`, `valueOf`, `toString`, `signum`, `compareTo`, `toBigInteger` and `doubleValue`, plus `isInteger`. Parsing refuses more than `maxDigits` digits and an exponent beyond `maxDigits * 100`, so a hostile text can't take unbounded memory. Unlike Java's, it keeps no scale: `parse("1.50")` is the value `1.5`, with the text `"1.5"`, because the codecs and Documents carry values, not scales. `toString` writes no more digits than `parse` allows by default, so `parse(x:toString())` equals `x` for every `x` that `parse` returns by default. `doubleValue` always returns a float. D2 gives the full rules.
- `errorFault` and `httpStatusCode` (`errors.nupp`): Smithy-Java's `ErrorFault.ofHttpStatusCode` and `ModeledException.getHttpStatusCode`, as functions, because Nupp puts no function on a string union. `httpStatusCode` reads `TraitKeys.httpError` and `TraitKeys.error`. A modeled error is a value of its error schema, a `Document` or a generated record, and the client's `SdkError` carries it (D8).
- `Context` and `ContextKey` (`context.nupp`, moved): Smithy-Java's `Context` and `Context.Key`, unchanged by the move. A `Context` is mutable, and one belongs to one call.
- `Codec`, `MessageSerializer`, `MessageDeserializer` and `SerdeError` (`codec.nupp`): the codec contract, moved unchanged from `smithy.codec`. `Codec` is Smithy-Java's `core.serde.Codec`: it names a media type and makes one serializer or deserializer per message. Its serializers differ from Smithy-Java's, which write to a stream: a `MessageSerializer` is a `ShapeSerializer` that keeps its output text and first failure, and a `MessageDeserializer` a `ShapeDeserializer` that keeps its first failure. Smithy-Java has no type for these, and so these two names are this SDK's. `SerdeError` is the value form of Smithy-Java's `SerializationException`: a member path and a fixed reason, never the offending value. `Codec` and `SerdeError` are public, as `Codec` and `SerializationException` are in Smithy-Java. `MessageSerializer` and `MessageDeserializer` have no Smithy-Java source; they are public because `Codec`'s signature returns them.
- `ShapeSerializer.writeDataStream` and `ShapeDeserializer.readDataStream` (`serialization.nupp`): Smithy-Java's members of the same names. They carry an `HttpBody`, the data stream that D11 keeps in `smithy.http`. The default write does nothing and the default read raises, as Smithy-Java's do. HTTP binding overrides both.
- `smithy.retry` (`retry/init.nupp`): Smithy-Java's `retries-api` with `Duration` as whole milliseconds and each exception as an error value. `TokenAcquisitionFailed` is `TokenAcquisitionFailedException`, `RetrySafety` is a string union, and `RetryToken` is an empty marker, as in Smithy-Java. `RetryStrategy.toBuilder` is left out: a strategy is built by its constructor with named arguments, as D3 builds the pipeline. `AcquireInitialTokenFlags` is the constant `IS_LONG_POLLING` and the function `isLongPolling`. `Claimable` is left out, as `## Scope` hands off. A strategy may raise for a token used twice or issued by another strategy, as Smithy-Java's contract allows; `noRetries` never does, as Smithy-Java's `NoRetryImpl` never does.

## Contracts
### D1: The converter
`SchemaConverter.getSchema` builds what it is asked for, and no more. Each "not built" row is observed with an unreachable shape the converter can't build: a hand-built model gives that shape a member whose target is missing, so building it would fail.

| Input | Expected |
| --- | --- |
| `getSchema` of structure `A` with a member targeting `B`, twice, in a model whose unreachable `Z` has a missing target | The same `Schema` both times, its member targeting `B`'s schema; no error, so `Z` was not built |
| `getSchema` of a structure that targets itself | One schema whose member targets the same schema |
| Two converters over one model, `getSchema` of `A` on each | Equal IDs, members and traits; two separate schemas |
| `getSchema` of `Z` | nil and a `RegistryError` of kind `unknown-target` naming `Z`; a later call fails the same way |
| A model with services `S1` and `S2`, where `S2`'s operation input has a missing target; `getSchema` of `S1`'s operation input | The schema; no error, so nothing of `S2` was built |
| `SchemaRegistry.fromModel` of a model with operation `O` | `operation(O)` holds input, output and error schemas with the IDs and members of `O`'s input, output and errors |
| `SchemaRegistry.fromModel` and `SchemaRegistry.build` of the same shapes' descriptors | Schemas with equal IDs, members, traits and extension keys |
| The registry's `operations` map of a loaded service | Each operation's ID, and its input's member names |
| Requiring `smithy.schema` | No converter and no schema exist |

### D2: Exact decimals
`BigDecimal` reads decimal text exactly and compares by value. `parse` reads an optional sign, digits with at most one point and at least one digit in all, and an optional `e` or `E` exponent with its own optional sign. It strips leading and trailing zeros into the exponent, so a value has one form. Zero is sign 0, digits `"0"`, exponent 0. Two values are equal exactly when `compareTo` gives 0, which holds exactly when their sign, digits and exponent are equal. `maxDigits`, 1000 by default, counts the digit characters before the exponent as written, leading and trailing zeros included. The value's exponent must be within `maxDigits * 100` of 0, and the written exponent may have at most 9 digits after its leading zeros whatever `maxDigits` is. An error message names a 1-based offset into the text, or the bound the text passes. Unlike Java's `BigDecimal`, a value keeps no scale. `toString` writes plain notation when that takes at most 1000 digits and at most 5 zeros between the point and the digits, and otherwise the digits and an `E` exponent. The 5 zeros are Java's rule for a value below `1E-6`, and the 1000 digits are the default bound, so `parse` with the default bound reads back every text `toString` writes. `doubleValue` returns the nearest float, always a float.

The JSON codec and HTTP binding carry the same values. The JSON codec writes `toString` as the number token and reads the token's text with `parse`. HTTP binding writes `toString` into a label, query or header and reads the text with `parse`.

| Input | Expected |
| --- | --- |
| `parse("1.50")` and `parse("15E-1")` | Each is `1.5` by `toString`; `compareTo` gives 0 |
| `parse("-0.000")`, `parse("0E+99")` | Both are zero: `signum()` 0, `toString()` `"0"`, equal to `parse("0")` |
| `parse("+7")`, `parse("007")`, `parse("5.")`, `parse(".5")` | `"7"`, `"7"`, `"5"`, `"0.5"` |
| `parse("1200")` and `parse("0.002")` | `toString()` gives the same text |
| `parse("12345678901234567890123")` | `isInteger()` is true; `toString()` is the same text |
| `parse("-2.75"):toBigInteger()` | `-2`, toward zero |
| `parse("10"):compareTo(parse("9.99"))` and `parse("-10"):compareTo(parse("-9.99"))` | 1 and -1 |
| `parse("1.2.3")`, `parse("")`, `parse("-")`, `parse("1e")`, `parse("0x10")`, `parse("NaN")` | nil, naming offsets 4, 1, 2, 3, 2 and 1 |
| `parse("1e400", 3)` | nil and a message naming the exponent bound |
| `parse` of 1001 digits, and of 1000 digits | nil naming 1000 digits; a value |
| `valueOf(0.1)`, `valueOf(-0.0)`, `valueOf(0 / 0)`, `valueOf(math.huge)` | `0.1`; zero; nil; nil |
| `parse("1E-6")`, `parse("1E-7")`, `parse("12E-7")`, `parse("12E-8")` | `"0.000001"`, `"1E-7"`, `"0.0000012"`, `"12E-8"` |
| `parse("1E6")`, `parse("3000000000")` | `"1000000"`, `"3000000000"` |
| `parse("1E999")`, `parse("1E1000")` | `1` and 999 zeros; `"1E1000"` |
| 999 nines with `E1`, and with `E2` | The 1000-digit plain text; the nines and `E2` |
| `parse("1E100000")` and `parse("1E100001")` | A value written `"1E100000"`; nil naming the exponent bound |
| `parse("1E999999999", 10000000)` and `parse("1E1000000000", 100000000)` | A value; nil, as the exponent has 10 digits |
| `parse(x:toString())` for 400 seeded values of up to 1000 digits, with exponents near 0 and near ±100000 | Equal to `x`, with the same text |
| `parse("300"):doubleValue()`, `parse("1E400"):doubleValue()`, `parse("1E-400"):doubleValue()` | The float `300.0`; infinity; `0.0` |
| `asLong` of a `bigInteger` Document `9007199254740993`, and of `9223372036854775808` | `9007199254740993`; an out-of-range error |
| The JSON body `{"whole":12345678901234567890123}` read as a `bigInteger`, and a 101-digit `bigDecimal` | Every digit, by `toString` |
| A JSON list `[1e400]` read as `bigDecimal` values | `1` and 400 zeros, though the number is past the float range |
| A JSON `bigDecimal` token of 1002 digits | A failure naming 1000 digits |
| `writeBigDecimal` of `parse("1E-7")` and `parse("1E1000")` in JSON | The tokens `1E-7` and `1E1000` |
| A `bigInteger` label `12345678901234567890123`, a `bigDecimal` query `-0.000012345678901234567890123` and header `1E-7` | The same texts in the path, query and header |
| Response headers `-12345678901234567890123` as a `bigInteger` and `1.50E+400` as a `bigDecimal` | Every digit; `15` and 399 zeros |
| A `bigInteger` header `1.5` | A failure naming the member |
| `Value.validate` of a `bigInteger` and a `bigDecimal` member holding `BigDecimal` values | No type error |
| A `smithy.api#uniqueItems` list of `12345678901234567890123` and `1234567890123456789012.3E1`, and of two values one apart | One `uniqueItems` error; none |
| `Value.redact` of a `bigInteger` member `12345678901234567890123` | Text holding `12345678901234567890123` |
| `assertDocumentEquals` of `bigDecimal` members `12345678901234567890.5` and `1234567890123456789050E-2`, and of `.5` against `.6` | No mismatch; one mismatch writing both texts |
| A `bigDecimal` member with `smithy.api#range` min `0.5` and value `0.49` | One `smithy.api#range` validation error |
| A `bigInteger` member with value `1.5` | A validation error, since the value isn't an integer |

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
A strategy issues tokens, and `noRetries` allows exactly one attempt, as Smithy-Java's `NoRetryImpl`.

| Input | Expected |
| --- | --- |
| `noRetries():acquireInitialToken(AcquireInitialTokenRequest(scope = "s"))` | A token and `delayMs` 0 |
| `refreshRetryToken` of that token on `noRetries()`, twice | nil and `TokenAcquisitionFailed` with message `No retries available` and `delayMs` 0, both times; no raise |
| `recordSuccess` of that token, twice | A response holding a token, both times; no raise |
| `recordSuccess` of a token another strategy issued | A response holding a token; no raise |
| `noRetries():maxAttempts()` | 1 |
| `isLongPolling(IS_LONG_POLLING)`, `isLongPolling(0)`, `isLongPolling(3)` | true, false, true |
| `AcquireInitialTokenRequest(scope = "s")` | `flags` is 0 |
| `RefreshRetryTokenRequest(token = t, failure = f)` | `suggestedDelayMs` is nil |

## Lifecycle and failure
A schema is immutable once published, and its extension slots are written once, as the landed `extension.nupp` holds. A converter's cache lives as long as the converter. A failed build caches nothing and publishes no partial schema. `BigDecimal` values are immutable. A `Context` is mutable and belongs to one call; the pipeline makes one per call, and nothing shares one across calls. A retry token belongs to the call that acquired it. A strategy may raise for a token used twice or issued by another strategy; `noRetries` never does. `TokenAcquisitionFailed` and `RegistryError` carry no value bytes or credentials.

## Integration
- `smithy-nupp-rewrite-design-core-client` builds the pipeline on `ApiOperation`, `Context`, the serde interfaces and the retry contract. It wraps a modeled error in `SdkError`, which implements `RetryInfo`.
- `smithy-nupp-rewrite-build-retries` implements `RetryStrategy` with the standard and adaptive strategies.
- `smithy-nupp-rewrite-design-contracts` moves the auth contracts out of the client and reads `Context` from `smithy.schema`.
- `smithy-nupp-rewrite-design-bindings` overrides `writeDataStream` and `readDataStream` in HTTP binding.
- `smithy-nupp-rewrite-design-codegen` emits generated schemas through `SchemaRegistry.build`, the path `SchemaConverter` shares.
- `smithy-nupp-rewrite-design-dynamic-client` loads schemas through `SchemaConverter`.

## Tests
Each level 1 task writes its own test file, so the three tasks that run side by side change no file in common. Every file runs with the package tests, `sh scripts/pkg.sh packages/smithy-schema test`.

- `convertertest/converter`: the cases of D1, in `packages/smithy-schema/tests/convertertest.nupp`.
- `convertertest/loadedGeneratedParity`: a schema from `SchemaConverter` and one from `SchemaRegistry.build` of hand-written descriptors, the generated path, have equal identity, members, traits and extension keys.
- `convertertest/noEagerBuild`: the "not built" rows of D1, each with an unreachable shape that can't be built.
- `convertertest/introspection`: a program lists the operations of a loaded service and the members of each input from the registry's `operations` map alone.
- `bigdecimaltest/*`: the parse, compare, text, bound and `doubleValue` cases of D2, in `packages/smithy-schema/tests/bigdecimaltest.nupp`, which lands with this spec, with a seeded property test that `parse(x:toString())` compares equal to `x` for values of up to 1000 digits and exponents near ±100000.
- `documenttest/documentHoldsSchemaAndAccessors`, `valuetest/typesAndTellsApartBigNumbers`, `jsoncodectest/testBigNumbersReadEveryDigit`, `jsoncodectest/testJsonNameAndTimestampFormats`, `httpbindingtest/testBigNumbersKeepEveryDigitInALabelAQueryAHeaderAndTheBody` and `assertionstest/documentEqualsComparesBigNumbersByValue`: the `asLong`, value, JSON, HTTP binding and comparator rows of D2, in the landed test files, changed with this spec.
- `documentroundtriptest/everyValue`: a `Document` of every Smithy data model value, big numbers and an explicit null included, written and read back through the Document serializer and deserializer, is equal to the original, in `packages/smithy-schema/tests/documentroundtriptest.nupp`.
- `documentroundtriptest/seededRoundTrip`: a round trip property test over generated `Document` values, seeded with `-0`, `NaN`, infinity and negative infinity, the largest and smallest value of each number type, a 1000-digit `bigDecimal`, and a union nested in a union of the same schema, which decodes what it encodes to an equal value through the Document serializer and deserializer.
- `documentroundtriptest/bigNumberRanges`: the range and integer rows of D2.
- `errorstest/errorFacts`: the cases of D3, in `packages/smithy-schema/tests/errorstest.nupp`.
- `errorstest/dataStreams`: the cases of D4.
- `contexttest/*`: the moved `Context` tests, in `packages/smithy-schema/tests/contexttest.nupp`.
- `retrytest/noRetries`: the `noRetries` and `isLongPolling` cases of D5, in `packages/smithy-retry/tests/retrytest.nupp`.
- `contracttest/contractValuesKeepTheirFieldsAndDefaults`: the value cases of D5, which run before `noRetries` lands.
- Covers `A4`: `smithy-nupp-rewrite-core-schema-converter`, `convertertest/loadedGeneratedParity`
- Covers `A9`: `smithy-nupp-rewrite-core-schema-decimal`, `documentroundtriptest/everyValue`
- Covers `A12`: `smithy-nupp-rewrite-core-schema-converter`, `convertertest/noEagerBuild`
- Covers `C8`: `smithy-nupp-rewrite-core-schema-converter`, `convertertest/introspection`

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
- The guide's core schema rule in stages.md: the one exact decimal type, held as sign, digits and exponent and compared by value, with bounded access, carries big numbers for every codec.

## Task order
The retry contract is level 0 and needs nothing else, so it lands first, in its own phase. The converter, decimals and error facts are level 1. They change different files of `smithy.schema` and each adds its own test file, so they land side by side in the next phase. The converter waits on the core model's code, because it reads the `smithy.model` shapes and traits whose remaining parts that spec's tasks build.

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
    smithy_nupp_rewrite_core_schema_decimal["smithy-nupp-rewrite-core-schema-decimal Check big-number ranges through BigDecimal and prove the document round trip"]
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
- [x] `smithy-nupp-rewrite-core-schema-level-0` Fill the retry contract stub (**PHASE**)
  - [x] `smithy-nupp-rewrite-core-schema-retry` Implement `noRetries`
    - Implements: S4.1, AR7.3, §D5
    - Replaces every stub body in `packages/smithy-retry/src/smithy/retry/init.nupp`, keeping each stub signature.
    - Uses: `smithy.retry`
    - Adds `packages/smithy-retry/tests/retrytest.nupp`.
    - Changes `scripts/check-all.sh`, `scripts/test-wrapper.sh` and `.github/workflows/smithy-nupp.yml`: packages test two at a time, longest first, each log printed when its package finishes and on INT or TERM, no package starting after a failure, and the first failure in the fixed order setting the exit status, so the build fits its 75-minute limit.
    - Door: two-way: `CHECK_ALL_LANES`, the number of packages `scripts/check-all.sh` tests at once, default 2; CI, `.github/workflows/nightly.yml` and local runs read it, and it is no SDK API, so it can change at any time.
    - `retrytest/noRetries` proves the cases of D5; the pre-ready checks pass.
    - Rollback: revert the PR; the stub stays and still builds.
- [ ] `smithy-nupp-rewrite-core-schema-level-1` Fill the schema stubs (**PARALLEL**) (**PHASE**)
  - [ ] `smithy-nupp-rewrite-core-schema-converter` Implement `SchemaConverter` and build `fromModel` through it
    - Depends on spec: `smithy-nupp-rewrite-design-core-model`
    - Implements: S1.1, S1.2, AR1.2, §D1
    - Replaces every stub body in `packages/smithy-schema/src/smithy/schema/converter.nupp`, keeping each stub signature.
    - Changes `packages/smithy-schema/src/smithy/schema/registry.nupp`: `SchemaRegistry.fromModel` builds through `SchemaConverter`, keeping its signature.
    - Uses: `smithy.schema`, `smithy.model`
    - Adds `packages/smithy-schema/tests/convertertest.nupp`.
    - `convertertest/converter`, `convertertest/loadedGeneratedParity`, `convertertest/noEagerBuild` and `convertertest/introspection` prove D1, `A4`, `A12` and `C8`; the landed schema, codec and dynamic client tests keep passing.
    - Rollback: revert the PR; the stub stays and still builds, and `fromModel` keeps its landed path.
  - [ ] `smithy-nupp-rewrite-core-schema-decimal` Check big-number ranges through `BigDecimal` and prove the document round trip
    - Implements: S2.1, S2.2, AR1.2, §D2
    - Changes `packages/smithy-schema/src/smithy/schema/value.nupp`: the range and integer checks of `bigInteger` and `bigDecimal` values compare through `BigDecimal`, beside the type check at `check`, which takes a `BigDecimal` since this spec landed.
    - Adds `packages/smithy-schema/tests/documentroundtriptest.nupp`.
    - Uses: `smithy.schema`
    - `documentroundtriptest/everyValue`, `documentroundtriptest/seededRoundTrip` and `documentroundtriptest/bigNumberRanges` prove the range rows of D2 and `A9`; the pre-ready checks pass.
    - Rollback: revert the PR; big numbers skip range checks as before.
  - [ ] `smithy-nupp-rewrite-core-schema-errors` Implement the error facts and test the data stream defaults
    - Implements: S3.1, S3.2, AR1.2, §D3, §D4
    - Replaces every stub body in `packages/smithy-schema/src/smithy/schema/errors.nupp`, keeping each stub signature.
    - Uses: `smithy.schema`
    - Adds `packages/smithy-schema/tests/errorstest.nupp`.
    - `errorstest/errorFacts` and `errorstest/dataStreams` prove D3 and D4, and the moved `Context` passes `contexttest`; the pre-ready checks pass.
    - Rollback: revert the PR; the stub stays and still builds.
