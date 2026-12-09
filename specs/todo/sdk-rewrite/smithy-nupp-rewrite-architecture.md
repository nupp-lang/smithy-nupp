---
projected: true
---

# Smithy Nupp architecture

This projected spec is the public, normative form of the accepted r2 target
architecture. It preserves the historical architecture record at SHA-256
`6fc137f24c9c6192b28ccd5338efcae5d6e026bb543e5f8d9ebfcb4cafc5a02a`
and its human approval at SHA-256
`c63430c6cdcdda6d2b3759bcd11c32ee77a110cf4fad29344b284f96b0628c27`
without depending on the retired private tracker. The public continuation base
is `nupp-lang/smithy-nupp@cbaaad53bf59fb791eac32e0d473d7fd24f3eaa3`.

## Requirements

### Requirement AR1: Preserve the accepted r2 architecture

1. The rewrite SHALL retain the accepted r2 component boundaries,
   dependencies, runtime roles, endpoint roles, schema extensions, flows,
   decisions, and quality gates (A1–A13, C1–C14).
2. Later changes SHALL revise this spec and the normative r2 record instead of
   making architecture decisions inside an implementation PR.

### Requirement AR2: Keep implementation language native

1. The runtime and authoritative generator SHALL be written in Nupp and the
   generator SHALL emit Nupp.
2. Smithy-Java SHALL remain a structural reference and never a host
   dependency.

### Requirement AR3: Keep one shared capability model

1. Generated and dynamic operations SHALL use the same schemas, codecs,
   HTTP bindings, endpoint semantics, retry, auth, transport, errors, and
   `ClientPipeline.execute` path.

### Requirement AR4: Preserve schema, binding, and endpoint contracts

1. Runtime and generated schemas SHALL use the same typed trait and extension
   keys.
2. HTTP binding SHALL own separate member-route and operation-binding
   extensions and SHALL wrap body codecs.
3. Generated endpoint resolution SHALL use validated deterministic bytecode;
   dynamic resolution SHALL use the direct decision tree with matching
   provider registration and result semantics.

### Requirement AR5: Land phases independently

1. Every implementation phase SHALL land in its own pull request in dependency
   order and pass `Smithy Nupp`.
2. The projected graph SHALL skip t01 through t08b, begin implementation at
   t09b, checkpoint the completed dynamic vertical segment after t16b, and
   generate the t17b–t18b completion spec only after that checkpoint passes.

### Requirement AR6: Preserve floor and validation policy

1. All code SHALL build with Nupp compiler commit `6fd533a0bd2ab333ea1b4122627714e64002135b` on the
   arm64 floor hosts in the assignment.
2. The integrated result SHALL pass tests, compatibility, floor,
   architecture, behavior, performance, packaging, and release-gate
   validation before preview publication.

## Scope

This is an existing-target continuation of a greenfield Smithy client SDK.
The tracker and implementation repository are both `nupp-lang/smithy-nupp`.
The cutover preserves the accepted architecture and completed phases while
retiring the private control repository and its orchestration bridge.

## Implementation language

All runtime, model, schema, codec, binding, endpoint, client, transport,
provider, conformance, and generator packages are Nupp. The generator emits
Nupp source. Smithy-Java and Smithy-PHP provide structural and portability
evidence only.

## Platform floor

The compiler is pinned to `6fd533a0bd2ab333ea1b4122627714e64002135b`. CI runs Ubuntu 24.04 arm64;
the pinned local toolchain supports macOS arm64. `bin/nupp`,
`packages/smithy-compat`, and `nupp.pin.json` enforce the pin. Each phase runs
its package commands and the `Smithy Nupp` CI check.

## Compatibility policy

Smithy Nupp is pre-GA and has no legacy SDK. The shared runtime, generated
service clients, generator, and plugin surfaces are separate versioning units
within the repository. Generated clients use the shared runtime contracts
rather than copying policy. Operations, optional members, modeled errors,
enum values, union variants, and extension methods preserve unknown or future
values through the schema/value and generated-model policies in the accepted
r2 record. `smithy.compat` owns pin, format, surface, and boundary checks.

## Breaking changes from previous version

None. There is no previous Smithy Nupp SDK.

## Repositories and packages

