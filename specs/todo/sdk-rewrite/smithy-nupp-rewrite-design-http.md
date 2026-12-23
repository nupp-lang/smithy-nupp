# Smithy Nupp rewrite: HTTP design

HTTP messages, bodies, flexible checksums with `aws-chunked` framing, request compression and the transport contract in `smithy.http`, and the native transport over `nupp.io.http` in `smithy.transport`. It answers AR7.2 and AR12.2 of `smithy-nupp-rewrite-architecture`.

## Requirements
### Requirement H1: Messages and bodies
1. HTTP requests, responses and `HttpHeaders` SHALL be immutable, with every change returning a new value, and each `HttpBody` SHALL state its length, or that its length is unknown, and its replayability, and close exactly once (AR12.2).
### Requirement H2: Native transport
1. `NuppHttpClientTransport` SHALL send one attempt through `nupp.io.http` and return a response for every HTTP status, never retrying and never following a redirect (AR12.2).
2. The transport SHALL bound in-flight requests in total and per origin, report each failure as a `TransportError` with its transfer stage, and release its capacity when a response is disposed, a call is cancelled or the transport closes (AR12.2).
3. Each `TransportOptions` field SHALL map onto the standard library client or fail construction with the field's name, which `transporttest/optionsProbe` proves in CI (AR12.2).
### Requirement H3: Flexible checksums
1. A request checksum SHALL go in a header for a byte body and in an `aws-chunked` trailer for a stream body, and a checksum the caller already set SHALL be sent unchanged (AR7.2).
2. A response checksum SHALL be validated before any body byte reaches the caller for a bounded body, a byte body or a stream body of known length at most `limitBytes`, and a mismatch, a short read, a read failure or a cancel SHALL fail with its `BodyError` and deliver nothing (AR7.2). An unbounded or longer stream body is `smithy-nupp-rewrite-design-streaming`'s, as Open items 2 says.
### Requirement H4: Request compression
1. A request body SHALL be compressed with the first supported encoding of the `requestCompression` trait when compression is enabled and the body is a stream of unknown length or reaches the minimum size (AR7.2).

## Scope
This design owns the `http-message-primitives` and `http-transport` areas, and the flexible checksums with `aws-chunked` that `streaming-event-streams-checksums` gives it, in the architecture's `## Major component contracts`. Its packages are `smithy.http` at level 0, which imports no rewrite package, and `smithy.transport` at level 1, which imports `smithy.http`. Its reference mappings are Smithy-Java's `HttpRequest`, `HttpResponse`, `HttpHeaders`, `JavaHttpClientTransport`, `AwsChunkedDataStream`, `CompressionAlgorithm`, `Gzip` and `RequestCompressionPlugin` at `98f5aad358f67ed73173e9eea55206c473e23e0a`. Smithy-Java has no flexible checksum plugin and no response checksum validation at that commit: `git grep x-amz-checksum -- '*.java' ':!*Test*'` finds only the `HeaderName` constants (`http/http-api/.../HeaderName.java:93-97`), `AwsChunkedDataStream` and the request-side, package-private `S3ExpressChecksumInterceptor`; `HttpChecksumPlugin` adds only `Content-MD5`. So the checksum policies take their names from the landed `RequestChecksumPolicy` and their rules from SEP7, and the architecture's D14 records the response rule and D15 the stream framing.

Out of scope: HTTP/2 framing and event streams, which `smithy.http`'s `EventStreamUnsupported` keeps refusing; a custom HTTP engine, which the architecture's `## Transport` rejects; retries, which the transport never does; a whole-body response checksum on an unbounded body, which conflicts between H3.2 and `SC7`'s before-delivery rule and the contract against buffering an unbounded body and waits on the owner in the architecture's `## Open decisions`, so until then it is not validated, as Smithy-Java does today.

Not designed here: reading the `httpChecksum` and `requestCompression` traits and the client settings that switch the policies, and running the checksum and compression SEP cases through a client call, which `smithy-nupp-rewrite-design-core-client` designs; data streams, event streams and validating a chunked streaming response checksum per chunk before delivery, which `smithy-nupp-rewrite-design-streaming` designs.

