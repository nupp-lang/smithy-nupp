# Smithy Nupp rewrite: streaming design

Event streams, the AWS event stream frame codec, data stream replay and the validation of a streaming response checksum before delivery. The event stream contracts sit in `smithy.schema` beside the serde interfaces, as Smithy-Java's `core` holds them; the frame codec is `smithy.eventstream`. It answers AR7.1 of `smithy-nupp-rewrite-architecture`.

## Requirements
### Requirement S1: Event streams
1. An event stream SHALL be one value a protocol writes events to and reads events from, with a reader, a writer, a close and a close with an error, as Smithy-Java's `EventStream` (AR7.1).
2. A serializer and a deserializer that support event streams SHALL write and read one through `writeEventStream` and `readEventStream`, and one that doesn't SHALL fail naming the operation it can't do (AR7.1).
3. An event encoder SHALL turn each event and each failure into a frame, a frame encoder each frame into bytes, and the decoders back, with each frame passing through the frame processors in order (AR7.1).
4. An auth scheme MAY sign each frame through its event signer, seeded by the request's signature; a scheme with none SHALL pass frames unchanged, as Smithy-Java's `AuthScheme.eventSigner` defaults to `FrameProcessor.identity()` (AR7.1).
### Requirement S2: The AWS frame codec
1. The frame codec SHALL encode and decode the `application/vnd.amazon.eventstream` message: the prelude of total length, headers length and prelude CRC32, the typed headers, the payload and the message CRC32 (AR7.1).
2. A frame whose length, header or CRC is wrong SHALL fail with a `BodyError` naming the part, and decoding SHALL take a frame split over any number of reads (AR7.1).
### Requirement S3: Data streams
1. An attempt SHALL resend a request body only when it is replayable or the transfer state shows no byte of it was sent; otherwise the call fails with the attempt's error and no retry (AR7.1).
2. A streaming response whose chunks carry checksums SHALL validate each chunk before any of its bytes reach the caller, holding at most one chunk (AR7.1, SC7).
3. A streaming response with only a whole-body checksum SHALL validate as it is read and fail the read that reaches the end on a mismatch, as Open items 1 says (AR7.1).

## Scope
This design owns the `streaming-event-streams-checksums` area of the architecture's `## Major component contracts` but its flexible checksum and `aws-chunked` part, which `smithy-nupp-rewrite-design-http` owns; the `Event streams` row of `## Components`; the streaming SEP case row of `## Quality gates`; the unbounded part of `SC7` and the streaming part of `SC3` and `C6`. Its package is `smithy.eventstream` at level 3, shared, which imports `smithy.codec`, `smithy.http` and `smithy.schema`. It adds the event stream contracts and the event signer to `smithy.schema`, and the replay and stream checksum rules to `smithy.http`, each in a new file, so no task of `smithy-nupp-rewrite-design-core-schema` or `smithy-nupp-rewrite-design-http` shares a file with it.

It audits `packages/smithy-http/src/smithy/http/eventstream.nupp`, whose `EventStreamUnsupported` is the first milestone's refusal of event streams. It stays until a protocol carries event streams, and `smithy-nupp-rewrite-build-protocols-aws` retires it.

Out of scope: HTTP/2, which no transport speaks at the pin, so an event stream runs over HTTP/1.1 chunked bodies, as the architecture's `## Transport` says.

Not designed here: the event stream members of each protocol, the initial request and response and the modeled event errors, which `smithy-nupp-rewrite-build-protocols-aws` builds over these contracts; the SigV4 event signer, which `smithy-nupp-rewrite-build-sigv4` builds as the scheme's `eventSigner`; a generated client's event stream call, `eventstreamtest/pipelineRoundTrip`, which `smithy-nupp-rewrite-build-test-services` runs, as Open items 2 says; the attempt loop that applies S3.1, which `smithy-nupp-rewrite-design-core-client` builds, as Open items 3 says.

## Files
These changes land in this PR:
- `packages/smithy-schema/src/smithy/schema/eventstream.nupp` holds the event stream contracts and the event signer, and `packages/smithy-schema/src/smithy/schema/init.nupp` exports them, with `packages/smithy-schema/surface.json`.
- `packages/smithy-http/src/smithy/http/streaming.nupp` holds the replay and stream checksum rules, and `packages/smithy-http/src/smithy/http/init.nupp` exports them, with `packages/smithy-http/surface.json`.
- `scripts/bootstrap.sh`, `scripts/check-all.sh` and `scripts/test-bootstrap.sh` add `smithy-eventstream` after `smithy-codec`.

