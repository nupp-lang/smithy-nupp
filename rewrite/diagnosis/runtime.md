# Runtime contracts

Task `smithy-nupp-rewrite-diagnose-runtime`. Read-only: no SDK code changed.

Evidence pin `E` is `nupp-lang/smithy-nupp` commit
`1a390fa649c0578b3f5927bf69d2464198e01d01`. Paths are at `E`, except `docs/rewrite-history/`, `rewrite/assignment.md` and `rewrite/check.json`, which exist from cutover
commit `c7aee9fb6f691de6032281f5718d2fd6d2f64509` and are read at that commit. The reference
implementation is Smithy-Java, which the source comments name for each type; this
report did not open Smithy-Java, so each "as Smithy-Java" below repeats what the Nupp
source comment says and is an observation about the comment only.

## Ordered source path of one call

| Step | Source | Contract at `E` |
| --- | --- | --- |
| 1 Build the call | `packages/smithy-client/src/smithy/client/pipeline.nupp` `ClientCall`, `ClientConfig` | A config owns one transport (`affine(http.HttpTransport, closeTransport)`); a call holds the operation, input, resolver, endpoint parameters, auth schemes, identity resolvers, a `Context` and a `TypeRegistry` |
| 2 Serialize once | `ClientPipeline:execute`, `protocol:createRequest(operation, input, UNRESOLVED)` | The request is built against the placeholder endpoint `/`; a failure is `SdkError` category `serialization` |
| 3 Resolve the endpoint | `call.endpointResolver:resolveEndpoint(EndpointResolverParams)` | Passes `operation = nil`; a miss is category `endpoint` |
| 4 Select auth | `selectAuth` in `pipeline.nupp` | First of `operation:effectiveAuthSchemes()` that the client supports and that finds a resolver; `smithy.api#noAuth` when none is declared |
| 5 Resolve identity | `resolver:resolveIdentity(scheme:getIdentityProperties(context))` | An error or a nil identity is category `identity` with the fixed reason `identity not resolved` |
| 6 Apply the endpoint | `protocol:setServiceEndpoint` in `packages/smithy-client/src/smithy/client/http.nupp` | Joins the base path, keeps the request query, adds endpoint headers on a copy |
| 7 Sign | `scheme:signer():sign(...)` | A refusal is category `signing` |
| 8 Send | `self.transport:send(sent, http.TransportOptions())` | Always the default options; no configuration reaches them |
| 9 Deserialize | `protocol:deserializeResponse` under `pcall`, then `received:close()` | The response closes even when the protocol raises, and the raise is re-raised unchanged |

There is exactly one attempt. The pipeline has no retry loop, no interceptor hook, no
timeout beyond `TransportOptions`, and no telemetry call (`grep -rli
'interceptor\|telemetry\|tracing\|metric' packages/*/src` prints nothing).

## Observations by concern

| Concern | State at `E` | Evidence |
| --- | --- | --- |
| Operation pipeline | One path for dynamic and generated clients; `DynamicClient` "holds no protocol, endpoint, auth, retry or error logic of its own" | `packages/smithy-dynamic/src/smithy/dynamic/client.nupp` header comment |
| Retries | Not implemented. The transport contract says it "never retries or follows redirects"; `TransferState` exists "so retry knows" what happened to an attempt | `packages/smithy-http/src/smithy/http/transport.nupp` (`HttpTransport` comment); `packages/smithy-http/src/smithy/http/transfer.nupp` header |
| Auth | `AuthScheme`, `Signer`, `Identity`, `IdentityResolver`, `StaticIdentityResolver` exist; the dynamic client lists six auth-defining trait ids (`aws.auth#sigv4`, `aws.auth#sigv4a` and four `smithy.api#http*Auth` traits) | `packages/smithy-client/src/smithy/client/auth.nupp`; `packages/smithy-dynamic/src/smithy/dynamic/client.nupp` lines 102 to 105 |
| Identity and signing | The only AWS signing code is the SigV4 stub: 16 lines raise `unimplemented: smithy-nupp-rewrite-segment-sigv4`. Credential sources, session tokens, presigning, chunked payloads and SigV4a are named as "the provider design's" | `packages/smithy-aws/src/smithy/aws/sigv4.nupp` header and line 19 onward |
| Endpoints | Two resolvers over one rule set: `DecisionTreeEndpointResolver` and `BytecodeEndpointResolver`, with `Bytecode`, `BytecodeEvaluator` and `BytecodeLimits`. Functions are the nine generic rules-engine ones (`isSet`, `not`, `booleanEquals`, `stringEquals`, `getAttr`, `substring`, `uriEncode`, `parseURL`, `isValidHostLabel`). No `aws.partition`, `aws.parseArn` or `aws.isVirtualHostableS3Bucket` | `packages/smithy-endpoints/src/smithy/endpoints/{tree,bytecode,bytecoderesolver,functions}.nupp` |
| Transport | `HttpTransport` is an interface with `send` and `close`; the options hold four timeouts, pool bounds, a drain limit, a response byte bound, a proxy and TLS exemptions. The only implementation is in memory, under `smithy/http/testing/memory.nupp`. `packages/smithy-transport` has no `src/` | `packages/smithy-http/src/smithy/http/transport.nupp`; `packages/smithy-http/src/smithy/http/testing/memory.nupp`; `packages/smithy-transport/nupp.lua` |
| Configuration | No source reads a file or an environment variable for client settings; `ClientConfig` takes explicit values and a `Context`. `grep -rli 'fips\|dualstack\|shared.config' packages/*/src` prints nothing | `packages/smithy-client/src/smithy/client/pipeline.nupp` lines 51 to 91 |
| Errors | One `SdkError` with nine categories and fixed reason texts; it holds "no body, header, credential, signature or full URL". Modeled errors come from the operation's registry composed with the client's | `pipeline.nupp` lines 18 to 37 and 262 to 266 |
| Protocols | `ProtocolRegistry` is an explicit table keyed by shape ID; nothing registers at import. Landed protocol: restJson1 only, built on `HttpBindingClientProtocol` | `packages/smithy-client/src/smithy/client/protocol.nupp` line 57; `packages/smithy-aws/src/smithy/aws/restjson.nupp`; `packages/smithy-binding/src/smithy/binding/protocol.nupp` |
| Codecs | JSON only: `JsonCodec`, `JsonShapeSerializer`, `JsonShapeDeserializer` | `packages/smithy-codec/src/smithy/codec/json.nupp` |
| Streams and checksums | Body types `ByteBody`, `StreamBody`, `EmptyBody`; checksums are header based (`crc32`, `crc32c`, `crc64nvme`, `sha256`) through `ChecksumStream` and `RequestChecksumPolicy`. `EventStreamUnsupported` is the named failure for event streams. No `aws-chunked` framing | `packages/smithy-http/src/smithy/http/{body,checksum,eventstream}.nupp` |
| Pagination, waiters | Absent (`grep -rli 'paginat\|waiter' packages/*/src` prints nothing) | grep over `packages/*/src` |
| Telemetry | Absent | grep above |
| Redaction | `Value:redact` renders a value with every sensitive member as `***`; it is the only string form of a value | `packages/smithy-schema/src/smithy/schema/value.nupp` line 543 |

