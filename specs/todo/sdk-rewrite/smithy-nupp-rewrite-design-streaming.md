# Smithy Nupp rewrite: streaming design

Event streams, the AWS event stream frame codec and event mapping, data stream replay and the per-chunk validation of a streaming response checksum. The event stream contracts sit in `smithy.schema` beside the serde interfaces, as Smithy-Java's `core` holds them; the AWS frame codec and event mapping are `smithy.eventstream`, as Smithy-Java's `aws-event-streams`. It answers AR7.1 of `smithy-nupp-rewrite-architecture`.

## Requirements
### Requirement S1: Event streams
1. An event stream SHALL be one value a protocol writes events to and reads events from, with a reader, a writer, a close and a close with an error, as Smithy-Java's `EventStream` (AR7.1).
2. A serializer and a deserializer that support event streams SHALL write and read one through `writeEventStream` and `readEventStream`, and one that doesn't SHALL fail naming the operation it can't do (AR7.1).
3. An event encoder SHALL turn each event and each failure into a frame, a frame encoder each frame into bytes, and the decoders back; a factory SHALL make a protocol's encoders, and each frame SHALL pass through the frame processors added to it in order, the closing frames included (AR7.1).
4. An outgoing event stream SHALL bind to a request body that carries its initial event and then each written event's frame; an incoming one SHALL bind to a response body, reading its initial event when one is expected and then each event (AR7.1, SC3).
5. An auth scheme MAY sign each frame through its event signer, seeded by the request's signature; a scheme with none SHALL pass frames unchanged, as Smithy-Java's `AuthScheme.eventSigner` defaults to `FrameProcessor.identity()` (AR7.1).
### Requirement S2: The AWS frame codec and event mapping
1. The frame codec SHALL encode and decode the `application/vnd.amazon.eventstream` message: the prelude of total length, headers length and prelude CRC32, the typed headers, the payload and the message CRC32 (AR7.1).
2. A frame whose length, header or CRC is wrong SHALL fail with a `BodyError` naming the part, and decoding SHALL take a frame split over any number of reads (AR7.1).
3. One mapping SHALL turn a modeled event into a frame and back for every protocol that carries AWS event streams: `:message-type` `event` with `:event-type` the member's name and `:content-type` the payload's, a modeled error as `exception` with `:exception-type`, any other failure as `error` with `:error-code` and `:error-message`, and the initial request or response as its event type, as Smithy-Java's `AwsEventShapeEncoder` and `AwsEventShapeDecoder` (AR7.1).
### Requirement S3: Data streams
1. An attempt SHALL resend a request body only when it is replayable or the transfer state shows no byte of it was sent; otherwise the call fails with the attempt's error and no retry (AR7.1).
2. A streaming response whose chunks carry checksums SHALL validate each chunk before any of its bytes reach the caller, holding at most one chunk (AR7.1, SC7).

## Scope
This design owns the `streaming-event-streams-checksums` area of the architecture's `## Major component contracts` but its flexible checksum and `aws-chunked` part, which `smithy-nupp-rewrite-design-http` owns; the `Event streams` row of `## Components`; the streaming SEP case row of `## Quality gates`; the streaming part of `SC7` and `SC3`, and `C6`'s data stream test. Its package is `smithy.eventstream` at level 3, shared, which imports `smithy.codec`, `smithy.http` and `smithy.schema`. It adds the event stream contracts and the event signer to `smithy.schema`, and the replay and per-chunk checksum rules to `smithy.http`, each in a new file, so no task of `smithy-nupp-rewrite-design-core-schema` or `smithy-nupp-rewrite-design-http` shares a file with it.

It audits `packages/smithy-http/src/smithy/http/eventstream.nupp`, whose `EventStreamUnsupported` is the first milestone's refusal of event streams. It stays until a protocol carries event streams, and `smithy-nupp-rewrite-build-protocols-aws` retires it.

Out of scope: HTTP/2, which no transport speaks at the pin, so an event stream runs over HTTP/1.1 chunked bodies, as the architecture's `## Transport` says; a whole-body response checksum on an unbounded stream, where `SC7`'s before-delivery rule conflicts with the `streaming-event-streams-checksums` contract against buffering an unbounded body, which waits on the owner's decision in the architecture's `## Open decisions`, so no task builds it before then; until then such a body is delivered with its whole-body checksum not validated, as Smithy-Java does today, and per-chunk validation still runs.