## Files
Packages: `smithy.http` at `packages/smithy-http/` and `smithy.transport` at `packages/smithy-transport/`. The landed files keep their code, with these changes in this PR: `Headers` is renamed `HttpHeaders`, and its `get`, `all` and a new `hasHeader` are Smithy-Java's `firstValue`, `allValues` and `hasHeader`, in every package that uses them; `StreamBody` takes a nil length for an unknown one, and every body kind gains `hasKnownLength`, as Smithy-Java's `DataStream`.

| Path | Holds | Lands with |
| --- | --- | --- |
| `packages/smithy-http/src/smithy/http/awschunked.nupp` | stub | spec |
| `packages/smithy-http/src/smithy/http/checksum.nupp` | stub | spec |
| `packages/smithy-http/src/smithy/http/compression.nupp` | stub | spec |
| `packages/smithy-transport/src/smithy/transport/init.nupp` | stub | spec |
| `packages/smithy-transport/tests/reexporttest.nupp` | build | spec |
| `scripts/depcheck/rules/smithy-http.txt` | build | spec |
| `scripts/depcheck/rules/smithy-transport.txt` | build | spec |

- `packages/smithy-http/src/smithy/http/init.nupp` exports `ResponseChecksumPolicy`, `awsChunked`, `CompressionAlgorithm`, `Gzip` and `RequestCompressionPolicy` beside the landed exports. `BodyError` gains the `ChecksumMismatch`, `UnknownLength`, `ReadFailed` and `Cancelled` kinds and an optional `cause`, the failing reader's error text, and `ChecksumAlgorithm` gains `sha1`. The framed-length helper is the builder's, private to `awschunked.nupp`. `smithy-nupp-rewrite-http-aws-chunked` moves `ChecksumAlgorithm`, `headerName` and `ChecksumStream` into a new `packages/smithy-http/src/smithy/http/checksumstream.nupp`, which `checksum.nupp` re-exports unchanged, so `awschunked.nupp` uses `ChecksumStream` and `checksum.nupp` calls `awsChunked` with no require cycle between them.
- `packages/smithy-transport/tests/reexporttest.nupp` checks the re-exports without calling a stub, so the package's test step runs before its transport lands.
- `packages/smithy-transport/surface.json` records the new package's exports, and the other `surface.json` files record the renames.

## Symbols and signatures
The stubs give every signature; this section says what they can't.

- `HttpRequest`, `HttpRequestBuilder`, `HttpResponse`, `HttpHeaders`, `HttpBody` with `ByteBody`, `StreamBody` and `EmptyBody`, `BodyError`, `TransferState`, `HttpTransport`, `TransportOptions`, `ProxySettings`, `TransportError` and `ChecksumStream` are landed and keep their behavior, except the changes `## Files` lists and the running digest `ChecksumStream` gains in `smithy-nupp-rewrite-http-aws-chunked`. `HttpHeaders` matches names without case and keeps repeated values in the order they were added.
- `StreamBody` (`body.nupp`): `length()` is the exact length or `-1`, and `hasKnownLength()` says which, as Smithy-Java's `DataStream.contentLength` and `hasKnownLength`. Only a compressed stream has an unknown length today.
- `awsChunked` (`awschunked.nupp`): the framing Smithy-Java's `AwsChunkedDataStream` writes, byte for byte for a byte body: one chunk, its size in lowercase hex, and the first chunk written even when empty, so an empty body is `0\r\n\r\n0\r\nx-amz-checksum-crc32:AAAAAA==\r\n\r\n` (`AwsChunkedDataStreamTest.java:150`). It also frames a stream body of known length in chunks, as it is read, with any algorithm, which Smithy-Java lacks (architecture D15). It needs the decoded length, so a stream of unknown length is refused, as SEP5 requires where a length is required.
- `ChecksumStream` (`checksumstream.nupp`, re-exported by `checksum.nupp`): today it keeps every chunk for `sha1` and `sha256` and digests them at `finish`; `smithy-nupp-rewrite-http-aws-chunked` replaces that with a running digest, so every algorithm hashes in bounded memory.
- `RequestChecksumPolicy` (`checksum.nupp`): landed for byte bodies; `apply`'s contract adds the stream path through `awsChunked` and the caller-set header, which `smithy-nupp-rewrite-http-aws-chunked` builds. A stream of unknown length, such as a compressed one, is sent unchanged with no checksum, as Smithy-Java's `S3ExpressChecksumInterceptor` lets a streaming body fall through.
- `ResponseChecksumPolicy` (`checksum.nupp`): `select` picks the one algorithm, fastest first as SEP7 says, and `validate` returns the algorithm that validated, so the caller can expose it. `validate` checks only a bounded body, in memory, before it returns it, so no byte reaches the caller first, as H3.2 and `SC7` require; an unbounded or longer stream comes back unvalidated with no algorithm, as the architecture's D14 records: a chunked one is validated per chunk by `smithy-nupp-rewrite-design-streaming`, and until the owner decides the architecture's `## Open decisions` entry, a whole-body checksum on an unbounded body is not validated, as Smithy-Java does today.
- `CompressionAlgorithm`, `Gzip` and `RequestCompressionPolicy` (`compression.nupp`): Smithy-Java's `CompressionAlgorithm` and `Gzip`, and the rules of its `RequestCompressionPlugin`. As in `Gzip.java:22-34`, a stream of unknown length is compressed as it is read and stays of unknown length, and any other body, a known-length stream included, is read whole and compressed into a byte body of known length. A stream of unknown length is always compressed, a body of known length when it has at least `minCompressionSizeBytes` bytes, and `content-length` follows the compressed body. `RequestCompressionPolicy` is public, where Smithy-Java's interceptor is internal, because `smithy.client`'s plugin calls it across packages; the architecture's `## One-way doors` lists it.
- `NuppHttpClientTransport` (`smithy/transport/init.nupp`): the counterpart of `JavaHttpClientTransport`, named for the `nupp.io.http` client it wraps. A body of unknown length goes to the standard library's reader body with no length, which sends chunked transfer encoding on HTTP/1.1; any other body is sent with its `length()` as `content-length`, which replaces a `content-length` header that differs. `smithy.transport` re-exports the contract types so a caller imports one package.