| Path | Holds | Lands with |
| --- | --- | --- |
| `packages/smithy-schema/src/smithy/schema/eventstream.nupp` | stub | spec |
| `packages/smithy-http/src/smithy/http/streaming.nupp` | stub | spec |
| `packages/smithy-eventstream/src/smithy/eventstream/frame.nupp` | stub | spec |
| `packages/smithy-eventstream/src/smithy/eventstream/codec.nupp` | stub | spec |
| `packages/smithy-eventstream/src/smithy/eventstream/init.nupp` | build | spec |
| `packages/smithy-eventstream/tests/contracttest.nupp` | build | spec |
| `scripts/depcheck/rules/smithy-eventstream.txt` | build | spec |

- `packages/smithy-eventstream/nupp.lua` and `packages/smithy-eventstream/surface.json` are generated.
- `contracttest` checks the header type codes and the frame's fields without calling a stub.

## Symbols and signatures
The stubs give every signature; this section says what they can't.

- `Frame<T>`, `FrameProcessor<F>`, `FrameEncoder<F>`, `FrameDecoder<F>`, `EventEncoder<F>` and `EventDecoder<F>` (`smithy.schema`): Smithy-Java's `core` interfaces. `closingFrame` is a required member, not a default, since a cross-module override of an interface default doesn't compile at the pin; `identityFrameProcessor()` is Smithy-Java's `FrameProcessor.identity()`.
- `EventStream<T>`, `EventStreamReader<T>` and `EventStreamWriter<T>` (`smithy.schema`): Smithy-Java's, as records; `newEventStreamWriter()` is Smithy-Java's `EventStream.newWriter()`. `read()` returns nil at the end.
- `EventStreamingException` (`smithy.schema`): Smithy-Java's, a record with `message` and `cause`.
- `EventStreamSerializer` and `EventStreamDeserializer` (`smithy.schema`): this SDK's names for the serializer and deserializer that support event streams. `writeEventStream(serializer, schema, stream)` and `readEventStream(deserializer, schema)` are Smithy-Java's `ShapeSerializer.writeEventStream` and `ShapeDeserializer.readEventStream`: they call the member when the value has it, and fail as Smithy-Java's defaults do when it doesn't.
- `EventSigningScheme` and `eventSignerOf(scheme, identity, context, seedSignature)` (`smithy.schema`): this SDK's names for Smithy-Java's `AuthScheme.eventSigner`, the scheme's event signer or the identity processor. They sit beside `FrameProcessor`, below `smithy.auth`, so the scheme and the identity are typed `any`.
- `HeaderValue` and `AwsEventFrame` (`frame.nupp`): Smithy-Java's `AwsEventFrame` over the event stream library's `Message` and `HeaderValue`; `HEADER_TYPES` names the ten wire types.
- `AwsFrameEncoder` and `AwsFrameDecoder` (`codec.nupp`): Smithy-Java's.
- `canReplay(transfer)`, `ChecksummedChunks`, `chunkedChecksumBody(chunks, algorithm, size)` and `streamChecksumBody(body, algorithm, expected)` (`smithy.http`): S3.1, S3.2 and S3.3, this SDK's names. `canReplay` reads the attempt's `TransferState`.

## Contracts
### D1: Event stream values
| Input | Expected |
| --- | --- |
| A writer that writes two events and closes | its reader reads the two, then nil |
| `closeWithError(failure)` after one event | the reader reads the event, then fails with the failure |
| `writeEventStream` on a serializer without the member | fails, `Cannot write event stream with this serializer` |
| `readEventStream` on a deserializer without the member | fails, `Cannot read event stream from this deserializer` |
| `eventSignerOf` on a scheme without `eventSigner` | the identity processor, which returns each frame unchanged and no closing frame |

### D2: The frame codec
| Input | Expected |
| --- | --- |
| A frame with one string header and a payload | bytes whose prelude, headers, payload and CRCs match the event stream format, and back to an equal frame |
| A frame with each of the ten header types | each decodes to its type and value |
| A message split into 1-byte reads | one frame, after the last byte |
| A prelude CRC off by one | fails, naming the prelude |
| A message CRC off by one | fails, naming the message |
| A total length over 16 MiB | fails, naming the length, before reading the payload |

### D3: Replay
| Input | Expected |
| --- | --- |
| A byte body | replays |
| A stream body, no byte sent | replays |
| A stream body, bytes sent | no replay; the attempt's error is the call's |

