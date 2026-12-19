# Smithy Nupp rewrite: HTTP design

HTTP messages, bodies, flexible checksums with `aws-chunked` framing, request compression and the transport contract in `smithy.http`, and the native transport over `nupp.io.http` in `smithy.transport`. It answers AR7.2 and AR12.2 of `smithy-nupp-rewrite-architecture`.

## Requirements
### Requirement H1: Messages and bodies
1. HTTP requests, responses and `HttpHeaders` SHALL be immutable, with every change returning a new value, and each `HttpBody` SHALL state its exact length and replayability and close exactly once (AR12.2).
### Requirement H2: Native transport
1. `NuppHttpClientTransport` SHALL send one attempt through `nupp.io.http` and return a response for every HTTP status, never retrying and never following a redirect (AR12.2).
2. The transport SHALL bound in-flight requests in total and per origin, report each failure as a `TransportError` with its transfer stage, and release its capacity when a response is disposed, a call is cancelled or the transport closes (AR12.2).
3. Each `TransportOptions` field SHALL map onto the standard library client or fail construction with the field's name, which `transporttest/optionsProbe` proves in CI (AR12.2).
### Requirement H3: Flexible checksums
1. A request checksum SHALL go in a header for a byte body and in an `aws-chunked` trailer for a stream body, and a checksum the caller already set SHALL be sent unchanged (AR7.2).
2. A response checksum SHALL be validated before any body byte reaches the caller, and a mismatch SHALL fail with `ChecksumMismatch` (AR7.2).
### Requirement H4: Request compression
1. A request body SHALL be compressed with the first supported encoding of the `requestCompression` trait when compression is enabled and the body reaches the minimum size (AR7.2).

## Scope
This design owns the `http-message-primitives` and `http-transport` areas, and the flexible checksums with `aws-chunked` that `streaming-event-streams-checksums` gives it, in the architecture's `## Major component contracts`. Its packages are `smithy.http` at level 0, which imports no rewrite package, and `smithy.transport` at level 1, which imports `smithy.http`. Its reference mappings are Smithy-Java's `HttpRequest`, `HttpResponse`, `HttpHeaders`, `JavaHttpClientTransport`, `AwsChunkedDataStream`, `CompressionAlgorithm`, `Gzip` and `RequestCompressionPlugin` at `98f5aad358f67ed73173e9eea55206c473e23e0a`. Smithy-Java has no flexible checksum plugin at that commit, only `HttpChecksumPlugin` for `Content-MD5` and the S3 Express `S3ExpressChecksumInterceptor`, so the checksum policies take their names from the flexible checksums SEP.

Out of scope: HTTP/2 framing and event streams, which `smithy.http`'s `EventStreamUnsupported` keeps refusing; a custom HTTP engine, which the architecture's `## Transport` rejects; retries, which the transport never does.

Not designed here: reading the `httpChecksum` and `requestCompression` traits and the client settings that switch the policies, which `smithy-nupp-rewrite-design-core-client` designs as a client plugin; data streams and event streams, which `smithy-nupp-rewrite-design-streaming` designs.

## Files
Packages: `smithy.http` at `packages/smithy-http/` and `smithy.transport` at `packages/smithy-transport/`. The landed files keep their code; `Headers` is renamed `HttpHeaders` everywhere, after Smithy-Java's `HttpHeaders` and the architecture's `## Components` row.

| Path | Holds | Lands with |
| --- | --- | --- |
| `packages/smithy-http/src/smithy/http/awschunked.nupp` | stub | spec |
| `packages/smithy-http/src/smithy/http/checksum.nupp` | stub | spec |
| `packages/smithy-http/src/smithy/http/compression.nupp` | stub | spec |
| `packages/smithy-transport/src/smithy/transport/init.nupp` | stub | spec |
| `scripts/depcheck/rules/smithy-http.txt` | build | spec |
| `scripts/depcheck/rules/smithy-transport.txt` | build | spec |

- `packages/smithy-http/src/smithy/http/init.nupp` exports `ResponseChecksumPolicy`, `awsChunked`, `awsChunkedLength`, `CompressionAlgorithm`, `Gzip` and `RequestCompressionPolicy` beside the landed exports; `BodyError` gains the `ChecksumMismatch` kind and `ChecksumAlgorithm` gains `sha1`.
- `packages/smithy-transport/surface.json` records the new package's exports, and the other `surface.json` files record the rename.