## Contracts
### D1: Messages and bodies
Messages change by copy, and bodies keep their length and close once.

| Input | Expected |
| --- | --- |
| `headers:with("X-A", "1")` | A new `HttpHeaders`; the receiver has no `x-a` |
| `firstValue("x-a")` on headers holding `X-A: 1` and `X-A: 2` | `"1"`; `allValues("x-a")` is `{"1", "2"}`; `hasHeader("X-a")` is true |
| `firstValue("x-b")` on the same headers | nil; `allValues("x-b")` is `{}`; `hasHeader("x-b")` is false |
| A `ByteBody` read twice | The same bytes both times |
| A `StreamBody` whose reader is asked for twice | The second call returns `AlreadyConsumed` |
| `StreamBody(reader, nil, nil)` | `length()` is `-1`; `hasKnownLength()` is false |
| `StreamBody(reader, -1, nil)` | Raises |
| `close` twice on any body | The second is a no-op |
| `tostring` of headers holding `authorization` | The value is redacted |

### D2: Transport attempts
One send is one attempt, and every path releases its capacity.

| Input | Expected |
| --- | --- |
| A server answering 503 | A response with status 503, no error |
| A server answering 302 with `location` | The 302 response; no second request |
| Cancel while connecting | `Cancelled` at `before-send`; `liveResponses()` is 0 |
| Cancel during upload | `Cancelled` at `upload-started` |
| Cancel while waiting for the head | `Cancelled` at `upload-started`; no response |
| Cancel while reading the body | The body's reader fails; disposing the response releases capacity |
| `maxConnections + 1` concurrent sends with a slow server | The last waits, then fails with `AcquireTimeout` after `acquireTimeoutMs` |
| A stream body of unknown length | Sent with `transfer-encoding: chunked` and no `content-length` |
| `close` with two live responses | Both are disposed; a later `send` fails with `Closed`; a second `close` is a no-op |
| A send to `https://user:secret@host/path?q=1` that fails | The error's `host` is `host`, and its text holds no path, query or credentials |

### D3: Transport options
Each option reaches the standard library client, which `transporttest/optionsProbe` checks one option at a time.

| Input | Expected |
| --- | --- |
| Each field of `TransportOptions` set away from its default, one at a time | One request succeeds with the option in force, or construction raises `InvalidOptions: <field>` |
| `connectTimeoutMs = -1` | Construction raises `InvalidOptions: connectTimeoutMs` |
| `proxy = ProxySettings(url = "")` | No proxy, even with `HTTPS_PROXY` set |
| `insecureHosts = {"localhost"}` | TLS verification is off for `localhost` only |