Not designed here: the event stream members of each protocol's serializer and deserializer, which `smithy-nupp-rewrite-build-protocols-aws` builds over these contracts and this mapping; the SigV4 event signer, which `smithy-nupp-rewrite-build-sigv4` builds as the scheme's `eventSigner`; a generated client's event stream call, `eventstreamtest/pipelineRoundTrip`, which `smithy-nupp-rewrite-build-test-services` runs, as Open items 1 says; the attempt loop that applies S3.1, and the plugin that wraps a streaming response with `streamingtest/dataStreamRoundTrip`, which `smithy-nupp-rewrite-design-core-client`'s tasks build, as Open items 2 and 3 say.

## Files
These changes land in this PR:
- `packages/smithy-schema/src/smithy/schema/eventstream.nupp` holds the event stream contracts and the event signer, and `packages/smithy-schema/src/smithy/schema/init.nupp` exports them, with `packages/smithy-schema/surface.json`.
- `packages/smithy-http/src/smithy/http/streaming.nupp` holds the replay and per-chunk checksum rules, and `packages/smithy-http/src/smithy/http/init.nupp` exports them, with `packages/smithy-http/surface.json`.
- `scripts/bootstrap.sh`, `scripts/check-all.sh` and `scripts/test-bootstrap.sh` add `smithy-eventstream` after `smithy-codec`.

| Path | Holds | Lands with |
| --- | --- | --- |
| `packages/smithy-schema/src/smithy/schema/eventstream.nupp` | stub | spec |
| `packages/smithy-http/src/smithy/http/streaming.nupp` | stub | spec |
| `packages/smithy-eventstream/src/smithy/eventstream/frame.nupp` | stub | spec |
| `packages/smithy-eventstream/src/smithy/eventstream/codec.nupp` | stub | spec |
| `packages/smithy-eventstream/src/smithy/eventstream/events.nupp` | stub | spec |
| `packages/smithy-eventstream/src/smithy/eventstream/init.nupp` | build | spec |
| `packages/smithy-eventstream/tests/contracttest.nupp` | build | spec |
| `scripts/depcheck/rules/smithy-eventstream.txt` | build | spec |

- `packages/smithy-eventstream/nupp.lua` and `packages/smithy-eventstream/surface.json` are generated.
- `contracttest/framesKeepTheirFields` builds a frame and a header value and reads their fields, calling no stub.

## Symbols and signatures
The stubs give every signature; this section says what they can't.

- `Frame<T>`, `FrameProcessor<F>`, `FrameEncoder<F>`, `FrameDecoder<F>`, `EventEncoder<F>`, `EventDecoder<F>`, `EventEncoderFactory<F>` and `EventDecoderFactory<F>` (`smithy.schema`): Smithy-Java's `core` interfaces. `closingFrame` is a required member where Smithy-Java defaults it, since a cross-module override of an interface default whose body can't suspend is refused at the pin (NUPP2118), as `clienttest/interfaceDefaultProbe` checks. `identityFrameProcessor()` is Smithy-Java's `FrameProcessor.identity()`, and `withFrameProcessor(factory, processor)` is `EventEncoderFactory.withFrameProcessor` with the package-private `ProcessingEventEncoder` it returns.
- `EventStream<T>`, `EventStreamReader<T>` and `EventStreamWriter<T>` (`smithy.schema`): Smithy-Java's, as records; `EventStream.newWriter()` returns the stream, as Smithy-Java's does. `read()` returns nil at the end.
- `ProtocolEventStreamWriter<F>` and `ProtocolEventStreamReader<F>` (`smithy.schema`): Smithy-Java's, with `of`, `toDataStream`, `setEventEncoderFactory`, `setInitialEvent`, `addFrameProcessor` and `activate`, and `newReader` and `readInitialEvent`; `eventStream()` is this SDK's member for the events after the initial one, which Smithy-Java's reader returns by being the stream. `toDataStream` returns a `smithy.http` `StreamBody`, Smithy-Java's `DataStream`.
- `EventStreamingException` (`smithy.schema`): Smithy-Java's, a record with `errorCode` and `errorMessage`.
- `EventStreamSerializer` and `EventStreamDeserializer` (`smithy.schema`): this SDK's names for the serializer and deserializer that support event streams. `writeEventStream(serializer, schema, stream)` and `readEventStream(deserializer, schema)` are Smithy-Java's `ShapeSerializer.writeEventStream` and `ShapeDeserializer.readEventStream` as functions: a member on `ShapeSerializer` would name `EventStream`, which sits in a file that imports `ShapeSerializer`'s, and the default would be one no codec could override across modules (NUPP2118).
- `EventSigningScheme` and `eventSignerOf(scheme, identity, context, seedSignature)` (`smithy.schema`): this SDK's names for Smithy-Java's `AuthScheme.eventSigner`, the scheme's event signer or the identity processor, beside `FrameProcessor`, so the scheme and the identity are typed `any`. A default on `AuthScheme` would be refused for the same reason.
- `HeaderValue` and `AwsEventFrame` (`frame.nupp`): Smithy-Java's `AwsEventFrame` over the event stream library's `Message` and `HeaderValue`; a header's `type` names one of the format's ten wire types.
- `AwsFrameEncoder` and `AwsFrameDecoder` (`codec.nupp`): Smithy-Java's; `AwsFrameDecoder(frameProcessor)` applies the processor to each decoded frame, as Smithy-Java's constructor does.
- `AwsEventEncoderFactory` and `AwsEventDecoderFactory` with their `forInputStream` and `forOutputStream`, and `InitialEventType` (`events.nupp`): Smithy-Java's, with its parameters. The encoder factories take `emitEmptyPayload`, Smithy-Java's five-parameter overload, as one function since Nupp has no overloads; a caller passes false for the four-parameter form. The decoder factories take the `frameProcessor` their frame decoder applies. The shape encoder and decoder they make stay internal, as Smithy-Java keeps `AwsEventShapeEncoder` and `AwsEventShapeDecoder` package-private.
- `canReplay(transfer)`, `ChecksummedChunks` and `chunkedChecksumBody(chunks, algorithm, size)` (`smithy.http`): S3.1 and S3.2, this SDK's names. `canReplay` reads the attempt's `TransferState`.