### D4: Stream checksums
| Input | Expected |
| --- | --- |
| A chunked response whose chunks all match | each chunk's bytes after its check |
| The second chunk's checksum wrong | the first chunk's bytes, then a `BodyError` and none of the second's |
| A whole-body checksum that matches | every byte, then the end |
| A whole-body checksum that doesn't | every byte, then a `BodyError` on the read that reaches the end |

## Lifecycle and failure
An event stream has one writer and one reader; `close` ends both, and `close` twice does nothing. A frame codec holds at most one partial frame. A failed frame fails the stream with `closeWithError`, and the body under it is closed once. A checksum body holds at most one chunk and closes its source once.

## Integration
- `smithy-nupp-rewrite-build-protocols-aws` writes and reads event streams through `writeEventStream` and `readEventStream`, frames them with `AwsFrameEncoder` and `AwsFrameDecoder`, and signs them through `eventSignerOf`.
- `smithy-nupp-rewrite-build-sigv4` gives `SigV4AuthScheme` an `eventSigner`.
- `smithy-nupp-rewrite-design-core-client` retries an attempt only when `canReplay` says so, and wraps a streaming response in `chunkedChecksumBody` or `streamChecksumBody` when its response checksum policy returns it unvalidated.

## Tests
- `contracttest/headerTypesAndFrames`: the header type codes and the frame's fields, in `packages/smithy-eventstream/tests/contracttest.nupp`.
- `eventstreamtest/values`: D1, in `packages/smithy-eventstream/tests/eventstreamtest.nupp`.
- `frametest/frameCodec`: D2, with every split of a message into two reads, in `packages/smithy-eventstream/tests/frametest.nupp`.
- `streamingtest/replay`: D3, in `packages/smithy-eventstream/tests/streamingtest.nupp`.
- `streamingtest/responseChecksumBeforeDelivery`: D4, and the `chunky-checksums.md § Testing: validation before delivery` cases on the pass list.
- `streamingtest/dataStreamRoundTrip`: a stream body sent and a stream response read through a client call on a recording transport, and the `streaming-operations.md § Tests` cases on the pass list.
- Covers `SC3`: `smithy-nupp-rewrite-build-test-services`, `eventstreamtest/pipelineRoundTrip`, as Open items 2 says; the data stream part is `smithy-nupp-rewrite-streaming-replay-checksums`, `streamingtest/dataStreamRoundTrip`.
- Covers `SC7`: `smithy-nupp-rewrite-streaming-replay-checksums`, `streamingtest/responseChecksumBeforeDelivery`, for a streaming body.
- Covers `C6`: `smithy-nupp-rewrite-streaming-replay-checksums`, `streamingtest/dataStreamRoundTrip`.

## Oracles
The streaming SEP case row: `shared/chunky-checksums/chunky-checksums.md § Testing: validation before delivery` and `shared/streaming-operations.md § Tests` of the SEP repository at `7dcea731f5927d0bfa954cae8edc9744e20f0d82`, from a pass list. The frame codec's reference is Smithy-Java at `98f5aad`: `aws/aws-event-streams/src/main/java/software/amazon/smithy/java/aws/events/`, and `core/src/main/java/software/amazon/smithy/java/core/serde/event/` for the contracts.

## Commands
- `sh scripts/pkg.sh smithy-eventstream check` and `sh scripts/pkg.sh smithy-eventstream test`
- `sh scripts/pkg.sh smithy-schema check`, `sh scripts/pkg.sh smithy-auth check` and `sh scripts/pkg.sh smithy-http check`
- `sh scripts/depcheck/run.sh`

## Decisions implemented
- The event stream contracts live in `smithy.schema`, not `smithy.eventstream`: Smithy-Java's `core` holds them, `ShapeSerializer` names `EventStream`, and `AuthScheme.eventSigner` returns a `FrameProcessor`, so they must sit below `smithy.auth` at level 2; the event signer sits with them, so this design changes no file of `smithy.auth`. `smithy.eventstream` holds the AWS frame codec, as Smithy-Java's `aws-event-streams` does.
- `writeEventStream` and `readEventStream` are functions over an optional interface, not members of `ShapeSerializer` and `ShapeDeserializer`: Smithy-Java's are defaults that throw, and a cross-module override of an interface default doesn't compile at the pin, so a member would make every landed serializer implement it. The event signer is an optional interface for the same reason.
- A whole-body checksum on a stream validates at the end rather than before delivery, since the architecture forbids buffering an unbounded body; the conflict with `SC7`'s before-delivery rule is Open items 1's.