## The language's own HTTP and AWS libraries

Pin `C` is Nupp `core-dev` `6fd533a0bd2ab333ea1b4122627714e64002135b`; paths are in the compiler repository at `C`.

| Area | Observation at `C` | Evidence |
| --- | --- | --- |
| HTTP client | The standard library has `nupp.io.http` with `Client`, `Response` and `Provider` interfaces over a curl-based transport. No rewrite package imports it (`git grep -n 'io.http' 1a390fa -- packages` prints nothing) | `src/nupp/io/http/contracts.nupp` lines 28, 56 and 68; `native/httpcurl/transport.c` |
| Digests | `nupp.digest` holds checksum and digest providers. Whether it covers `crc32c`, `crc64nvme` and HMAC-SHA256 is not read here | `src/nupp/digest/checksum.nupp`, `src/nupp/digest/digest.nupp` |
| AWS | No file under `src` has `aws`, `sigv4` or `amazon` in its name, so no established AWS library was found | `git ls-tree -r --name-only 6fd533a src`, filtered by those words, prints nothing |

Hypothesis H4: a network transport can wrap `nupp.io.http`. Evidence that would settle it: a throwaway `HttpTransport` over `Client`, compiled at `C`, that sends one request with each `TransportOptions` field.

## Constraints a rewrite must respect

- A landed signature moves only with a `surface.json` change that `smithy-compat verify` accepts (`packages/*/surface.json`).
- One path serializes, resolves, signs, sends and deserializes (`pipeline.nupp` header comment). A retry or interceptor design extends this path and adds no second one.
- The transport never retries; a retry strategy belongs above `HttpTransport:send` and reads `TransferState`.
- `ClientPipeline` and `ClientConfig` use constructors because of compiler limits (decisions D14 and D15 in `docs/rewrite-history/pre-cutover-architecture.md`).
- `SdkError` never carries secrets; a new field must keep that.

## Hypotheses

| ID | Hypothesis | Evidence that would settle it |
| --- | --- | --- |
| H1 | The default `TransportOptions()` at step 8 are the only transport settings a client can reach | Observed: `grep -rn 'TransportOptions(' packages/*/src` prints one site, `pipeline.nupp` line 255. Open: whether a design intends a per-client override |
| H2 | The in-memory transport is enough for the bounded segment and no network transport is needed until the AWS slice | The `smithy-nupp-rewrite-aws-slice-checkpoint` acceptance in the spec |
| H3 | `aws.*` endpoint functions can sit beside the generic table without a new resolver | A `FunctionTable` extension test; `packages/smithy-endpoints/src/smithy/endpoints/functions.nupp` line 211 |

## Risks and contradictions

- The assignment lists SC5 to SC8 (SigV4, SigV4a, S3 Express, credential chain, flexible checksums, shared config) as release commitments; at `E` none is implemented beyond the stub, and no retry, pagination or waiter exists for SC2.
- `ClientConfig` comments say "the client design adds the configuration sources and their precedence", so the precedence contract is open.
- The pipeline reads the clock only through `Context`; no default clock source is landed.

## Candidate follow-up questions

- Where does the retry strategy attach, and does it read `TransferState`?
- Which package owns a network transport, given that `smithy-transport` is empty?
- Do generated and dynamic clients share one configuration builder?
- Does the credential chain live in `smithy-aws` or a new package?
