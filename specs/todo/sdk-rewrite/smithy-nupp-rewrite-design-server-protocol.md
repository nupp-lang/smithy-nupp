# Smithy Nupp rewrite: server-protocol design

The server-protocol contract in `smithy.serverprotocol`, the one public package of the server side, with its error rule. It answers AR10.1 and AR2.2 of `smithy-nupp-rewrite-architecture`.

## Requirements
### Requirement P1: The contract
1. `ServerProtocol` SHALL write the output or a modeled error of an operation its caller names as a response, for the protocol's shape ID, which it shares with its client protocol. Reading a request stays inside the server protocols, as the guide's `rules.md` says under the server-protocol public surface (AR10.1).
2. `smithy.serverprotocol` SHALL be the server side's one public package, holding the contract alone, so the server protocols and their shared base stay internal (AR2.2).
### Requirement P2: The error rule
1. `serializeError` SHALL write a modeled error of the operation or its service as itself, a `SerdeError` as `smithy.framework#MalformedRequestException`, and any other value as `smithy.framework#InternalFailureException`, as Smithy-Java's `ServerProtocol.serializeError` maps a `SerializationException` and any other `Throwable` (AR10.1).

## Scope
This design owns the server-protocol contract in the `protocol-implementations` area of the architecture's `## Major component contracts`, the `Server protocol contract` row of `## Components` and the Smithy-Java reference mapping for `server/server-core/src/main/java/software/amazon/smithy/java/server/core/ServerProtocol.java`. Its package is `smithy.serverprotocol` at level 2 on the server side, which imports `smithy.http`, `smithy.model` and `smithy.schema`. It builds on the `smithy.schema` stubs of `smithy-nupp-rewrite-design-core-schema`, `ApiOperation`, `SerializableStruct` and `SerdeError` among them, and the HTTP messages of `smithy-nupp-rewrite-design-http`, and redefines none of their symbols.

Out of scope: a service framework. The SDK builds no listener, transport server, orchestrator, handler or operation-implementation API, routing, server codegen of service stubs, validation framework or server middleware, and no hook, option, export or package for one. Operation resolution, which Smithy-Java's `resolveOperation` does, is the caller's: the mock names the operation it serves. Smithy-Java's `ServerProtocolProvider`, a service-loader hook, is left out, since the mock gets its server protocols from the one function `smithy.awsmock` exports. Request deserialization in public, Smithy-Java's `deserializeInput`: when a future framework needs it, it arrives as a second contract a server protocol may also implement, never as a new required member of this one, as the guide's `rules.md` says.

Not designed here: the internal shared base of the server protocols, with the server direction of HTTP binding and request deserialization, which `smithy-nupp-rewrite-build-server-protocols-base` builds; the server protocols themselves, which `smithy-nupp-rewrite-build-server-protocols-impl` builds to the server-side protocol tests; the mock plugin that serves queued outputs and modeled errors through them, which `smithy-nupp-rewrite-design-mock` designs.

## Files
Package: `smithy.serverprotocol` at `packages/smithy-serverprotocol/`, on the server side. These changes land in this PR:
- `scripts/bootstrap.sh`, `scripts/check-all.sh` and `scripts/test-bootstrap.sh` add `smithy-serverprotocol` after `smithy-auth`, with the `smithy-model`, `smithy-schema` and `smithy-http` roots. These script edits are the contracts task's, so the band's tasks share no file.

| Path | Holds | Lands with |
| --- | --- | --- |
| `packages/smithy-serverprotocol/src/smithy/serverprotocol/init.nupp` | stub | spec |
| `scripts/depcheck/rules/smithy-serverprotocol.txt` | build | spec |
| `packages/smithy-serverprotocol/tests/contracttest.nupp` | build | spec |

- `packages/smithy-serverprotocol/surface.json` records the new surface.
- `packages/smithy-serverprotocol/tests/contracttest.nupp` implements the contract with a test protocol outside the package, without calling a stub, so the package's test step runs before the stubs are filled.

## Symbols and signatures
The stubs give every signature; this section says what they can't.

