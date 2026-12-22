# Smithy Nupp rewrite: telemetry design note

The SDK's logger and the attribute rule of its metrics and traces, in `smithy.telemetry`. It answers AR12.3 of `smithy-nupp-rewrite-architecture`: logs and telemetry carry no body, header, credential, signature or full URL, and telemetry has bounded cardinality.

## Requirements
### Requirement T1: One logger
1. SDK code SHALL log through `InternalLogger`, named by `getLogger(name)`, at the six levels of Smithy-Java's `InternalLogger.Level`: trace, debug, info, warn, error and fatal (AR12.3).
2. The application SHALL choose where lines go with one `LogSink`, set by `setLogSink`; with none, warn and above go to standard error (AR12.3).
3. A sink that raises SHALL lose its line and change nothing else: no log call raises, and a call that logs returns what it would without the log (AR12.3).
### Requirement T2: Bounded attributes
1. A metric or trace attribute SHALL keep only the names of `ALLOWED_ATTRIBUTES` with a string value of at most 128 bytes, an integer or a boolean, so no URL, header, body, credential or error text leaves the call under another name (AR12.3).

## Scope
This note owns the `telemetry` area of the architecture's `## Major component contracts` and the `Telemetry` row of `## Components`: the interfaces and the bounded attributes, with no effect on call results. Its package is `smithy.telemetry` at level 0, shared, which imports no other rewrite package. No telemetry code is landed; the package is new.

Out of scope: an OpenTelemetry exporter, a metrics or tracing back end and log formats beyond one line per call.

Not designed here: the metrics and tracing interceptors, which attach to the pipeline as `ClientInterceptor`s as Smithy-Java's `OperationMetricsInterceptor` does and record the call, attempt, serialization, endpoint, identity and signing durations and the payload sizes, each with `allowedAttributes`, which `smithy-nupp-rewrite-design-core-client` designs with the interceptor contract.

## Files
Package: `smithy.telemetry` at `packages/smithy-telemetry/`.

| Path | Holds | Lands with |
| --- | --- | --- |
| `packages/smithy-telemetry/src/smithy/telemetry/init.nupp` | stub, then build | `smithy-nupp-rewrite-design-telemetry`, then `smithy-nupp-rewrite-design-telemetry-code` |
| `packages/smithy-telemetry/tests/telemetrytest.nupp` | tests | `smithy-nupp-rewrite-design-telemetry-code` |
| `packages/smithy-telemetry/nupp.lua`, `packages/smithy-telemetry/surface.json` | manifest, surface | `smithy-nupp-rewrite-design-telemetry` |
| `scripts/depcheck/rules/smithy-telemetry.txt` | rules file, no import | `smithy-nupp-rewrite-design-telemetry` |

`scripts/bootstrap.sh`, `scripts/check-all.sh` and `scripts/test-bootstrap.sh` list the package after `smithy-retry`.

## Symbols and signatures
- `Level` (type): `"trace" | "debug" | "info" | "warn" | "error" | "fatal"`, Smithy-Java's `InternalLogger.Level`.
- `LogSink` (interface): `enabled(name, level): boolean` and `write(name, level, message): nil`, one call per line.
- `setLogSink(sink: LogSink?): nil`: sets the sink every logger writes to; nil restores the default.
- `InternalLogger` (record): `name`; `isEnabled(level)`, `isDebugEnabled()`, `log(level, message, params?)`, and `trace`, `debug`, `info`, `warn`, `error` and `fatal`, each `(message, params?)`.
- `getLogger(name: string): InternalLogger`: Smithy-Java's `InternalLogger.getLogger(String)`.
- `ALLOWED_ATTRIBUTES: {string}`: `service`, `operation`, `attempt`, `outcome`, `retryReason`, `authScheme`.
- `allowedAttributes(attributes): {[string]: any}`: the attributes that keep T2.

## Contracts
### D1: Formatting
A message's each `{}` takes the next parameter's text, as Smithy-Java's `ParameterFormatter`; a `{}` with no parameter left stays, and a parameter with no `{}` is dropped.