## Symbols and signatures
The stubs give every signature; this section says what they can't.

- `HttpRequest`, `HttpRequestBuilder`, `HttpResponse`, `HttpHeaders`, `HttpBody` with `ByteBody`, `StreamBody` and `EmptyBody`, `BodyError`, `TransferState`, `HttpTransport`, `TransportOptions`, `ProxySettings`, `TransportError` and `ChecksumStream` are landed and keep their behavior. `HttpHeaders` matches names without case and keeps repeated values in order.
- `awsChunked` and `awsChunkedLength` (`awschunked.nupp`): the framing Smithy-Java's `AwsChunkedDataStream` writes, with any algorithm and many chunks where Smithy-Java writes one CRC32 chunk. A stream body is framed as it is read, so a body of any size is sent in bounded memory.
- `RequestChecksumPolicy` (`checksum.nupp`): landed for byte bodies; its `apply` sends a stream body through `awsChunked` in place of refusing it.
- `ResponseChecksumPolicy` (`checksum.nupp`): `select` picks the algorithm in the SEP's order, and `validate` checks the body before delivery. A body up to `limitBytes` is read and checked whole; a longer stream fails at its end, before its reader reports the end.
- `CompressionAlgorithm`, `Gzip` and `RequestCompressionPolicy` (`compression.nupp`): Smithy-Java's `CompressionAlgorithm` and `Gzip`, and the size and switch rules of its `RequestCompressionPlugin`. A stream body is sent uncompressed, because the transport sends every body with its length.
- `NuppHttpClientTransport` (`smithy/transport/init.nupp`): the counterpart of `JavaHttpClientTransport`, named for the `nupp.io.http` client it wraps. `smithy.transport` re-exports the contract types so a caller imports one package.

## Contracts
### D1: Messages and bodies
Messages change by copy, and bodies keep their length and close once.

| Input | Expected |
| --- | --- |
| `headers:with("X-A", "1")` | A new `HttpHeaders`; the receiver has no `x-a` |
| `get("x-a")` on headers holding `X-A: 1` | `"1"` |
| A `ByteBody` read twice | The same bytes both times |
| A `StreamBody` whose reader is asked for twice | The second call returns `AlreadyConsumed` |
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
A framed body carries the decoded bytes in chunks and the checksum in a trailer. Its wire form is pinned by the streaming request checksum cases, `shared/flexible-checksums/test-streaming-request-checksum-calculation.json`.

| Input | Expected |
| --- | --- |
| A 5-byte byte body, crc32, chunk size 64 KiB | A byte body `5\r\n<5 bytes>\r\n0\r\nx-amz-checksum-crc32:<base64>\r\n\r\n`; headers `content-encoding: aws-chunked`, `x-amz-trailer: x-amz-checksum-crc32`, `x-amz-decoded-content-length: 5` |
| A 150 KiB stream body, chunk size 64 KiB | Chunks of 65536, 65536 and 22528 bytes, then the trailer; `content-length` equals `awsChunkedLength(153600, algorithm, 65536)` |
| An empty body | `0\r\n`, the trailer, `\r\n` |
| A stream body whose source ends 1 byte short | The framed reader fails with `LengthMismatch`; no trailer is written |
| A request that already has `content-encoding: gzip` | `content-encoding: gzip, aws-chunked` |
| `chunkSize = 0` | Raises |

### D5: Request checksums
A request checksum is computed once, or kept as the caller sent it. The cases of `test-request-checksum-calculation.json` and `test-user-provided-checksum.json` pin the header values.

| Input | Expected |
| --- | --- |
| A byte body, policy `required`, crc32c | Header `x-amz-checksum-crc32c` with the base64 CRC |
| A stream body, policy `supported`, sha256 | The request `awsChunked` returns, with a sha256 trailer |
| A request that already has `x-amz-checksum-crc32` | Unchanged; no second checksum |
| The `configuring checksum behavior` cases of `flexible-checksums.md` | Each case's expected headers |

### D6: Response checksums
A response is validated before its body reaches the caller. The cases of `test-response-checksum-validation.json`, `test-chunky-checksum-validation.json` and `chunky-checksums.md § Testing: validation before delivery` pin the rest.