`nupp-lang/smithy-nupp` contains `smithy.model`, `smithy.schema`,
`smithy.http`, `smithy.codec`, `smithy.binding`, `smithy.endpoints`,
`smithy.client`, `smithy.dynamic`, `smithy.transport`, `smithy.aws`,
`smithy.endpointcompiler`, `smithy.codegen`, `smithy.compat`,
`smithy.conformance`, and the generated `example.slice` service.

## Components

The packages above implement the exact component contracts in the normative
r2 architecture. Public entry points include `ModelLoader`, `SchemaRegistry`,
`Documents`, `JsonCodec`, `RestJson1Protocol`, `ClientPipeline`,
`DecisionTreeEndpointResolver`, `BytecodeEndpointResolver`,
`NuppHttpTransport`, `DynamicClient`, and the generated `SliceClient`.
Provider packages depend on generic runtime interfaces; generic runtime
packages do not depend on AWS providers or generated services.

## Dependency direction

The dependency chain is model to schema to HTTP/endpoint foundations to
codec/binding to client pipeline, with transport and AWS provider adapters
outside the generic core. Dynamic and generated clients consume the same
runtime. Code generation consumes model/schema contracts and emits service
code that delegates to them.

## Runtime schemas

`smithy.schema` owns interned shape identity, traits, member and operation
schemas, recursive graphs, `SchemaRegistry`, `TraitKey<T>`,
`SchemaExtensionKey<T>`, `Value`, and schema-carrying `Document` values.
Loaded and generated schemas use identical lookup and validation paths.

## Schema extensions and HTTP bindings

Codecs own named schema extensions. HTTP binding owns separate member-route
and operation-binding extensions and request/response wrappers around body
serialization. Labels, query values, headers, prefix headers, payloads, and
status are routed by binding metadata; structured bodies remain codec-owned.

## Endpoint resolution

Generated clients compile rulesets through CFG and optimized BDD form into
deterministic versioned bytecode evaluated by a bounded evaluator. Dynamic
clients use the direct decision tree. Both use explicit provider-function
registration, the same context sources, and one endpoint result containing
URL, headers, and properties.

## Client pipeline and runtime roles

`ClientPipeline.execute` is the only operation execution path. It owns
invocation and attempt state, interceptor ordering, endpoint resolution,
auth selection, identity resolution, signing, transport, response
deserialization, retry-token lifecycle, error projection, and bounded
telemetry. Generated and dynamic clients construct `ClientCall` values for
that path.

## Transport

`smithy.http` owns messages, bodies, checksums, transfer state, and disposal.
`smithy.transport` contains the `io.http` adapter, connection admission,
pooling, timeouts, cancellation, proxy handling, redirects policy, streaming,
and response cleanup. It never retries independently of the client pipeline.

## Invocation model

The primary API is Nupp-native and suspendable where transport I/O requires
it. Bounded concurrency and cancellation reuse the same pipeline and enforce
backpressure. No sync, async, generated, or dynamic path defines separate
protocol, retry, endpoint, auth, or error semantics.

## Code generation

`smithy.codegen` directs deterministic phases for symbol resolution, schemas,
records, unions, enums, errors, clients, configuration, and operation
descriptors. Generated files are authoritative outputs and are changed
through the generator. No Java, JVM, or Gradle host is part of generation.

## Major component contracts

The component specs assign these 30 areas exactly once at the uniform depth in
the accepted r2 record: `model-ingestion`, `codegen-orchestration`,
`symbol-type-dependency-resolution`, `runtime-schemas`, `runtime-values`,
`generated-models-errors`, `codec-primitives`, `protocol-implementations`,
`http-bindings-schema-extensions`, `http-message-primitives`,
`streaming-event-streams-checksums`, `http-transport`,
`client-configuration`, `client-execution-pipeline`, `async-concurrency`,
`retries-timeouts`, `identity-credentials`, `auth-signing`,
`endpoint-resolution`, `error-handling`, `telemetry`,
`generated-service-clients`, `dynamic-clients`, `pagination`, `waiters`,
`aws-shared-behavior`, `service-customizations`, `packaging-distribution`,
`compatibility-migration`, `testing-conformance`. The vertical-segment
continuation owns every area except `generated-service-clients` and
`compatibility-migration`; the post-checkpoint completion spec owns those two.
The landed t01–t07b spec records historical foundation work without creating a
second full-area owner.

## Smithy-Java reference mappings

The normative r2 record maps each structural area to concrete Smithy-Java
modules, paths, and symbols, with Smithy-PHP portability evidence. Nupp uses
its own records, protocols, suspendable functions, immutable snapshots, and
module layout rather than literal Java mechanisms.