| Input | Expected |
| --- | --- |
| `info("attempt {} of {}", {2, 3})` | `attempt 2 of 3` |
| `warn("no params {}")` | `no params {}` |
| `error("extra {}", {"a", "b"})` | `extra a` |
| `debug(...)` with a sink that wants info and above | no `write` call |

### D2: A failing sink
`isEnabled` and `log` call the sink under `pcall`, and `log` formats the message inside it, since a parameter's `__tostring` may raise. A sink whose `enabled` raises counts as not enabled; one whose `write` raises, or a parameter whose `__tostring` raises, loses that line. With no sink set, `isEnabled` is false below warn and true from warn up.

| Input | Expected |
| --- | --- |
| A sink whose `write` raises, and a call that logs twice and returns `"the output"` | The call returns `"the output"`, and no error reaches it |

### D3: The allow list
| Input | Expected |
| --- | --- |
| The six allowed names with short values, and `url`, `header`, `body`, `error` and `ratio = 0.5` | the six allowed names only |
| `{operation = <a 129-byte string>}`, `{service = {"Slice"}}` or `{attempt = 1.5}` | `{}` |

## Lifecycle and failure
A logger holds only its name, so it has no close and no owner. The sink is module state, set once by the application at start-up; a test that sets one restores the default with `setLogSink(nil)`. No function of the package raises.

## Integration
`smithy.client` imports `smithy.telemetry`, as its `## Levels` row says, and its interceptors pass every attribute through `allowedAttributes`. `smithy.retry` and the other level 0 and 1 packages don't import it.

## Tests
- `telemetrytest/loggersWriteFormattedLinesAtEnabledLevels`: D1 and every level method.
- `telemetrytest/aFailingSinkChangesNoCallResult`: D2.
- `telemetrytest/aRaisingParameterLosesOnlyItsLine`: D2's raising `__tostring`.
- `telemetrytest/theDefaultSinkWantsWarnAndAbove`: T1.2.
- `telemetrytest/attributesKeepOnlyTheAllowList`: D3.
- Covers AR12.3 (logs): `smithy-nupp-rewrite-design-telemetry-code`, `telemetrytest/aFailingSinkChangesNoCallResult`.
- Covers AR12.3 (attributes): `smithy-nupp-rewrite-design-telemetry-code`, `telemetrytest/attributesKeepOnlyTheAllowList`.

## Oracles
No oracle case reaches telemetry. The reference is Smithy-Java at `98f5aad`: `logging/src/main/java/software/amazon/smithy/java/logging/InternalLogger.java` and `ParameterFormatter.java` for the logger, and `client/client-metrics-otel/src/main/java/software/amazon/smithy/java/client/metrics/otel/OperationMetricsInterceptor.java` for the attributes a metric carries.

## Commands
- `sh scripts/pkg.sh smithy-telemetry check` and `sh scripts/pkg.sh smithy-telemetry test`
- `sh scripts/depcheck/run.sh`

## Decisions implemented
- One sink in place of Smithy-Java's search for Log4j 2, SLF4J, JCL and the JDK logger: Nupp has no logging library to find, so the application sets the sink.
- `isEnabled(level)` with `isDebugEnabled()`, in place of one `is<Level>Enabled` per level: the level is a value here, and the debug form is the one SDK code calls.
- The allow list names `service` and `operation` for Smithy-Java's `rpc.service` and `rpc.method`, and `outcome` for its `error` attribute, which holds an exception class name: an outcome is a fixed set of values, and a class name would carry error text.

## Task order
`smithy-nupp-rewrite-design-telemetry` lands the stubs, then `smithy-nupp-rewrite-design-telemetry-code` the bodies and tests.

## Breaking changes from previous version
None: the package is new.

## Open items
1. The metrics and tracing interceptors, as `Not designed here:` says, go to `smithy-nupp-rewrite-design-core-client`.