| Input | Expected |
| --- | --- |
| Headers `x-amz-checksum-crc32` and `x-amz-checksum-crc64nvme`, both algorithms allowed | `select` returns `crc64nvme` |
| A matching crc32 header on a byte body | The response, unchanged |
| A mismatching header on a byte body | nil and `ChecksumMismatch`; the response is disposed |
| A mismatching header on a stream body longer than `limitBytes` | Every chunk before the end is delivered; the read that would report the end fails with `ChecksumMismatch` |
| A header value `abc==-3` | No validation; the response, unchanged |
| Policy `required` and `requested` false | No validation |

### D7: Request compression
A request body is compressed when the policy allows it. The `Client Tests` table of `shared/request-compression-trait.md` pins the rest.

| Input | Expected |
| --- | --- |
| A 20 KiB byte body, encodings `{"gzip"}`, defaults | A gzip body; `content-encoding: gzip` |
| A 1 KiB byte body, defaults | Unchanged |
| `disabled = true` | Unchanged |
| `minCompressionSizeBytes = 10485761` | `validate` returns a message naming `minCompressionSizeBytes` |
| Encodings `{"br", "gzip"}` with only `Gzip` supported | Compressed with gzip |
| A stream body | Unchanged |

## Lifecycle and failure
A message and its headers are immutable and shared freely. A body has one owner: a `StreamBody` hands its reader out once and closes it if it never did. A response owns its body, and `dispose` with `close`, `drain` or `discard` releases it once; the transport counts live responses through the dispose hook and closes the rest on `close`. A send under a cancelled task scope stops at its stage, reports `Cancelled` with that `TransferState`, and holds no connection afterwards. `TransportError`, `BodyError` and `HttpHeaders` text never carry a body, a credential, a signature or a full URL. A checksum mismatch disposes the response before it returns the error.

## Integration
- `smithy-nupp-rewrite-design-core-client` builds a client with an `HttpTransport` and owns the plugin that reads `httpChecksum` and `requestCompression` and calls the three policies per attempt.
- `smithy-nupp-rewrite-build-sigv4` signs the framed request: it reads `x-amz-trailer` and `x-amz-decoded-content-length` from the headers `awsChunked` sets, and signs the trailer form the payload hash names.
- `smithy-nupp-rewrite-design-streaming` reads `StreamBody` and `TransferState` for data streams and body replay.
- `smithy-nupp-rewrite-build-credential-sources` sends its IMDS and STS calls through `smithy.transport`.

## Tests
- `httptest/messages`: the cases of D1.
- `httptest/awsChunkedTrailer`: the cases of D4, and that a 64 MiB stream body is framed with memory bounded by two chunks.
- `httptest/requestChecksum`: the cases of D5.
- `httptest/responseChecksum`: the cases of D6.
- `httptest/requestCompression`: the cases of D7.
- `transporttest/cancelAtEachStage`: the cancel cases of D2 against a loopback server, each ending with `liveResponses()` at 0.
- `transporttest/saturation`: the `AcquireTimeout` case of D2 and a soak of 1000 sequential sends that ends with no open connection beyond the pool bound.
- `transporttest/optionsProbe`: the cases of D3, run in CI with the package tests.
- `transporttest/parity`: the same requests through `NuppHttpClientTransport` and `InMemoryTransport` give the same `HttpResponse` fields.
- Covers `SC7`: `smithy-nupp-rewrite-http-aws-chunked`, `httptest/awsChunkedTrailer`
- Covers `SC7`: `smithy-nupp-rewrite-http-response-checksum`, `httptest/responseChecksum`
- Covers `A8`: `smithy-nupp-rewrite-http-transport`, `transporttest/cancelAtEachStage`