## Idiom profile

Nupp modules follow path-derived names, explicit include roots, records and
protocols for data and interfaces, deterministic immutable snapshots, and
explicit cleanup. Root scripts use strict POSIX shell. Formatting is enforced
with StyLua where Lua manifests are generated.

## Flows

Dependency flow is model → schema → HTTP/endpoint → codec/binding → client,
with provider and generated layers outside the core. Operation flow is
client call → pipeline → endpoint → auth/identity/signing → transport →
binding/codec → modeled result or `SdkError`. Model-codegen flow is Smithy
AST → `ModelLoader` → `SchemaRegistry` → symbol/type resolution → generated
Nupp. Lifecycle flow closes attempt bodies and transports exactly once.
Migration flow is one independently reviewed phase and one rollback boundary
at a time.

## Decisions

The accepted decisions are: Nupp-native runtime and generator; one shared
pipeline; schema-first serde; binding wrappers around codecs; deterministic
endpoint bytecode plus dynamic decision-tree fallback; one contained native
transport adapter; immutable client configuration; shared generated/dynamic
runtime policy; and phase-sized pull requests. Rejected alternatives and
validation are recorded in the normative r2 architecture.

## Quality gates

Required gates cover deterministic model/schema behavior, generated/runtime
parity, endpoint vectors and differential checks, malformed input and
bytecode, retry/auth/transport lifecycle, cancellation and saturation,
redaction, public-surface snapshots, dependency direction, package builds,
clean generation, latency/allocation/retained-memory baselines, and preview
release review.

## Migration increments

t01 through t08b are landed at `cbaaad53bf59fb791eac32e0d473d7fd24f3eaa3`.
The vertical-segment continuation lands t09b through t16b in order, one phase
per PR. The segment checkpoint then assesses that landed dynamic path. Only
after it passes does a child-spec task generate the t17b–t18b completion
spec. Integration records the final destination commit before the validation
lanes begin.

## Segment

The vertical segment is t01 through t16b. Destination PRs #2, #4, #7, #8,
#15, #17, #19, and #23 provide the landed foundation through t08b; the continuation
then adds HTTP bindings, the shared client
pipeline, configuration and errors, native transport, AWS provider behavior,
endpoint compilation, generator preparation, and `DynamicClient`.

It exercises major component areas from model ingestion through dynamic
clients, reference mappings R1–R7, the operation-pipeline, interceptor,
retry, auth, configuration, error, telemetry, transport, identity, signing,
codegen, and dynamic-client roles, every endpoint role, and both HTTP binding
schema extensions. The checkpoint runs architecture and behavior scopes for
model loading, schemas and values, endpoint resolution, protocol and binding,
pipeline and retry, auth and identity, transport lifecycle, configuration and
errors, and dynamic invocation.

The segment's stricter criteria are:

- the compiler remains `6fd533a0bd2ab333ea1b4122627714e64002135b`;
- a runtime-loaded `example.slice` model invokes GetItem end to end through
  `DynamicClient`, `ClientPipeline`, restJson1, endpoint resolution, auth
  selection, and `ScriptedTransport`;
- every t01–t16b destination PR and the checkpointed destination commit have
  a passing `Smithy Nupp` result;
- before t16b starts, a manual prerequisite records a reviewed SCP revision
  with a `nupp` backend, a pinned CI-consumable assessment tool, and the exact
  offline segment scopes or leaves; t16b then adds that behavioral build to
  the existing `Smithy Nupp` job and retains its JSON and TAP results on every
  outcome;
- the checkpoint records every claimed architecture item as satisfied and
  every other item as out of scope with a reason; and
- the selected behavior report has no `FAIL`, `ERROR`, or `XPASS`, with every
  `XFAIL` and `UNSUPPORTED` disposition explained by the compatibility policy.

## Component specs

| Spec | Area | Repository | Major component ownership | Requirements |
| --- | --- | --- | --- | --- |
| `smithy-nupp-rewrite-design-segment` | Completed foundation history | `nupp-lang/smithy-nupp` | Records the t01–t07b foundation slice; full-area ownership is assigned to the two executable specs below | AR1–AR6 |
| `smithy-nupp-rewrite-design-continuation` | Landed t08b plus remaining t09b–t16b vertical segment | `nupp-lang/smithy-nupp` | Every area listed above except `generated-service-clients` and `compatibility-migration` | AR1–AR6 |
| `smithy-nupp-rewrite-design-completion` | Post-checkpoint t17b–t18b completion | `nupp-lang/smithy-nupp` | `generated-service-clients`, `compatibility-migration` | AR1–AR6 |