### D4: aws-chunked framing
A framed body carries the decoded bytes in chunks and the checksum in a trailer, in Smithy-Java's form. The streaming request checksum cases, `shared/flexible-checksums/test-streaming-request-checksum-calculation.json`, pin the wire form through a client call, which `smithy-nupp-rewrite-design-core-client` runs.

| Input | Expected |
| --- | --- |
| A 5-byte byte body, crc32 | A byte body `5\r\n<5 bytes>\r\n0\r\nx-amz-checksum-crc32:<base64>\r\n\r\n`; headers `content-encoding: aws-chunked`, `x-amz-trailer: x-amz-checksum-crc32`, `x-amz-decoded-content-length: 5` |
| A 150 KiB byte body, chunk size 64 KiB | One chunk, `25800\r\n`, as Smithy-Java frames a byte body |
| An empty byte body, crc32 | `0\r\n\r\n0\r\nx-amz-checksum-crc32:AAAAAA==\r\n\r\n`, equal to `AwsChunkedDataStreamTest.java:150` |
| A 150 KiB stream body, chunk size 64 KiB | Chunks `10000`, `10000` and `5800` in hex, then `0\r\n` and the trailer; `content-length` is the framed length |
| An empty stream body of length 0, crc32 | The same bytes as the empty byte body |
| A stream body whose source ends 1 byte short | The framed reader fails with `LengthMismatch`; no trailer is written |
| A stream body of unknown length | nil and `UnknownLength` |
| A stream body whose reader was handed out | nil and `AlreadyConsumed` |
| A request that already has `content-encoding: gzip` | `content-encoding: gzip, aws-chunked` |
| `chunkSize = 0` | Raises |

### D5: Request checksums
A request checksum is computed once, or kept as the caller sent it. The cases of `test-request-checksum-calculation.json` and `test-user-provided-checksum.json` pin the header values through a client call.

| Input | Expected |
| --- | --- |
| A byte body, policy `required`, crc32c | Header `x-amz-checksum-crc32c` with the base64 CRC |
| `"Hello world"`, sha1 | Header `x-amz-checksum-sha1: e1AsOh9IyGCa4hLN+2Od7jlnP14=` |
| An empty body, crc32 | Header `x-amz-checksum-crc32: AAAAAA==` |
| A stream body of known length, policy `supported`, sha256 | The request `awsChunked` returns, with a sha256 trailer |
| A stream body of unknown length, policy `supported` or `required` | The request, unchanged, with no checksum, as Smithy-Java lets a streaming body fall through |
| A stream of unknown length compressed by D7, then policy `supported` | The compressed request, unchanged, with no checksum |
| A known-length stream of at least `minCompressionSizeBytes`, compressed by D7, then crc32 | A gzip byte body with `x-amz-checksum-crc32` of the compressed bytes in its header, since compression comes first (SEP7) |
| A request that already has `x-amz-checksum-crc32` | Unchanged; no second checksum |

### D6: Response checksums
A bounded response body is validated whole, in memory, before any of it reaches the caller. The cases of `test-response-checksum-validation.json` and `test-chunky-checksum-validation.json` pin the rest through a client call.

| Input | Expected |
| --- | --- |
| Headers `x-amz-checksum-crc32` and `x-amz-checksum-crc64nvme`, both algorithms allowed | `select` returns `crc64nvme` |
| No `x-amz-checksum-*` header | `select` returns nil; `validate` returns the response unchanged and nil |
| Only `x-amz-checksum-sha256`, with `algorithms = {"crc32"}` | `select` returns nil; no validation |
| A matching crc32 header on a byte body | The response, unchanged, and `crc32` |
| A mismatching header on a byte body | nil, nil and `ChecksumMismatch`; the response is disposed |
| A matching stream body of known length exactly `limitBytes` | A response whose body is a byte body of the same bytes, and the algorithm |
| A mismatching stream body of known length at most `limitBytes` | nil, nil and `ChecksumMismatch`; no byte was returned; the response is disposed |
| A stream body of known length `limitBytes + 1`, or of unknown length | The response, unchanged and unread, and nil |
| A stream body whose source ends before its length | nil, nil and `LengthMismatch`; the response is disposed |
| A stream body whose reader fails with `"reset"` | nil, nil and `ReadFailed` with cause `"reset"`; the response is disposed |
| The caller's task scope cancelled while the body is read | nil, nil and `Cancelled`; the response is disposed |
| A successful stream validation, then `close` on the returned response | The original response's dispose hook runs once; `liveResponses()` of the transport is 0 |
| An `EmptyBody` with `x-amz-checksum-crc32`, as a HEAD answer | The response, unchanged, and nil |
| `limitBytes = 0` | Only a byte body is validated; every stream body comes back unchanged |
| `limitBytes = -1` | Raises |
| A header value `abc==-3` | No validation; the response, unchanged |
| Policy `required` and `requested` false | No validation |