## Contracts
### D1: Event stream values and binding
| Input | Expected |
| --- | --- |
| A writer that writes two events and closes | its reader reads the two, then nil |
| `closeWithError(failure)` after one event | the reader reads the event, then fails with the failure |
| `writeEventStream` on a serializer without the member | fails, `Cannot write event stream with this serializer` |
| `readEventStream` on a deserializer without the member | fails, `Cannot read event stream from this deserializer` |
| `eventSignerOf` on a scheme without `eventSigner` | the identity processor, which returns each frame unchanged and no closing frame |
| `withFrameProcessor` with two processors added in turn | each frame through the first, then the second, and each processor's closing frame after the encoder's |
| A `ProtocolEventStreamWriter` with an initial event, two written events and a processor, then `activate` | its `toDataStream` body carries the initial event's frame, then the two events' frames, each processed, then the closing frames |
| A `ProtocolEventStreamReader` over that body, initial event expected | `readInitialEvent` returns it, and `eventStream()` reads the two events |

### D2: The frame codec
| Input | Expected |
| --- | --- |
| A frame with one string header and a payload | bytes whose prelude, headers, payload and CRCs match the event stream format, and back to an equal frame |
| A frame with each of the ten header types | each decodes to its type and value |
| A message split into 1-byte reads | one frame, after the last byte |
| A prelude CRC off by one | fails, naming the prelude |
| A message CRC off by one | fails, naming the message |
| A total length over 16 MiB | fails, naming the length, before reading the payload |

### D3: The event mapping
| Input | Expected |
| --- | --- |
| An event of member `Records` with a JSON payload | `:message-type` `event`, `:event-type` `Records`, `:content-type` the codec's, the payload the codec's bytes, and back to the event |
| A modeled error of the stream's union | `:message-type` `exception`, `:exception-type` its member name |
| Any other failure | `:message-type` `error`, `:error-code` and `:error-message`, which the decoder reads as an `EventStreamingException` |
| The initial request of an input stream | `:event-type` `initial-request` |
| A frame with an `:event-type` the union lacks | fails with `Unsupported event type: <type>`, as Smithy-Java's `AwsEventShapeDecoder` |
| A frame with an `:exception-type` the union lacks | fails with `Unsupported exception type: <type>` |
| A frame with no `:message-type` header | fails with `expected headers to have ':message-type' header` |
| A frame whose `:message-type` is not `event`, `exception` or `error` | fails with `Unknown message type: <type>` |
| An event with no payload members, `emitEmptyPayload` false | no payload and no `:content-type`, as a REST protocol sends |
| The same, `emitEmptyPayload` true | the codec's bytes of the empty struct, `{}` for JSON, and its `:content-type`, as an RPC protocol sends |
| A decoder factory with a frame processor, and two frames | each decoded frame passes through the processor before the event decoder |

### D4: Replay
| Input | Expected |
| --- | --- |
| A byte body | replays |
| A stream body, no byte sent | replays |
| A stream body, bytes sent | no replay; the attempt's error is the call's |