## Rollback

Each phase is one squash-merged PR and uses the rollback procedure in its
design section. A cutover rollback closes the projected task issues and
reverts only cutover metadata; it does not erase landed SDK code or accepted
r2 records.

## Open decisions

None at cutover. A new architecture choice, platform-floor change, live AWS
validation, cost-bearing benchmark, or publication action requires a
reviewed spec revision or the manual release issue.

## Tasks

- [x] `smithy-nupp-rewrite-design-segment` Import the completed segment design (AR1, AR2, AR4, AR5)
  - Writes spec: `specs/done/sdk-rewrite/smithy-nupp-rewrite-design-segment.md`
  - The projected segment spec records t01 through t07b and their landed evidence.
- [x] `smithy-nupp-rewrite-design-continuation` Import the vertical-segment phases (AR1, AR2, AR3, AR4, AR5, AR6)
  - Writes spec: `specs/todo/sdk-rewrite/smithy-nupp-rewrite-design-continuation.md`
  - The projected continuation spec records landed t08b and opens t09b through t16b.
- [ ] `smithy-nupp-rewrite-segment-checkpoint` Check the landed vertical segment
  - Depends on spec: `smithy-nupp-rewrite-design-segment`
  - Depends on spec: `smithy-nupp-rewrite-design-continuation`
  - `rewrites/smithy-nupp-rewrite/validation/segment.md` records the exact destination commit after t16b and its passing `Smithy Nupp` result.
  - The report links an `assess-sdk-architecture` vertical-segment checkpoint and an `assess-sdk-behavior` report for every scope named in `## Segment`.
  - Every claimed architecture item is satisfied; every other item is out of scope with a reason; no selected behavior has `FAIL`, `ERROR`, or `XPASS`; and every `XFAIL` or `UNSUPPORTED` has its recorded reason.
  - The report proves a runtime-loaded GetItem operation executes end to end through `DynamicClient` and `ClientPipeline` over `ScriptedTransport`.
- [ ] `smithy-nupp-rewrite-design-completion` Write the post-checkpoint completion spec (AR1, AR2, AR3, AR4, AR5, AR6)
  - Writes spec: `specs/todo/sdk-rewrite/smithy-nupp-rewrite-design-completion.md`
  - The spec projects accepted r2 phases t17b and t18b, in that order and in separate destination pull requests, with `repo: nupp-lang/smithy-nupp` and `share: true`.
  - It preserves the reviewed generated path `services/slice/build/generated/slice/example/slice`, consumes the t15b `ClientGenerator`, `FeatureSupport`, and `services/slice/codegen.json` without redefining them, and keeps the generated-versus-loaded parity suites in t17b.
  - t17b composes the t11 provider-neutral TransportFactory with the t12 NuppHttpTransport constructor inside the generated service configuration layer, adds `../../packages/smithy-transport/src` to the generated slice include roots through scripts/bootstrap.sh with a scripts/test-bootstrap.sh assertion, regenerates services/slice/nupp.lua rather than editing it by hand, and passes that factory to ConfigSourceLoader.resolve without adding a smithy.transport import to smithy.client.
  - t17b modifies `packages/smithy-client/tests/errorsurfacetest.nupp` and the generated-slice test roots so `modeledErrorImplementsServiceError` checks generated `ItemNotFound` only after that type exists.
  - t17b adds the generated-versus-dynamic benchmark variant to `packages/smithy-dynamic/bench/dynamic.bench.nupp` and refreshes `dynamic.baseline.json` in the same reviewed change.
  - The spec includes every file, symbol, algorithm, lifecycle rule, test, command, rollback, one-way door, and phase amendment required by the accepted r2 records, and the rewrite-docs check passes.
- [ ] `smithy-nupp-rewrite-integration` Record the integrated destination commit
  - Depends on spec: `smithy-nupp-rewrite-design-segment`
  - Depends on spec: `smithy-nupp-rewrite-design-continuation`
  - Depends on spec: `smithy-nupp-rewrite-design-completion`
  - `rewrites/smithy-nupp-rewrite/validation/integration.md` records the final `nupp-lang/smithy-nupp` default-branch commit after t18b and that commit's `Smithy Nupp` result.