### D7: Request compression
A request body is compressed when the policy allows it, as Smithy-Java's `RequestCompressionPlugin` does. The `Client Tests` table of `shared/request-compression-trait.md` pins the rest through a client call.

| Input | Expected |
| --- | --- |
| A 20 KiB byte body, encodings `{"gzip"}`, defaults | A gzip byte body; `content-encoding: gzip`; `content-length` is the compressed length |
| A byte body of exactly `minCompressionSizeBytes` bytes | Compressed |
| A byte body of `minCompressionSizeBytes - 1` bytes | Unchanged |
| A stream body of unknown length, defaults | A gzip stream body of unknown length; `content-encoding: gzip`; no `content-length` |
| A stream body of known length at least `minCompressionSizeBytes` | A gzip byte body of known length, as `Gzip.java:30-34` buffers it; `content-length` is the compressed length |
| A stream body of known length 1 KiB, defaults | Unchanged |
| A request with `content-encoding: br` | `content-encoding: br, gzip` |
| `disabled = true` | Unchanged, for any body |
| `minCompressionSizeBytes = -1` or `10485761` | `validate` returns a message naming `minCompressionSizeBytes`; `apply` raises it |
| `minCompressionSizeBytes = 0` or `10485760` | `validate` returns nil |
| Encodings `{"br", "gzip"}` with only `Gzip` supported | Compressed with gzip |

## Lifecycle and failure
A message and its headers are immutable and shared freely. A body has one owner: a `StreamBody` hands its reader out once and closes it if it never did. A response owns its body, and `dispose` with `close`, `drain` or `discard` releases it once; the transport counts live responses through the dispose hook and closes the rest on `close`. `validate` reads only a bounded body, into memory, and never a file; on a mismatch, short read, read failure or cancel it disposes the response and delivers nothing, and on success the returned response takes over the original's dispose hook, which runs once. A send under a cancelled task scope stops at its stage, reports `Cancelled` with that `TransferState`, and holds no connection afterwards. `TransportError`, `BodyError` and `HttpHeaders` text never carry a body, a credential, a signature or a full URL. A checksum mismatch disposes the response before it returns the error.

## Integration
- `smithy-nupp-rewrite-design-core-client` builds a client with an `HttpTransport`, owns the plugin that reads `httpChecksum` and `requestCompression` and calls the three policies per attempt, records the algorithm `validate` returns, and runs the checksum and compression SEP cases through a client call.
- `smithy-nupp-rewrite-build-sigv4` signs the framed request: it reads `x-amz-trailer` and `x-amz-decoded-content-length` from the headers `awsChunked` sets, and signs the trailer form the payload hash names.
- `smithy-nupp-rewrite-design-streaming` reads `StreamBody` and `TransferState` for data streams and body replay, and validates a chunked streaming response checksum per chunk before delivery, which `validate` returns unvalidated; a whole-body checksum on an unbounded body waits on the architecture's `## Open decisions`.
- `smithy-nupp-rewrite-build-credential-sources` sends its IMDS and STS calls through `smithy.transport`.