### D5: Per-chunk checksums
| Input | Expected |
| --- | --- |
| A chunked response whose chunks all match | each chunk's bytes after its check |
| The second chunk's checksum wrong | the first chunk's bytes, then a `BodyError` and none of the second's |
| A chunk missing its checksum | a `BodyError` before any of its bytes |

## Lifecycle and failure
An event stream has one writer and one reader; `close` ends both, and `close` twice does nothing. A frame codec holds at most one partial frame. A failed frame fails the stream with `closeWithError`, and the body under it is closed once. A checksum body holds at most one chunk and closes its source once.

## Integration
- `smithy-nupp-rewrite-build-protocols-aws` writes and reads event streams through `writeEventStream` and `readEventStream`, binds them with `ProtocolEventStreamWriter` and `ProtocolEventStreamReader`, frames them with `AwsEventEncoderFactory` and `AwsEventDecoderFactory`, and signs them through `eventSignerOf`; `smithy.rpcv2` and `smithy.awsserver` use the same mapping.
- `smithy-nupp-rewrite-build-sigv4` gives `SigV4AuthScheme` an `eventSigner`.
- `smithy-nupp-rewrite-design-core-client`'s tasks retry an attempt only when `canReplay` says so, wrap a chunked streaming response in `chunkedChecksumBody`, and run `streamingtest/dataStreamRoundTrip` through a client call.

## Tests
- `contracttest/framesKeepTheirFields`: the frame's and the header value's fields, in `packages/smithy-eventstream/tests/contracttest.nupp`.
- `eventstreamtest/values`: D1, in `packages/smithy-eventstream/tests/eventstreamtest.nupp`.
- `frametest/frameCodec`: D2, with every split of a message into two reads, in `packages/smithy-eventstream/tests/frametest.nupp`.
- `frametest/eventMapping`: D3, through a JSON codec.
- `streamingtest/replay`: D4, in `packages/smithy-eventstream/tests/streamingtest.nupp`.
- `streamingtest/responseChecksumBeforeDelivery`: D5, and the `chunky-checksums.md § Testing: validation before delivery` cases of a chunked checksum on the pass list.
- Covers `SC3`: `smithy-nupp-rewrite-build-test-services`, `eventstreamtest/pipelineRoundTrip`, as Open items 1 says; the data stream part is `smithy-nupp-rewrite-client-plugins`, `streamingtest/dataStreamRoundTrip`, as Open items 2 says.
- Covers `SC7`: `smithy-nupp-rewrite-streaming-replay-checksums`, `streamingtest/responseChecksumBeforeDelivery`, for a chunked streaming body.
- Covers `C6`: `smithy-nupp-rewrite-client-plugins`, `streamingtest/dataStreamRoundTrip`.

## Oracles
The streaming SEP case row: `shared/chunky-checksums/chunky-checksums.md § Testing: validation before delivery` and `shared/streaming-operations.md § Tests` of the SEP repository at `7dcea731f5927d0bfa954cae8edc9744e20f0d82`, from a pass list. The references are Smithy-Java at `98f5aad`: `core/src/main/java/software/amazon/smithy/java/core/serde/event/` for the contracts and `aws/aws-event-streams/src/main/java/software/amazon/smithy/java/aws/events/` for the codec and the mapping.

## Commands
- `sh scripts/pkg.sh smithy-eventstream check` and `sh scripts/pkg.sh smithy-eventstream test`
- `sh scripts/pkg.sh smithy-schema check` and `sh scripts/pkg.sh smithy-http check`
- `sh scripts/depcheck/run.sh`

## Decisions implemented
- The event stream contracts live in `smithy.schema`, not `smithy.eventstream`: Smithy-Java's `core` holds them, `ShapeSerializer` names `EventStream`, and `AuthScheme.eventSigner` returns a `FrameProcessor`, so they must sit below `smithy.auth` at level 2. `smithy.eventstream` holds the AWS frame codec and event mapping, as Smithy-Java's `aws-event-streams` does, so every protocol shares one mapping.
- `writeEventStream`, `readEventStream` and the event signer are functions over optional interfaces where Smithy-Java has throwing defaults: a cross-module override of an interface default whose body can't suspend is refused at the pin (NUPP2118), which `clienttest/interfaceDefaultProbe` checks, and a member on `ShapeSerializer` would make its file and the event stream file import each other.

## Task order
The contracts, the frame codec and mapping, and the stream rules change different files and land side by side in one phase.

## Breaking changes from previous version
None. `EventStreamUnsupported` stays until a protocol carries event streams.

