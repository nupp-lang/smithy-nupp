# Design: Smithy Nupp bounded slice implementation plan (revision r2): Build smithy.http messages, bodies, checksums, and the in-memory transport

## References

- Architecture: `architecture/target-architecture-r2/architecture.json` (`3edab5c742f2ad9409231b1a352a06dad64a9a9a558da76df112a28e598a07b8`)
- Design: `design/design-transport-r2/design.json` (`aafd573401a3b49821be8435b9a0b64ccd0434ab96fa2eaa0f83698e02ef0ee8`)

## Validation lanes

- None

## Planned commit sequence

- 6. Build smithy.http messages, bodies, checksums, and the in-memory transport: `t06b-http-primitives`

## Task details

### T1. t06b-http-primitives

Build smithy.http messages, bodies, checksums, and the in-memory transport

- Repository: `smithy-nupp`
- Designs: `design-transport-r2`

#### Instructions

- Implement Headers with validated names and values and ordered repeated values, HttpBody, ByteBody (replayable), StreamBody (single use), EmptyBody, HttpRequest, HttpRequestBuilder, HttpResponse, and ResponseDisposal closing exactly once.
- Define HttpTransport, TransportOptions, ProxySettings, TransportErrorKind, and TransportError here so smithy.http never imports smithy.transport.
- Implement ChecksumAlgorithm, ChecksumStream, and RequestChecksumPolicy failing closed on mismatch, EventStreamUnsupported as a named error, and InMemoryTransport with ScriptedExchange for the pipeline tests.

#### Rollback

- Revert this task's commit; packages/smithy-http is removed.
- Re-run sh scripts/bootstrap.sh --verify and the previous task's commands to confirm the tree is back at the prior green state.

#### Files

- `packages/smithy-http/src/smithy/http/init.nupp` (create): Public module of smithy.http. It re-exports the message, body, transfer, transport-contract, checksum, and event-stream exclusion types, so other packages import smithy.http and never a file below it.
- `packages/smithy-http/src/smithy/http/headers.nupp` (create): Ordered, case-insensitive, multi-value header map with token and value validation and sensitive-name redaction.
- `packages/smithy-http/src/smithy/http/body.nupp` (create): Body kinds with explicit replayability, exact length, single-reader rule, and exactly-once close.
- `packages/smithy-http/src/smithy/http/request.nupp` (create): Immutable request value and the one mutable builder used by binding wrappers and signers.
- `packages/smithy-http/src/smithy/http/response.nupp` (create): Response value whose body is an affine owner, and the disposal rule for every path.
- `packages/smithy-http/src/smithy/http/transfer.nupp` (create): The transfer-state record that tells retry whether a body was sent and can be replayed.
- `packages/smithy-http/src/smithy/http/transport.nupp` (create): The HttpTransport contract with its options and error types. They live in smithy.http so the contract has no dependency on smithy.transport, which re-exports them.
- `packages/smithy-http/src/smithy/http/checksum.nupp` (create): Request and response checksums over bytes.checksum and bytes.digest, applied as headers for operations that require them.
- `packages/smithy-http/src/smithy/http/eventstream.nupp` (create): The named error for the event-stream exclusion of the first milestone.
- `packages/smithy-http/src/smithy/http/testing/memory.nupp` (create): Scripted in-memory HttpTransport used by pipeline, protocol, and conformance tests in place of the network.
- `packages/smithy-http/tests/headerstest.nupp` (create): Header validation, case, repetition, and redaction tests for smithy.http.
- `packages/smithy-http/tests/bodytest.nupp` (create): Body replayability, single-reader, and close tests for smithy.http.
- `packages/smithy-http/tests/checksumtest.nupp` (create): Checksum vector and comparison tests for smithy.http.
- `packages/smithy-http/tests/memorytest.nupp` (create): Tests of the scripted in-memory transport.

#### Tests

- `packages/smithy-http/tests/headerstest.nupp::rejectsInvalidNamesAndValues`
- `packages/smithy-http/tests/headerstest.nupp::keepsRepeatedValuesInOrder`
- `packages/smithy-http/tests/headerstest.nupp::redactsSensitiveHeaders`
- `packages/smithy-http/tests/bodytest.nupp::byteBodyIsReplayable`
- `packages/smithy-http/tests/bodytest.nupp::streamBodyIsSingleUse`
- `packages/smithy-http/tests/bodytest.nupp::closeIsExactlyOnce`
- `packages/smithy-http/tests/checksumtest.nupp::matchesKnownVectors`
- `packages/smithy-http/tests/checksumtest.nupp::mismatchAndLengthFailClosed`
- `packages/smithy-http/tests/checksumtest.nupp::streamBodyRejectsRequestChecksum`
- `packages/smithy-http/tests/memorytest.nupp::returnsScriptInOrderAndRecordsRequests`
- `packages/smithy-http/tests/memorytest.nupp::tracksLiveResponses`

#### Commands

- `["sh", "scripts/pkg.sh", "smithy-http", "check"]`
- `["sh", "scripts/pkg.sh", "smithy-http", "test"]`