- `ServerProtocol` (`init.nupp`): Smithy-Java's `ServerProtocol`, read for its protocol serde alone: `protocolId` and `serializeOutput`. It takes the operation and the HTTP message where Smithy-Java takes a `Job` and a service list, as the architecture's D4 says, and it returns values where Smithy-Java returns futures, since calls are blocking. `protocolId` is Smithy-Java's `getProtocolId`. `serializeOutput` is Smithy-Java's protected `serializeOutput(job, output, isError)`, which both of its public writers call; here it is public, since an interface has no protected member and a server protocol outside the package implements it, as the architecture's `## One-way doors` records. Smithy-Java's `deserializeInput` and `resolveOperation` are not members: request deserialization stays internal, and operation resolution is the caller's.
- `serializeError` (`init.nupp`): Smithy-Java's two final `ServerProtocol.serializeError` methods, as one function, because a Nupp interface holds no function. It takes the failure as any value, as Smithy-Java's takes a `Throwable`: a modeled error value, a `SerdeError`, which stands for Smithy-Java's `SerializationException`, or anything else. D1 gives its rule. The framework error values it writes are internal to the package, so no package-level value builds a schema.

## Contracts
### D1: The error rule
`serializeError` writes a modeled error as itself, a `SerdeError` as the malformed-request error and anything else as the internal failure. A test protocol records what `serializeOutput` receives.

| Input | Expected |
| --- | --- |
| An error whose schema is one of the operation's `errorSchemas()` | `serializeOutput(operation, error, true)` |
| An error whose schema is one of the service's errors and none of the operation's | `serializeOutput(operation, error, true)` |
| An error whose schema neither lists | `serializeOutput` of a `smithy.framework#InternalFailureException` value, `true` |
| A value with no error schema, such as the operation's output | `serializeOutput` of a `smithy.framework#InternalFailureException` value, `true` |
| A text or a table that is no shape | `serializeOutput` of a `smithy.framework#InternalFailureException` value, `true` |
| `SerdeError(path = "body", reason = "the response body does not parse")` | `serializeOutput` of a `smithy.framework#MalformedRequestException` value with message `the response body does not parse`, `true` |
| The internal failure value written | `smithy.api#error` `"server"`, `smithy.api#httpError` 500, message `"Internal Service Exception"` |
| The malformed-request value written | `smithy.api#error` `"client"`, `smithy.api#httpError` 400, the `SerdeError`'s reason as its message and no path or value |

### D2: The contract
What every server protocol does; the server-side protocol tests pin each protocol's wire form.

| Input | Expected |
| --- | --- |
| `protocolId()` of a server protocol | The shape ID of the client protocol it pairs with |
| `serializeOutput(op, output, false)` | The response the protocol gives the output |
| `serializeOutput(op, error, true)` | The response the protocol gives the modeled error, with its `smithy.api#httpError` status |
| A test protocol outside the package | It implements the contract with `protocolId` and `serializeOutput` alone |

## Lifecycle and failure
The contract grows by addition only: a later design may add a member or a function, and never changes or removes one, so each landed server protocol keeps its meaning. Every implementor is internal, so an added member reaches each of them in the same pull request.

A server protocol is immutable and safe to share. It owns no connection and no request after a call returns; the response it writes holds its own body. A request that can't be read is a `SerdeError` value inside the server protocols, which `serializeError` writes as the malformed-request error; any other failure becomes the internal failure. Nothing in `smithy.serverprotocol` holds a resource to close.

## Integration
- `smithy-nupp-rewrite-build-server-protocols-base` builds their internal shared base, `smithy.serverbase`, and `smithy-nupp-rewrite-build-server-protocols-impl` the internal server protocols, `smithy.serverprotocols` and `smithy.awsserver`, on this contract, one per client protocol.
- `smithy-nupp-rewrite-design-mock` serves queued outputs through `serializeOutput` and modeled errors through `serializeError`, and the client's own protocol parses the response.
- `smithy-nupp-rewrite-build-aws-mock` hands the mock its server protocols through its one exported function.

## Tests
- `serverprotocoltest/errorRule`: the cases of D1, with a test protocol, in `packages/smithy-serverprotocol/tests/serverprotocoltest.nupp`.
- `serverprotocoltest/frameworkErrors`: the internal failure and malformed-request rows of D1.
- `serverprotocoltest/roundTrip`: a seeded round trip property test of D1: generated modeled error values of a test model, seeded with `-0`, `NaN`, infinity, negative infinity, the largest and smallest value of each number type and a union nested in a union of the same schema, go through `serializeError` and reach the test protocol's `serializeOutput` as the same value.
- `serverprotocoltest/malformed`: generated `SerdeError` values with any path and reason each reach `serializeOutput` as a malformed-request value whose message is the reason and that holds no path.
- `contracttest/aProtocolOutsideThePackageImplementsTheContract`: a test protocol outside the package implements the contract, which runs before the stubs are filled, in `packages/smithy-serverprotocol/tests/contracttest.nupp`.