## Open items
1. A generated client's event stream call through the one pipeline, `eventstreamtest/pipelineRoundTrip`: `smithy-nupp-rewrite-build-test-services`.
2. The plugin wrapping a chunked streaming response, and `streamingtest/dataStreamRoundTrip` through a client call with the `streaming-operations.md § Tests` cases: `smithy-nupp-rewrite-client-plugins`.
3. The attempt loop applying `canReplay`: `smithy-nupp-rewrite-client-attempt-loop`.

<!-- task-graph -->
```mermaid
graph TD
  subgraph phase_smithy_nupp_rewrite_streaming_level_3["smithy-nupp-rewrite-streaming-level-3 Build the event stream contracts, the frame codec and mapping, and the stream rules"]
    smithy_nupp_rewrite_streaming_contracts["smithy-nupp-rewrite-streaming-contracts Build the event stream values, their binding to a body, the frame processors and the event signer"]
    smithy_nupp_rewrite_streaming_frames["smithy-nupp-rewrite-streaming-frames Build the AWS event stream frame codec and event mapping"]
    smithy_nupp_rewrite_streaming_replay_checksums["smithy-nupp-rewrite-streaming-replay-checksums Build body replay and the per-chunk response checksums"]
  end
  spec_smithy_nupp_rewrite_design_core_schema[["spec smithy-nupp-rewrite-design-core-schema"]]
  spec_smithy_nupp_rewrite_design_http[["spec smithy-nupp-rewrite-design-http"]]
  spec_smithy_nupp_rewrite_design_core_schema --> smithy_nupp_rewrite_streaming_contracts
  spec_smithy_nupp_rewrite_design_http --> smithy_nupp_rewrite_streaming_frames
  spec_smithy_nupp_rewrite_design_http --> smithy_nupp_rewrite_streaming_replay_checksums
```
<!-- /task-graph -->

## Tasks
- [ ] `smithy-nupp-rewrite-streaming-level-3` Build the event stream contracts, the frame codec and mapping, and the stream rules (**PARALLEL**) (**PHASE**)
  - [ ] `smithy-nupp-rewrite-streaming-contracts` Build the event stream values, their binding to a body, the frame processors and the event signer
    - Depends on spec: `smithy-nupp-rewrite-design-core-schema`
    - Implements: S1.1, S1.2, S1.3, S1.4, S1.5, §D1
    - Replaces every stub body in `packages/smithy-schema/src/smithy/schema/eventstream.nupp`, keeping each stub signature.
    - Uses: `smithy.schema`, `smithy.http`
    - Adds `packages/smithy-eventstream/tests/eventstreamtest.nupp`.
    - `eventstreamtest/values` proves D1 with a test frame type and a recording frame encoder; the pre-ready checks pass.
    - Rollback: revert the PR; the stubs stay and still build.
  - [ ] `smithy-nupp-rewrite-streaming-frames` Build the AWS event stream frame codec and event mapping
    - Depends on spec: `smithy-nupp-rewrite-design-http`
    - Implements: S2.1, S2.2, S2.3, §D2, §D3
    - Replaces every stub body in `packages/smithy-eventstream/src/smithy/eventstream/frame.nupp`, `packages/smithy-eventstream/src/smithy/eventstream/codec.nupp` and `packages/smithy-eventstream/src/smithy/eventstream/events.nupp`, keeping each stub signature.
    - Uses: `smithy.eventstream`, `smithy.schema`, `smithy.http`, `JsonCodec` in `packages/smithy-codec/src/smithy/codec/json.nupp`
    - Adds `packages/smithy-eventstream/tests/frametest.nupp`.
    - `frametest/frameCodec` and `frametest/eventMapping` prove D2 and D3; the pre-ready checks pass.
    - Rollback: revert the PR; the stubs stay and still build.
  - [ ] `smithy-nupp-rewrite-streaming-replay-checksums` Build body replay and the per-chunk response checksums
    - Depends on spec: `smithy-nupp-rewrite-design-http`
    - Implements: S3.1, S3.2, §D4, §D5
    - Replaces every stub body in `packages/smithy-http/src/smithy/http/streaming.nupp`, keeping each stub signature.
    - Uses: `smithy.http`
    - Adds `packages/smithy-eventstream/tests/streamingtest.nupp` and `packages/smithy-conformance/passlists/streaming.txt`.
    - `streamingtest/replay` and `streamingtest/responseChecksumBeforeDelivery` prove D4 and D5 on the stream bodies alone, and the chunked checksum cases join the pass list; the pre-ready checks pass.
    - Rollback: revert the PR; the stubs stay and still build.