## Tests
- `httptest/messages`: the cases of D1.
- `httptest/awsChunkedTrailer`: the cases of D4, and that a 64 MiB stream body with `sha256` is framed with memory bounded by two chunks, which fails while `ChecksumStream` keeps its chunks.
- `httptest/requestChecksum`: the cases of D5, which replace `checksumtest / streamBodyRejectsRequestChecksum`.
- `httptest/responseChecksum`: the cases of D6, with `sha256` and `crc32`; a 64 MiB stream body with `limitBytes` of 1 MiB comes back unread, so memory stays bounded by `limitBytes`.
- `httptest/requestCompression`: the cases of D7, and that compressing a 64 MiB stream body of unknown length keeps memory bounded.
- `reexporttest/reexportsTheHttpContractValues`: the re-exports equal the `smithy.http` values.
- `transporttest/cancelAtEachStage`: the cancel cases of D2 against a loopback server, each ending with `liveResponses()` at 0.
- `transporttest/saturation`: the `AcquireTimeout` case of D2 and a soak of 1000 sequential sends that ends with no open connection beyond the pool bound.
- `transporttest/optionsProbe`: the cases of D3, run in CI with the package tests.
- `transporttest/parity`: the same requests through `NuppHttpClientTransport` and `InMemoryTransport` give the same `HttpResponse` fields.
- Covers `SC7`: `smithy-nupp-rewrite-http-aws-chunked`, `httptest/awsChunkedTrailer`
- Covers `SC7`: `smithy-nupp-rewrite-http-response-checksum`, `httptest/responseChecksum`, for a bounded body; the chunked streaming part is `smithy-nupp-rewrite-design-streaming`'s `streamingtest/responseChecksumBeforeDelivery`; the whole-body unbounded part waits on the architecture's `## Open decisions`
- Covers `A8`: `smithy-nupp-rewrite-http-transport`, `transporttest/cancelAtEachStage`

## Oracles
- The flexible checksum, chunky checksum and request compression SEP sources that the architecture's oracle table lists run through a client call on a recording transport, as the guide's SEP test case rule says, so that table names `smithy-nupp-rewrite-design-core-client` as their one owner. This design's tasks put no case on a pass list; their `## Tests` prove D4 to D7 on the policies directly.
- The transport has no oracle; `## Tests` carries it.

## Commands
- Stub build: `sh scripts/pkg.sh packages/smithy-http check` and `sh scripts/pkg.sh packages/smithy-transport check`.
- Tests: `sh scripts/pkg.sh packages/smithy-http test` and `sh scripts/pkg.sh packages/smithy-transport test`.
- Public surface: `nupp run src/smithy/compat/main.nupp surface --root ../..` from `packages/smithy-compat`.
- Spec checks: `python3 .github/rewrite/check_rewrite_docs.py rewrite --specs specs`.

## Decisions implemented
- AR7.2: request and response checksums with `aws-chunked` framing and a trailing checksum.
- AR12.2: owned bodies and responses, bounded transport capacity, and testable cancellation and repeated close.
- The architecture's `## Transport`: the SDK owns admission, limits, transfer state, timeouts, cancellation, proxy settings, redirect policy and disposal over a contained `nupp.io.http` adapter.
- The architecture's D14: a response checksum validates a bounded body in memory before delivery; a chunked streaming one is `smithy-nupp-rewrite-design-streaming`'s, and a whole-body checksum on an unbounded body waits on the architecture's `## Open decisions`.
- The architecture's D15: `awsChunked` frames a byte body as Smithy-Java does and a known-length stream in chunks.

## Task order
The `smithy.http` bodies land first, at level 0: `aws-chunked` framing and compression change different files and land side by side, and the response checksum follows the framing because both change `checksum.nupp`. The transport is level 1 and imports `smithy.http`, so it lands in its own phase after them. No task here needs the oracle runner: the SEP cases run with the core client's tasks.

## Breaking changes from previous version
None. The packages are pre-release, so the `Headers` rename and the widened `BodyError` and `ChecksumAlgorithm` unions break no released API.

## Open items
1. The flexible checksum, chunky checksum and request compression SEP cases, run through a client call with the plugin that reads `httpChecksum` and `requestCompression`: `smithy-nupp-rewrite-design-core-client`.
2. Validating a chunked streaming response checksum per chunk before delivery, with the `chunky-checksums.md § Testing: validation before delivery` cases: `smithy-nupp-rewrite-design-streaming`.