## Oracles
- Server-side protocol tests: the modeled protocol tests of `smithy-lang/smithy` at `981f95a2cae567752b70749c1f04502c076a7a63`, `smithy-protocol-tests/model` and `smithy-aws-protocol-tests/model`, with `appliesTo` of `server` or absent. They pin D2 for each protocol, and `smithy-nupp-rewrite-build-server-protocols-impl` puts them on the pass list, for the server protocols the architecture's oracle table assigns to the server-protocol build row. This design's task puts no case on a pass list.
- The error rule and the framework errors: no oracle covers them; `## Tests` carries them.
- The local case suites check is not run: there is no `REWRITE_CASES` checkout on this host.

## Commands
- Stub build: `sh scripts/pkg.sh packages/smithy-serverprotocol check`.
- Tests: `sh scripts/pkg.sh packages/smithy-serverprotocol test`.
- Manifests: `sh scripts/bootstrap.sh --verify` and `sh scripts/test-bootstrap.sh`.
- Public surface: `nupp run src/smithy/compat/main.nupp surface --root ../..` from `packages/smithy-compat`.
- Spec checks: `python3 .github/rewrite/check_rewrite_docs.py rewrite --specs specs`.

## Decisions implemented
- AR10.1: one server protocol per client protocol, for a named operation, on this contract.
- AR2.2: `smithy.serverprotocol` is the server side's one public package and a one-way door.
- The architecture's D4: `ServerProtocol` takes the operation schema and the HTTP message.
- The architecture's D8: a server protocol writes modeled error values and framework errors.

## Task order
The error rule needs only the contract and the schemas, so it lands in one phase at the package's level. The server protocols, the mock and the AWS mock build on it in the levels above.

## Breaking changes from previous version
None. The package is new.

<!-- task-graph -->
```mermaid
graph TD
  subgraph phase_smithy_nupp_rewrite_serverprotocol_level_2["smithy-nupp-rewrite-serverprotocol-level-2 Fill the server-protocol stubs"]
    smithy_nupp_rewrite_serverprotocol_error_rule["smithy-nupp-rewrite-serverprotocol-error-rule Implement the error rule"]
  end
  spec_smithy_nupp_rewrite_design_core_schema[["spec smithy-nupp-rewrite-design-core-schema"]]
  spec_smithy_nupp_rewrite_design_http[["spec smithy-nupp-rewrite-design-http"]]
  spec_smithy_nupp_rewrite_design_core_schema --> smithy_nupp_rewrite_serverprotocol_error_rule
  spec_smithy_nupp_rewrite_design_http --> smithy_nupp_rewrite_serverprotocol_error_rule
```
<!-- /task-graph -->

## Tasks
- [ ] `smithy-nupp-rewrite-serverprotocol-level-2` Fill the server-protocol stubs (**PHASE**)
  - [ ] `smithy-nupp-rewrite-serverprotocol-error-rule` Implement the error rule
    - Depends on spec: `smithy-nupp-rewrite-design-core-schema`
    - Depends on spec: `smithy-nupp-rewrite-design-http`
    - Implements: P1.1, P1.2, P2.1, AR10.1, AR2.2, §D1, §D2
    - Replaces every stub body in `packages/smithy-serverprotocol/src/smithy/serverprotocol/init.nupp`, keeping each stub signature.
    - Uses: `smithy.serverprotocol`, `smithy.schema`, `smithy.model`, `smithy.http`
    - Adds `packages/smithy-serverprotocol/tests/serverprotocoltest.nupp`.
    - `serverprotocoltest/errorRule`, `serverprotocoltest/frameworkErrors`, `serverprotocoltest/roundTrip` and `serverprotocoltest/malformed` prove D1 and D2 on a test protocol that uses no codec, as Smithy-Java's `server-core` tests need none; the pre-ready checks pass.
    - Rollback: revert the PR; the stubs stay and still build.