## Oracles
- SEP test cases at `7dcea731f5927d0bfa954cae8edc9744e20f0d82`, under `seps/accepted/`, each case ID being its source path and the case's position in it:
  - `shared/flexible-checksums/test-request-checksum-calculation.json`, `test-user-provided-checksum.json` and `flexible-checksums.md § Testing: configuring checksum behavior`: the request side, in `smithy-nupp-rewrite-http-aws-chunked` for the cases on a request alone; Open items 1 hands off the cases that need an operation.
  - `shared/flexible-checksums/test-streaming-request-checksum-calculation.json`: `smithy-nupp-rewrite-http-aws-chunked`.
  - `shared/flexible-checksums/test-response-checksum-validation.json`, `shared/chunky-checksums/test-chunky-checksum-validation.json` and `chunky-checksums.md § Testing: validation before delivery`: `smithy-nupp-rewrite-http-response-checksum` for the cases on a response alone; Open items 1 hands off the cases that need an operation. The transfer manager case stays off the pass list, as `sep-test-cases.md` says, because no row builds a transfer manager.
  - `shared/request-compression-trait.md § Client Tests`: `smithy-nupp-rewrite-http-compression` for the cases on a request alone; Open items 1 hands off the cases that need an operation.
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

## Task order
The `smithy.http` bodies land first, at level 0: `aws-chunked` framing and compression change different files and land side by side, and the response checksum follows the framing because both change `checksum.nupp`. The transport is level 1 and imports `smithy.http`, so it lands in its own phase after them. The SEP cases that need an operation run through the client pipeline, so the core client's tasks run them.

## Breaking changes from previous version
None.

## Open items
1. The flexible checksum, chunky checksum and request compression SEP cases that need an operation, run through the client pipeline with the plugin that reads `httpChecksum` and `requestCompression`: `smithy-nupp-rewrite-design-core-client`.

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
- [ ] `smithy-nupp-rewrite-http-level-0` Fill the HTTP body and checksum stubs (**PHASE**)
  - [ ] `smithy-nupp-rewrite-http-encodings` Frame and compress request bodies (**PARALLEL**)
    - [ ] `smithy-nupp-rewrite-http-aws-chunked` Implement `aws-chunked` framing and the stream request checksum
      - Implements: H1.1, H3.1, AR7.2, AR12.2, §D1, §D4, §D5
      - Replaces every stub body in `packages/smithy-http/src/smithy/http/awschunked.nupp`, keeping each stub signature.
      - Changes `packages/smithy-http/src/smithy/http/checksum.nupp`: `RequestChecksumPolicy.apply` frames a stream body with `awsChunked` and keeps a checksum header the caller set.
      - Uses: `smithy.http`
      - `httptest/messages`, `httptest/awsChunkedTrailer` and `httptest/requestChecksum` prove the cases of D1, D4 and D5; the streaming request cases and the request-only request cases are on the pass list and pass.
      - Rollback: revert the PR; the stubs stay and still build.
    - [ ] `smithy-nupp-rewrite-http-compression` Implement request compression
      - Implements: H4.1, AR7.2, §D7
      - Replaces every stub body in `packages/smithy-http/src/smithy/http/compression.nupp`, keeping each stub signature.
      - Uses: `smithy.http`
      - `httptest/requestCompression` proves the cases of D7, and the request-only `Client Tests` cases are on the pass list and pass.
      - Rollback: revert the PR; the stubs stay and still build.
  - [ ] `smithy-nupp-rewrite-http-response-checksum` Validate response checksums before delivery
    - Implements: H3.2, AR7.2, §D6
    - Replaces the stub bodies of `ResponseChecksumPolicy` in `packages/smithy-http/src/smithy/http/checksum.nupp`, keeping each stub signature.
    - Uses: `smithy.http`
    - `httptest/responseChecksum` proves the cases of D6; the response-only response and chunky checksum cases are on the pass list and pass.
    - Rollback: revert the PR; the stubs stay and still build.
- [ ] `smithy-nupp-rewrite-http-level-1` Build the native transport (**PHASE**)
  - [ ] `smithy-nupp-rewrite-http-transport` Implement `NuppHttpClientTransport` over `nupp.io.http`
    - Implements: H2.1, H2.2, H2.3, AR12.2, §D2, §D3
    - Replaces every stub body in `packages/smithy-transport/src/smithy/transport/init.nupp`, keeping each stub signature.
    - Uses: `smithy.http`, `smithy.transport`
    - `transporttest/cancelAtEachStage`, `transporttest/saturation`, `transporttest/optionsProbe` and `transporttest/parity` prove the cases of D2 and D3 and run in PR CI with the package tests; the optionsProbe result for each field is recorded in the PR body.
    - Rollback: revert the PR; the stub stays and still builds, and clients keep `InMemoryTransport` in tests.