<!-- task-graph -->
```mermaid
graph TD
  subgraph phase_smithy_nupp_rewrite_http_level_0["smithy-nupp-rewrite-http-level-0 Fill the HTTP body and checksum stubs"]
    smithy_nupp_rewrite_http_aws_chunked["smithy-nupp-rewrite-http-aws-chunked Implement aws-chunked framing and the stream request checksum"]
    smithy_nupp_rewrite_http_compression["smithy-nupp-rewrite-http-compression Implement request compression"]
    smithy_nupp_rewrite_http_response_checksum["smithy-nupp-rewrite-http-response-checksum Validate response checksums before delivery"]
  end
  subgraph phase_smithy_nupp_rewrite_http_level_1["smithy-nupp-rewrite-http-level-1 Build the native transport"]
    smithy_nupp_rewrite_http_transport["smithy-nupp-rewrite-http-transport Implement NuppHttpClientTransport over nupp.io.http"]
  end
  smithy_nupp_rewrite_http_aws_chunked --> smithy_nupp_rewrite_http_response_checksum
  smithy_nupp_rewrite_http_compression --> smithy_nupp_rewrite_http_response_checksum
  smithy_nupp_rewrite_http_response_checksum --> smithy_nupp_rewrite_http_transport
```
<!-- /task-graph -->

## Tasks
- [x] `smithy-nupp-rewrite-http-level-0` Fill the HTTP body and checksum stubs (**PHASE**)
  - [x] `smithy-nupp-rewrite-http-encodings` Frame and compress request bodies (**PARALLEL**)
    - [x] `smithy-nupp-rewrite-http-aws-chunked` Implement `aws-chunked` framing and the stream request checksum
      - Implements: H1.1, H3.1, AR7.2, AR12.2, §D1, §D4, §D5
      - Replaces every stub body in `packages/smithy-http/src/smithy/http/awschunked.nupp`, keeping each stub signature.
      - Adds `packages/smithy-http/src/smithy/http/checksumstream.nupp`, holding `ChecksumAlgorithm`, `headerName` and `ChecksumStream` moved from `checksum.nupp`, which re-exports them.
      - Changes `packages/smithy-http/src/smithy/http/checksum.nupp`: `RequestChecksumPolicy.apply` frames a stream body of known length with `awsChunked`, sends one of unknown length unchanged and keeps a checksum header the caller set, as its doc states; and, in `checksumstream.nupp`, `ChecksumStream` replaces the chunk list it keeps for `sha1` and `sha256` with a running `bytes.digest` digest, so every algorithm hashes in bounded memory.
      - Replaces `checksumtest / streamBodyRejectsRequestChecksum` in `packages/smithy-http/tests/checksumtest.nupp` with the stream cases of D5.
      - Uses: `smithy.http`
      - `httptest/messages`, `httptest/awsChunkedTrailer` and `httptest/requestChecksum` prove the cases of D1, D4 and D5, and the `sha256` memory test of `httptest/awsChunkedTrailer` passes; the pre-ready checks pass.
      - Rollback: revert the PR; the stubs stay and still build.
    - [x] `smithy-nupp-rewrite-http-compression` Implement request compression
      - Implements: H4.1, AR7.2, §D7
      - Replaces every stub body in `packages/smithy-http/src/smithy/http/compression.nupp`, keeping each stub signature.
      - Uses: `smithy.http`
      - `httptest/requestCompression` proves the cases of D7 and bounded memory on a stream; the pre-ready checks pass.
      - Rollback: revert the PR; the stubs stay and still build.
  - [x] `smithy-nupp-rewrite-http-response-checksum` Validate response checksums before delivery
    - Implements: H3.2, AR7.2, §D6
    - Replaces the stub bodies of `ResponseChecksumPolicy` in `packages/smithy-http/src/smithy/http/checksum.nupp`, keeping each stub signature.
    - Uses: `smithy.http`
    - `httptest/responseChecksum` proves the cases of D6 with `sha256` and `crc32`, and that a stream past `limitBytes` comes back unread; the pre-ready checks pass.
    - Rollback: revert the PR; the stubs stay and still build.
- [ ] `smithy-nupp-rewrite-http-level-1` Build the native transport (**PHASE**)
  - [ ] `smithy-nupp-rewrite-http-transport` Implement `NuppHttpClientTransport` over `nupp.io.http`
    - Implements: H2.1, H2.2, H2.3, AR12.2, §D2, §D3
    - Replaces every stub body in `packages/smithy-transport/src/smithy/transport/init.nupp`, keeping each stub signature.
    - Uses: `smithy.http`
    - `transporttest/cancelAtEachStage`, `transporttest/saturation`, `transporttest/optionsProbe` and `transporttest/parity` prove the cases of D2 and D3 and run in PR CI with the package tests; the optionsProbe result for each field is recorded in the PR body.
    - Rollback: revert the PR; the stub stays and still builds, and clients keep `InMemoryTransport` in tests.