## Task order
The contracts, the frame codec and the stream rules change different files and land side by side in one phase.

## Breaking changes from previous version
None. `EventStreamUnsupported` stays until a protocol carries event streams.

## Open items
1. Validating a whole-body response checksum of an unbounded stream at its end, after its bytes reach the caller, as the `streaming-event-streams-checksums` contract's ban on buffering an unbounded body forces, until the owner decides whether such a body spools to a temporary file instead: `smithy-nupp-rewrite-streaming-replay-checksums`.
2. A generated client's event stream call through the one pipeline, `eventstreamtest/pipelineRoundTrip`: `smithy-nupp-rewrite-build-test-services`.
3. The attempt loop applying `canReplay`: `smithy-nupp-rewrite-design-core-client`.

<!-- task-graph -->
```mermaid
graph TD
  subgraph phase_smithy_nupp_rewrite_streaming_level_3["smithy-nupp-rewrite-streaming-level-3 Build the event stream contracts, the frame codec and the stream rules"]
    smithy_nupp_rewrite_streaming_contracts["smithy-nupp-rewrite-streaming-contracts Build the event stream values and the event signer"]
    smithy_nupp_rewrite_streaming_frames["smithy-nupp-rewrite-streaming-frames Build the AWS event stream frame codec"]
    smithy_nupp_rewrite_streaming_replay_checksums["smithy-nupp-rewrite-streaming-replay-checksums Build body replay and the streaming response checksums"]
  end
  spec_smithy_nupp_rewrite_design_core_schema[["spec smithy-nupp-rewrite-design-core-schema"]]
  spec_smithy_nupp_rewrite_design_http[["spec smithy-nupp-rewrite-design-http"]]
  spec_smithy_nupp_rewrite_design_core_schema --> smithy_nupp_rewrite_streaming_contracts
  spec_smithy_nupp_rewrite_design_http --> smithy_nupp_rewrite_streaming_frames
  spec_smithy_nupp_rewrite_design_http --> smithy_nupp_rewrite_streaming_replay_checksums
```
<!-- /task-graph -->

## Tasks
- [ ] `smithy-nupp-rewrite-streaming-level-3` Build the event stream contracts, the frame codec and the stream rules (**PARALLEL**) (**PHASE**)
  - [ ] `smithy-nupp-rewrite-streaming-contracts` Build the event stream values and the event signer
    - Depends on spec: `smithy-nupp-rewrite-design-core-schema`
    - Implements: S1.1, S1.2, S1.3, S1.4, §D1
    - Replaces every stub body in `packages/smithy-schema/src/smithy/schema/eventstream.nupp`, keeping each stub signature.
    - Uses: `smithy.schema`
    - Adds `packages/smithy-eventstream/tests/eventstreamtest.nupp`.
    - `eventstreamtest/values` proves D1; the pre-ready checks pass.
    - Rollback: revert the PR; the stubs stay and still build.
  - [ ] `smithy-nupp-rewrite-streaming-frames` Build the AWS event stream frame codec
    - Depends on spec: `smithy-nupp-rewrite-design-http`
    - Implements: S2.1, S2.2, §D2
    - Replaces every stub body in `packages/smithy-eventstream/src/smithy/eventstream/frame.nupp` and `packages/smithy-eventstream/src/smithy/eventstream/codec.nupp`, keeping each stub signature.
    - Uses: `smithy.eventstream`, `smithy.schema`, `smithy.http`
    - Adds `packages/smithy-eventstream/tests/frametest.nupp`.
    - `frametest/frameCodec` proves D2; the pre-ready checks pass.
    - Rollback: revert the PR; the stubs stay and still build.
  - [ ] `smithy-nupp-rewrite-streaming-replay-checksums` Build body replay and the streaming response checksums
    - Depends on spec: `smithy-nupp-rewrite-design-http`
    - Implements: S3.1, S3.2, S3.3, §D3, §D4
    - Replaces every stub body in `packages/smithy-http/src/smithy/http/streaming.nupp`, keeping each stub signature.
    - Uses: `smithy.http`, `smithy.schema`
    - Adds `packages/smithy-eventstream/tests/streamingtest.nupp` and `packages/smithy-conformance/passlists/streaming.txt`.
    - `streamingtest/replay`, `streamingtest/responseChecksumBeforeDelivery` and `streamingtest/dataStreamRoundTrip` prove D3 and D4, and the streaming SEP cases join the pass list; the pre-ready checks pass.
    - Rollback: revert the PR; the stubs stay and still build.
