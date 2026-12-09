---
projected: true
repo: nupp-lang/smithy-nupp
share: true
---

# Smithy Nupp continuation design

This projected component spec imports the accepted r2 design and
implementation-plan records into Avoozl-native task form. The source plan is
`build/sdk-rewrite/smithy-nupp/rewrite-smithy-nupp-2026-11-29/planning/implementation-plan-r2/deliverable.md` at SHA-256 `a1b8648019f656955d03d2d1186290cf5dd20d1f500a60e5288357af59120e3b`. The spec changes orchestration,
not the accepted architecture.

## Requirements

### Requirement CR1: Preserve the accepted architecture

1. The implementation SHALL follow the accepted r2 architecture at
   `build/sdk-rewrite/smithy-nupp/rewrite-smithy-nupp-2026-11-29/architecture/target-architecture-r2/deliverable.md` with SHA-256 `6fc137f24c9c6192b28ccd5338efcae5d6e026bb543e5f8d9ebfcb4cafc5a02a` (AR1, AR2, AR3).
2. It SHALL keep one Nupp-native runtime and authoritative Nupp code
   generator; Smithy-Java remains a reference implementation, not a host
   dependency (AR2).

### Requirement CR2: Preserve accepted component designs

1. Each phase SHALL implement the files, symbols, algorithms, lifecycle,
   tests, and commands in its numbered design section below (AR3, AR4).
2. The following accepted r2 component records are normative:

- `build/sdk-rewrite/smithy-nupp/rewrite-smithy-nupp-2026-11-29/design/design-foundation-r2/deliverable.md` at SHA-256 `ca91bad564e46ede7c190f9e169d3ff4879ca7788a356eba5d1b12129b74172e`
- `build/sdk-rewrite/smithy-nupp/rewrite-smithy-nupp-2026-11-29/design/design-models-r2/deliverable.md` at SHA-256 `da5d7007e51e66e7f47beb4528f8a4d9327604358eb738c710173f1db9106edb`
- `build/sdk-rewrite/smithy-nupp/rewrite-smithy-nupp-2026-11-29/design/design-pipeline-r2/deliverable.md` at SHA-256 `0a252de834e45b17db1efac8c666ad314d3763beb1e0342f017302f5db5d140d`
- `build/sdk-rewrite/smithy-nupp/rewrite-smithy-nupp-2026-11-29/design/design-transport-r2/deliverable.md` at SHA-256 `2479a742b429922f379a86107399d30c54d69df36adb449f1fbd67b972b46564`
- `build/sdk-rewrite/smithy-nupp/rewrite-smithy-nupp-2026-11-29/design/design-compatibility-r2/deliverable.md` at SHA-256 `bb2bc7df7f03608cf718c9239e4206d237e327b89a4f7ff7f8d077a584633bbe`

### Requirement CR3: Preserve the platform floor

1. Every phase SHALL build with Nupp compiler commit `6fd533a0bd2ab333ea1b4122627714e64002135b` on
   the arm64 hosts in the assignment and SHALL not introduce a JVM-hosted
   generator (AR2, AR6).

### Requirement CR4: Keep each phase independently reviewable

1. Every phase SHALL land in its own pull request and SHALL leave the
   destination CI check `Smithy Nupp` green (AR5).
2. A phase SHALL build only on destination commit `cbaaad53bf59fb791eac32e0d473d7fd24f3eaa3` or
   work merged by an earlier phase in this spec (AR5).


## Scope

This continuation records landed t08b and carries the remaining vertical
segment from t09b through t16b:
codec and protocol, HTTP binding, client pipeline, configuration and errors,
native transport, AWS provider behavior, endpoint compilation, code
generation, and a runtime-loaded dynamic operation end to end. It owns the
accepted major component areas except `generated-service-clients` and
`compatibility-migration`; those two areas remain for the post-checkpoint
completion spec.

The destination is `nupp-lang/smithy-nupp`. The runtime and generator remain
Nupp-native. This spec uses the accepted r2 architecture, five accepted
component designs, and the exact phase records below.

## Files

| Path | Holds | Lands with |
| --- | --- | --- |
| `packages/smithy-codec/src/smithy/codec/init.nupp` | build | `smithy-nupp-rewrite-t08b-codec-protocol` |
| `packages/smithy-codec/src/smithy/codec/codec.nupp` | build | `smithy-nupp-rewrite-t08b-codec-protocol` |
| `packages/smithy-codec/src/smithy/codec/json.nupp` | build | `smithy-nupp-rewrite-t08b-codec-protocol` |
| `packages/smithy-codec/src/smithy/protocol/init.nupp` | build | `smithy-nupp-rewrite-t08b-codec-protocol` |
| `packages/smithy-codec/src/smithy/protocol/protocol.nupp` | build | `smithy-nupp-rewrite-t08b-codec-protocol` |
| `packages/smithy-codec/src/smithy/protocol/restjson1.nupp` | build | `smithy-nupp-rewrite-t08b-codec-protocol` |
| `packages/smithy-codec/src/smithy/protocol/registry.nupp` | build | `smithy-nupp-rewrite-t08b-codec-protocol` |
| `packages/smithy-codec/bench/jsoncodec.bench.nupp` | oracle | `smithy-nupp-rewrite-t08b-codec-protocol` |
| `packages/smithy-codec/tests/jsoncodectest.nupp` | oracle | `smithy-nupp-rewrite-t08b-codec-protocol` |
| `packages/smithy-codec/tests/restjson1test.nupp` | oracle | `smithy-nupp-rewrite-t08b-codec-protocol` |
| `packages/smithy-codec/tests/registrytest.nupp` | oracle | `smithy-nupp-rewrite-t08b-codec-protocol` |
| `packages/smithy-binding/src/smithy/binding/init.nupp` | build | `smithy-nupp-rewrite-t09b-http-binding` |
| `packages/smithy-binding/src/smithy/binding/extensions.nupp` | build | `smithy-nupp-rewrite-t09b-http-binding` |
| `packages/smithy-binding/src/smithy/binding/uri.nupp` | build | `smithy-nupp-rewrite-t09b-http-binding` |
| `packages/smithy-binding/src/smithy/binding/serializer.nupp` | build | `smithy-nupp-rewrite-t09b-http-binding` |
| `packages/smithy-binding/src/smithy/binding/deserializer.nupp` | build | `smithy-nupp-rewrite-t09b-http-binding` |
| `packages/smithy-binding/src/smithy/binding/binding.nupp` | build | `smithy-nupp-rewrite-t09b-http-binding` |
| `packages/smithy-binding/tests/extensiontest.nupp` | oracle | `smithy-nupp-rewrite-t09b-http-binding` |
| `packages/smithy-binding/tests/serializertest.nupp` | oracle | `smithy-nupp-rewrite-t09b-http-binding` |
| `packages/smithy-binding/tests/deserializertest.nupp` | oracle | `smithy-nupp-rewrite-t09b-http-binding` |
| `packages/smithy-binding/tests/uritest.nupp` | oracle | `smithy-nupp-rewrite-t09b-http-binding` |
| `packages/smithy-client/src/smithy/client/init.nupp` | build | `smithy-nupp-rewrite-t10b-client-pipeline` |
| `packages/smithy-client/src/smithy/client/call.nupp` | build | `smithy-nupp-rewrite-t10b-client-pipeline` |
| `packages/smithy-client/src/smithy/client/context.nupp` | build | `smithy-nupp-rewrite-t10b-client-pipeline` |
| `packages/smithy-client/src/smithy/client/interceptor.nupp` | build | `smithy-nupp-rewrite-t10b-client-pipeline` |
| `packages/smithy-client/src/smithy/client/retry.nupp` | build | `smithy-nupp-rewrite-t10b-client-pipeline` |
| `packages/smithy-client/src/smithy/client/classify.nupp` | build | `smithy-nupp-rewrite-t10b-client-pipeline` |
| `packages/smithy-client/src/smithy/client/auth.nupp` | build | `smithy-nupp-rewrite-t10b-client-pipeline` |
| `packages/smithy-client/src/smithy/client/config.nupp` | build | `smithy-nupp-rewrite-t10b-client-pipeline` |
| `packages/smithy-client/src/smithy/client/configkeys.nupp` | build | `smithy-nupp-rewrite-t10b-client-pipeline` |
| `packages/smithy-client/src/smithy/client/configerror.nupp` | build | `smithy-nupp-rewrite-t10b-client-pipeline` |
| `packages/smithy-client/src/smithy/client/redaction.nupp` | build | `smithy-nupp-rewrite-t10b-client-pipeline` |
| `packages/smithy-client/src/smithy/client/errors.nupp` | build | `smithy-nupp-rewrite-t10b-client-pipeline` |
| `packages/smithy-client/src/smithy/client/telemetry.nupp` | build | `smithy-nupp-rewrite-t10b-client-pipeline` |
| `packages/smithy-client/src/smithy/client/pipeline.nupp` | build | `smithy-nupp-rewrite-t10b-client-pipeline` |
| `packages/smithy-client/src/smithy/client/runtime.nupp` | build | `smithy-nupp-rewrite-t10b-client-pipeline` |
| `packages/smithy-client/src/smithy/client/concurrency.nupp` | build | `smithy-nupp-rewrite-t10b-client-pipeline` |
| `packages/smithy-client/tests/helpers/scriptedtransport.nupp` | oracle | `smithy-nupp-rewrite-t10b-client-pipeline` |
| `packages/smithy-client/bench/pipeline.bench.nupp` | oracle | `smithy-nupp-rewrite-t10b-client-pipeline` |
| `packages/smithy-client/tests/pipelinetest.nupp` | oracle | `smithy-nupp-rewrite-t10b-client-pipeline` |
| `packages/smithy-client/tests/retrytest.nupp` | oracle | `smithy-nupp-rewrite-t10b-client-pipeline` |
| `packages/smithy-client/tests/classifytest.nupp` | oracle | `smithy-nupp-rewrite-t10b-client-pipeline` |
| `packages/smithy-client/tests/authtest.nupp` | oracle | `smithy-nupp-rewrite-t10b-client-pipeline` |
| `packages/smithy-client/tests/configtest.nupp` | oracle | `smithy-nupp-rewrite-t10b-client-pipeline` |
| `packages/smithy-client/tests/errortest.nupp` | oracle | `smithy-nupp-rewrite-t10b-client-pipeline` |
| `packages/smithy-client/tests/telemetrytest.nupp` | oracle | `smithy-nupp-rewrite-t10b-client-pipeline` |
| `packages/smithy-client/tests/lifecycletest.nupp` | oracle | `smithy-nupp-rewrite-t10b-client-pipeline` |
| `packages/smithy-client/tests/concurrencytest.nupp` | oracle | `smithy-nupp-rewrite-t10b-client-pipeline` |
| `packages/smithy-client/src/smithy/client/options.nupp` | build | `smithy-nupp-rewrite-t11b-client-configuration-errors` |
| `packages/smithy-client/src/smithy/client/configkeys.nupp` | build | `smithy-nupp-rewrite-t11b-client-configuration-errors` |
| `packages/smithy-client/src/smithy/client/configerror.nupp` | build | `smithy-nupp-rewrite-t11b-client-configuration-errors` |
| `packages/smithy-client/src/smithy/client/sharedconfig.nupp` | build | `smithy-nupp-rewrite-t11b-client-configuration-errors` |
| `packages/smithy-client/src/smithy/client/configsources.nupp` | build | `smithy-nupp-rewrite-t11b-client-configuration-errors` |
| `packages/smithy-client/src/smithy/client/configreport.nupp` | build | `smithy-nupp-rewrite-t11b-client-configuration-errors` |
| `packages/smithy-client/src/smithy/client/serviceerror.nupp` | build | `smithy-nupp-rewrite-t11b-client-configuration-errors` |
| `packages/smithy-client/tests/helpers/scriptedtransportfactory.nupp` | oracle | `smithy-nupp-rewrite-t11b-client-configuration-errors` |
| `packages/smithy-client/tests/configsourcestest.nupp` | oracle | `smithy-nupp-rewrite-t11b-client-configuration-errors` |
| `packages/smithy-client/tests/sharedconfigtest.nupp` | oracle | `smithy-nupp-rewrite-t11b-client-configuration-errors` |
| `packages/smithy-client/tests/publicredactiontest.nupp` | oracle | `smithy-nupp-rewrite-t11b-client-configuration-errors` |
| `packages/smithy-client/tests/errorsurfacetest.nupp` | oracle | `smithy-nupp-rewrite-t11b-client-configuration-errors` |
| `packages/smithy-client/bench/config.bench.nupp` | oracle | `smithy-nupp-rewrite-t11b-client-configuration-errors` |
| `packages/smithy-client/bench/config.baseline.json` | oracle | `smithy-nupp-rewrite-t11b-client-configuration-errors` |
| `packages/smithy-client/src/smithy/client/init.nupp` | build | `smithy-nupp-rewrite-t11b-client-configuration-errors` |
| `packages/smithy-transport/src/smithy/transport/init.nupp` | build | `smithy-nupp-rewrite-t12b-native-transport` |
| `packages/smithy-transport/src/smithy/transport/adapter.nupp` | build | `smithy-nupp-rewrite-t12b-native-transport` |
| `packages/smithy-transport/src/smithy/transport/admission.nupp` | build | `smithy-nupp-rewrite-t12b-native-transport` |
| `packages/smithy-transport/src/smithy/transport/body.nupp` | build | `smithy-nupp-rewrite-t12b-native-transport` |
| `packages/smithy-transport/src/smithy/transport/errors.nupp` | build | `smithy-nupp-rewrite-t12b-native-transport` |
| `packages/smithy-transport/src/smithy/transport/native.nupp` | build | `smithy-nupp-rewrite-t12b-native-transport` |
| `packages/smithy-transport/tests/helpers/loopback.nupp` | oracle | `smithy-nupp-rewrite-t12b-native-transport` |
| `packages/smithy-transport/tests/redirecttest.nupp` | oracle | `smithy-nupp-rewrite-t12b-native-transport` |
| `packages/smithy-transport/tests/cancellationtest.nupp` | oracle | `smithy-nupp-rewrite-t12b-native-transport` |
| `packages/smithy-transport/tests/pooltest.nupp` | oracle | `smithy-nupp-rewrite-t12b-native-transport` |
| `packages/smithy-transport/tests/lifecycletest.nupp` | oracle | `smithy-nupp-rewrite-t12b-native-transport` |
| `packages/smithy-transport/tests/suspensiontest.nupp` | oracle | `smithy-nupp-rewrite-t12b-native-transport` |
| `packages/smithy-transport/tests/errormaptest.nupp` | oracle | `smithy-nupp-rewrite-t12b-native-transport` |
| `packages/smithy-transport/bench/transport.bench.nupp` | oracle | `smithy-nupp-rewrite-t12b-native-transport` |
| `packages/smithy-aws/src/smithy/aws/init.nupp` | build | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/src/smithy/aws/signing/canonical.nupp` | build | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/src/smithy/aws/signing/sigv4.nupp` | build | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/src/smithy/aws/signing/keys.nupp` | build | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/src/smithy/aws/signing/skew.nupp` | build | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/src/smithy/aws/auth/sigv4scheme.nupp` | build | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/src/smithy/aws/identity/credentials.nupp` | build | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/src/smithy/aws/identity/static.nupp` | build | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/src/smithy/aws/identity/env.nupp` | build | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/src/smithy/aws/identity/profile.nupp` | build | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/src/smithy/aws/identity/chain.nupp` | build | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/src/smithy/aws/identity/cache.nupp` | build | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/src/smithy/aws/endpoints/functions.nupp` | build | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/src/smithy/aws/endpoints/partitions.nupp` | build | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/src/smithy/aws/endpoints/builtins.nupp` | build | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/src/smithy/aws/protocol/restjson1.nupp` | build | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/src/smithy/aws/defaults.nupp` | build | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/src/smithy/aws/useragent.nupp` | build | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/src/smithy/aws/invocation.nupp` | build | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/src/smithy/aws/interceptors.nupp` | build | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/src/smithy/aws/retry.nupp` | build | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/src/smithy/aws/checksums.nupp` | build | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/src/smithy/aws/plugin.nupp` | build | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/tests/sigv4test.nupp` | oracle | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/tests/canonicaltest.nupp` | oracle | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/tests/skewtest.nupp` | oracle | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/tests/credentialstest.nupp` | oracle | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/tests/cachetest.nupp` | oracle | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/tests/endpointstest.nupp` | oracle | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/tests/restjson1test.nupp` | oracle | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/tests/defaultstest.nupp` | oracle | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/tests/retrytest.nupp` | oracle | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/tests/boundarytest.nupp` | oracle | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/tests/networktest.nupp` | oracle | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/tests/fixtures/sigv4/README.md` | oracle | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-aws/bench/sign.bench.nupp` | oracle | `smithy-nupp-rewrite-t13b-aws-provider` |
| `packages/smithy-endpoint-compiler/src/smithy/endpointcompiler/init.nupp` | build | `smithy-nupp-rewrite-t14b-endpoint-compiler` |
| `packages/smithy-endpoint-compiler/src/smithy/endpointcompiler/compiler.nupp` | build | `smithy-nupp-rewrite-t14b-endpoint-compiler` |
| `packages/smithy-endpoint-compiler/src/smithy/endpointcompiler/cfg.nupp` | build | `smithy-nupp-rewrite-t14b-endpoint-compiler` |
| `packages/smithy-endpoint-compiler/src/smithy/endpointcompiler/bdd.nupp` | build | `smithy-nupp-rewrite-t14b-endpoint-compiler` |
| `packages/smithy-endpoint-compiler/src/smithy/endpointcompiler/sifting.nupp` | build | `smithy-nupp-rewrite-t14b-endpoint-compiler` |
| `packages/smithy-endpoint-compiler/src/smithy/endpointcompiler/reversal.nupp` | build | `smithy-nupp-rewrite-t14b-endpoint-compiler` |
| `packages/smithy-endpoint-compiler/src/smithy/endpointcompiler/emit.nupp` | build | `smithy-nupp-rewrite-t14b-endpoint-compiler` |
| `packages/smithy-endpoint-compiler/tests/compiletest.nupp` | oracle | `smithy-nupp-rewrite-t14b-endpoint-compiler` |
| `packages/smithy-endpoint-compiler/tests/determinismtest.nupp` | oracle | `smithy-nupp-rewrite-t14b-endpoint-compiler` |
| `packages/smithy-endpoint-compiler/bench/compile.bench.nupp` | oracle | `smithy-nupp-rewrite-t14b-endpoint-compiler` |
| `packages/smithy-endpoints/tests/vectorstest.nupp` | oracle | `smithy-nupp-rewrite-t14b-endpoint-compiler` |
| `packages/smithy-endpoints/tests/differentialtest.nupp` | oracle | `smithy-nupp-rewrite-t14b-endpoint-compiler` |
| `packages/smithy-endpoints/tests/fuzztest.nupp` | oracle | `smithy-nupp-rewrite-t14b-endpoint-compiler` |
| `packages/smithy-endpoints/bench/resolve.bench.nupp` | oracle | `smithy-nupp-rewrite-t14b-endpoint-compiler` |
| `scripts/bootstrap.sh` | build | `smithy-nupp-rewrite-t14b-endpoint-compiler` |
| `scripts/test-bootstrap.sh` | build | `smithy-nupp-rewrite-t14b-endpoint-compiler` |
| `packages/smithy-codegen/nupp/capabilities.json` | build | `smithy-nupp-rewrite-t15b-code-generator` |
| `packages/smithy-codegen/src/smithy/codegen/init.nupp` | build | `smithy-nupp-rewrite-t15b-code-generator` |
| `packages/smithy-codegen/src/smithy/codegen/context.nupp` | build | `smithy-nupp-rewrite-t15b-code-generator` |
| `packages/smithy-codegen/src/smithy/codegen/integration.nupp` | build | `smithy-nupp-rewrite-t15b-code-generator` |
| `packages/smithy-codegen/src/smithy/codegen/manifest.nupp` | build | `smithy-nupp-rewrite-t15b-code-generator` |
| `packages/smithy-codegen/src/smithy/codegen/symbols.nupp` | build | `smithy-nupp-rewrite-t15b-code-generator` |
| `packages/smithy-codegen/src/smithy/codegen/lowering.nupp` | build | `smithy-nupp-rewrite-t15b-code-generator` |
| `packages/smithy-codegen/src/smithy/codegen/imports.nupp` | build | `smithy-nupp-rewrite-t15b-code-generator` |
| `packages/smithy-codegen/src/smithy/codegen/writer.nupp` | build | `smithy-nupp-rewrite-t15b-code-generator` |
| `packages/smithy-codegen/src/smithy/codegen/models.nupp` | build | `smithy-nupp-rewrite-t15b-code-generator` |
| `packages/smithy-codegen/src/smithy/codegen/errors.nupp` | build | `smithy-nupp-rewrite-t15b-code-generator` |
| `packages/smithy-codegen/src/smithy/codegen/schemas.nupp` | build | `smithy-nupp-rewrite-t15b-code-generator` |
| `packages/smithy-codegen/src/smithy/codegen/client.nupp` | build | `smithy-nupp-rewrite-t15b-code-generator` |
| `packages/smithy-codegen/src/smithy/codegen/phases.nupp` | build | `smithy-nupp-rewrite-t15b-code-generator` |
| `packages/smithy-codegen/src/smithy/codegen/generator.nupp` | build | `smithy-nupp-rewrite-t15b-code-generator` |
| `packages/smithy-codegen/tests/generatortest.nupp` | oracle | `smithy-nupp-rewrite-t15b-code-generator` |
| `packages/smithy-codegen/tests/symbolstest.nupp` | oracle | `smithy-nupp-rewrite-t15b-code-generator` |
| `packages/smithy-codegen/tests/loweringtest.nupp` | oracle | `smithy-nupp-rewrite-t15b-code-generator` |
| `packages/smithy-codegen/tests/goldentest.nupp` | oracle | `smithy-nupp-rewrite-t15b-code-generator` |
| `packages/smithy-codegen/tests/errorsgentest.nupp` | oracle | `smithy-nupp-rewrite-t15b-code-generator` |
| `packages/smithy-codegen/tests/integrationtest.nupp` | oracle | `smithy-nupp-rewrite-t15b-code-generator` |
| `packages/smithy-codegen/tests/clientgentest.nupp` | oracle | `smithy-nupp-rewrite-t15b-code-generator` |
| `packages/smithy-codegen/tests/fixtures/golden/slice/client.nupp.golden` | oracle | `smithy-nupp-rewrite-t15b-code-generator` |
| `packages/smithy-codegen/tests/fixtures/golden/index.json` | oracle | `smithy-nupp-rewrite-t15b-code-generator` |
| `packages/smithy-codegen/bench/generate.bench.nupp` | oracle | `smithy-nupp-rewrite-t15b-code-generator` |
| `services/slice/codegen.json` | build | `smithy-nupp-rewrite-t15b-code-generator` |
| `packages/smithy-dynamic/src/smithy/dynamic/support.nupp` | build | `smithy-nupp-rewrite-t15b-code-generator` |
| `scripts/bootstrap.sh` | build | `smithy-nupp-rewrite-t15b-code-generator` |
| `scripts/test-bootstrap.sh` | build | `smithy-nupp-rewrite-t15b-code-generator` |
| `scripts/bootstrap.sh` | build | `smithy-nupp-rewrite-t16b-dynamic-client` |
| `scripts/test-bootstrap.sh` | build | `smithy-nupp-rewrite-t16b-dynamic-client` |
| `packages/smithy-dynamic/nupp.lua` | build | `smithy-nupp-rewrite-t16b-dynamic-client` |
| `packages/smithy-dynamic/src/smithy/dynamic/init.nupp` | build | `smithy-nupp-rewrite-t16b-dynamic-client` |
| `packages/smithy-dynamic/src/smithy/dynamic/errors.nupp` | build | `smithy-nupp-rewrite-t16b-dynamic-client` |
| `packages/smithy-dynamic/src/smithy/dynamic/client.nupp` | build | `smithy-nupp-rewrite-t16b-dynamic-client` |
| `packages/smithy-dynamic/tests/dynamicclienttest.nupp` | oracle | `smithy-nupp-rewrite-t16b-dynamic-client` |
| `packages/smithy-dynamic/bench/dynamic.bench.nupp` | oracle | `smithy-nupp-rewrite-t16b-dynamic-client` |
| `packages/smithy-dynamic/bench/dynamic.baseline.json` | oracle | `smithy-nupp-rewrite-t16b-dynamic-client` |
| `tools/behavior/segment-gate.json` | build | `smithy-nupp-rewrite-t16b-dynamic-client` |
| `scripts/check-behavior.sh` | build | `smithy-nupp-rewrite-t16b-dynamic-client` |
| `scripts/test-behavior-gate.sh` | build | `smithy-nupp-rewrite-t16b-dynamic-client` |
| `.github/workflows/smithy-nupp.yml` | build | `smithy-nupp-rewrite-t16b-dynamic-client` |

## Symbols and signatures

- §D8 defines 29 symbol or generated-surface contract(s) for `t08b-codec-protocol`.
- §D9 defines 27 symbol or generated-surface contract(s) for `t09b-http-binding`.
- §D10 defines 105 symbol or generated-surface contract(s) for `t10b-client-pipeline`.
- §D11 defines 54 symbol or generated-surface contract(s) for `t11b-client-configuration-errors`.
- §D12 defines 28 symbol or generated-surface contract(s) for `t12b-native-transport`.
- §D13 defines 65 symbol or generated-surface contract(s) for `t13b-aws-provider`.
- §D14 defines 26 symbol or generated-surface contract(s) for `t14b-endpoint-compiler`.
- §D15 defines 76 symbol or generated-surface contract(s) for `t15b-code-generator`.
- §D16 defines 24 symbol or generated-surface contract(s) for `t16b-dynamic-client`.

## Algorithms

- §D8 defines 3 ordered implementation instruction(s) for `t08b-codec-protocol`.
- §D9 defines 4 ordered implementation instruction(s) for `t09b-http-binding`.
- §D10 defines 6 ordered implementation instruction(s) for `t10b-client-pipeline`.
- §D11 defines 4 ordered implementation instruction(s) for `t11b-client-configuration-errors`.
- §D12 defines 5 ordered implementation instruction(s) for `t12b-native-transport`.
- §D13 defines 6 ordered implementation instruction(s) for `t13b-aws-provider`.
- §D14 defines 4 ordered implementation instruction(s) for `t14b-endpoint-compiler`.
- §D15 defines 6 ordered implementation instruction(s) for `t15b-code-generator`.
- §D16 defines 9 ordered implementation instruction(s) for `t16b-dynamic-client`.

## Lifecycle and failure

- §D8 defines generated boundaries, cleanup obligations, failure handling, and rollback for `t08b-codec-protocol`.
- §D9 defines generated boundaries, cleanup obligations, failure handling, and rollback for `t09b-http-binding`.
- §D10 defines generated boundaries, cleanup obligations, failure handling, and rollback for `t10b-client-pipeline`.
- §D11 defines generated boundaries, cleanup obligations, failure handling, and rollback for `t11b-client-configuration-errors`.
- §D12 defines generated boundaries, cleanup obligations, failure handling, and rollback for `t12b-native-transport`.
- §D13 defines generated boundaries, cleanup obligations, failure handling, and rollback for `t13b-aws-provider`.
- §D14 defines generated boundaries, cleanup obligations, failure handling, and rollback for `t14b-endpoint-compiler`.
- §D15 defines generated boundaries, cleanup obligations, failure handling, and rollback for `t15b-code-generator`.
- §D16 defines generated boundaries, cleanup obligations, failure handling, and rollback for `t16b-dynamic-client`.

## Integration

- §D8 defines the dependencies and exchanged package contracts for `t08b-codec-protocol`.
- §D9 defines the dependencies and exchanged package contracts for `t09b-http-binding`.
- §D10 defines the dependencies and exchanged package contracts for `t10b-client-pipeline`.
- §D11 defines the dependencies and exchanged package contracts for `t11b-client-configuration-errors`.
- §D12 defines the dependencies and exchanged package contracts for `t12b-native-transport`.
- §D13 defines the dependencies and exchanged package contracts for `t13b-aws-provider`.
- §D14 defines the dependencies and exchanged package contracts for `t14b-endpoint-compiler`.
- §D15 defines the dependencies and exchanged package contracts for `t15b-code-generator`.
- §D16 defines the dependencies and exchanged package contracts for `t16b-dynamic-client`.

## Tests

- §D8 defines 11 exact test target(s) for `t08b-codec-protocol`.
- §D9 defines 13 exact test target(s) for `t09b-http-binding`.
- §D10 defines 41 exact test target(s) for `t10b-client-pipeline`.
- §D11 defines 20 exact test target(s) for `t11b-client-configuration-errors`.
- §D12 defines 14 exact test target(s) for `t12b-native-transport`.
- §D13 defines 28 exact test target(s) for `t13b-aws-provider`.
- §D14 defines 10 exact test target(s) for `t14b-endpoint-compiler`.
- §D15 defines 19 exact test target(s) for `t15b-code-generator`.
- §D16 defines 12 exact test target(s) for `t16b-dynamic-client`.

## Oracles

- The exact test targets in §D8–§D16 are the offline phase oracles. Each
  implementation task runs the cases in its own section and the repository's
  `Smithy Nupp` check before landing.
- t08b's landed PR is historical evidence. The first executable oracle set in
  this public continuation is §D9 for `t09b-http-binding`.
- No phase uses live AWS calls; performance commands record authorized local
  measurements without publishing or incurring AWS cost.

## Commands

- §D8 defines 2 executable validation command(s) for `t08b-codec-protocol`.
- §D9 defines 1 executable validation command(s) for `t09b-http-binding`.
- §D10 defines 2 executable validation command(s) for `t10b-client-pipeline`.
- §D11 defines 3 executable validation command(s) for `t11b-client-configuration-errors`.
- §D12 defines 3 executable validation command(s) for `t12b-native-transport`.
- §D13 defines 2 executable validation command(s) for `t13b-aws-provider`.
- §D14 defines 8 executable validation command(s) for `t14b-endpoint-compiler`.
- §D15 defines 5 executable validation command(s) for `t15b-code-generator`.
- §D16 defines 8 executable validation command(s) for `t16b-dynamic-client`.

## Decisions implemented

- §D8 maps `t08b-codec-protocol` to its architecture decisions, references, extensions, roles, and component contracts.
- §D9 maps `t09b-http-binding` to its architecture decisions, references, extensions, roles, and component contracts.
- §D10 maps `t10b-client-pipeline` to its architecture decisions, references, extensions, roles, and component contracts.
- §D11 maps `t11b-client-configuration-errors` to its architecture decisions, references, extensions, roles, and component contracts.
- §D12 maps `t12b-native-transport` to its architecture decisions, references, extensions, roles, and component contracts.
- §D13 maps `t13b-aws-provider` to its architecture decisions, references, extensions, roles, and component contracts.
- §D14 maps `t14b-endpoint-compiler` to its architecture decisions, references, extensions, roles, and component contracts.
- §D15 maps `t15b-code-generator` to its architecture decisions, references, extensions, roles, and component contracts.
- §D16 maps `t16b-dynamic-client` to its architecture decisions, references, extensions, roles, and component contracts.

## Task order

8. `t08b-codec-protocol` follows `t07b-endpoint-runtime` and lands before the next numbered phase.
9. `t09b-http-binding` follows `t08b-codec-protocol` and lands before the next numbered phase.
10. `t10b-client-pipeline` follows `t09b-http-binding` and lands before the next numbered phase.
11. `t11b-client-configuration-errors` follows `t10b-client-pipeline` and lands before the next numbered phase.
12. `t12b-native-transport` follows `t11b-client-configuration-errors` and lands before the next numbered phase.
13. `t13b-aws-provider` follows `t12b-native-transport` and lands before the next numbered phase.
14. `t14b-endpoint-compiler` follows `t13b-aws-provider` and lands before the next numbered phase.
15. `t15b-code-generator` follows `t14b-endpoint-compiler` and lands before the next numbered phase.
16. `t16b-dynamic-client` follows `t15b-code-generator` and completes the vertical segment before its checkpoint.

## Design details

### D8: t08b-codec-protocol

#### Files
- `packages/smithy-codec/src/smithy/codec/init.nupp` — **create**: Parent module of smithy.codec; exports the codec contracts and the JSON codec.
- `packages/smithy-codec/src/smithy/codec/codec.nupp` — **create**: Body codec contracts: a codec names a media type and creates shape serializers and deserializers that work over a member subset.
- `packages/smithy-codec/src/smithy/codec/json.nupp` — **create**: The JSON codec over serde.json.codec with the Smithy policy for jsonName, timestampFormat, and unknown union members.
- `packages/smithy-codec/src/smithy/protocol/init.nupp` — **create**: Parent module of smithy.protocol; exports the protocol contracts, the generic restJson1 protocol, and the protocol registry.
- `packages/smithy-codec/src/smithy/protocol/protocol.nupp` — **create**: The ClientProtocol contract, the binding factory it is composed with, and the protocol-level error records.
- `packages/smithy-codec/src/smithy/protocol/restjson1.nupp` — **create**: The generic Smithy restJson1 protocol: JSON codec plus HTTP bindings plus restJson1 error-code rules.
- `packages/smithy-codec/src/smithy/protocol/registry.nupp` — **create**: An explicit protocol table keyed by protocol shape ID, replacing Java service-loader discovery; each entry is a no-argument factory closure that captures its immutable per-client dependencies.
- `packages/smithy-codec/bench/jsoncodec.bench.nupp` — **create**: nupp bench program comparing the JSON codec against a bare serde.json document encode and decode of the same payload.
- `packages/smithy-codec/tests/jsoncodectest.nupp` — **create**: Test suite jsoncodectest; returns a table of test functions discovered by nupp test.
- `packages/smithy-codec/tests/restjson1test.nupp` — **create**: Test suite restjson1test; returns a table of test functions discovered by nupp test.
- `packages/smithy-codec/tests/registrytest.nupp` — **create**: Test suite registrytest; returns a table of test functions discovered by nupp test.

#### Symbols and signatures
- Normative source designs: `design-pipeline`, `design-compatibility`, `design-transport`. Their accepted records above define complete signatures and behavior, with the phase-allocation amendments below.
- `smithy.codec`
- `Codec`
- `ShapeSerializer`
- `ShapeDeserializer`
- `SerdeError`
- `JsonPolicy`
- `JsonCodec.new`
- `JsonShapeSerializer`
- `JsonShapeDeserializer`
- `smithy.protocol`
- `ClientProtocol`
- `HttpBindingFactory`
- `ProtocolError`
- `ProtocolFailure`
- `RestJson1Protocol`
- `RestJson1Protocol.errorCode`
- `ProtocolRegistry`
- `jsonCodecBench`
- `testJsonNameAndTimestampFormats`
- `testUnknownUnionAndEnumPreserved`
- `testDepthAndSizeLimits`
- `testAbsentNullPresentDistinct`
- `testCodecNeverSeesHttpLocations`
- `testErrorCodeSanitization`
- `testSuccessStatusAndContentType`
- `testErrorBodyParseFailure`
- `testSetServiceEndpointMergesBasePath`
- `testSelectFirstSupported`
- `testUnsupportedProtocol`

#### Algorithms
1. Implement Codec, ShapeSerializer, ShapeDeserializer, SerdeError, JsonPolicy, and JsonCodec.new with JsonShapeSerializer and JsonShapeDeserializer honoring jsonName and timestampFormat, depth and size limits, unknown union variants and open enums, and absent, null, and present as distinct states.
2. Implement ClientProtocol, HttpBindingFactory (declared here so smithy.binding implements it without an import cycle), ProtocolError, ProtocolFailure, RestJson1Protocol with errorCode sanitization, and ProtocolRegistry; smithy.codec and smithy.protocol never import smithy.client. This reviewed phase record amends the accepted ProtocolRegistry constructor to `constructor(self, entries: {[string]: function(): ClientProtocol})`: no accepted design defines `ClientConfigView`, and each registry is already built once per client, so its factory closures capture the immutable codec, binding, request-ID, and provider dependencies they need without creating a reverse dependency on smithy.client.
3. The codec never sees HTTP locations; it serializes only document-body content handed to it by the binding wrappers.

#### Lifecycle and failure
- Rollback: Revert this task's commit; packages/smithy-codec is removed.
- Rollback: Re-run sh scripts/bootstrap.sh --verify and the previous task's commands to confirm the tree is back at the prior green state.

#### Integration
- Depends on merged phase `t07b-endpoint-runtime`.
- Exchanged types and package boundaries are those in the accepted `design-pipeline` records.

#### Tests
- `packages/smithy-codec/tests/jsoncodectest.nupp::testJsonNameAndTimestampFormats`
- `packages/smithy-codec/tests/jsoncodectest.nupp::testUnknownUnionAndEnumPreserved`
- `packages/smithy-codec/tests/jsoncodectest.nupp::testDepthAndSizeLimits`
- `packages/smithy-codec/tests/jsoncodectest.nupp::testAbsentNullPresentDistinct`
- `packages/smithy-codec/tests/jsoncodectest.nupp::testCodecNeverSeesHttpLocations`
- `packages/smithy-codec/tests/restjson1test.nupp::testErrorCodeSanitization`
- `packages/smithy-codec/tests/restjson1test.nupp::testSuccessStatusAndContentType`
- `packages/smithy-codec/tests/restjson1test.nupp::testErrorBodyParseFailure`
- `packages/smithy-codec/tests/restjson1test.nupp::testSetServiceEndpointMergesBasePath`
- `packages/smithy-codec/tests/registrytest.nupp::testSelectFirstSupported`
- `packages/smithy-codec/tests/registrytest.nupp::testUnsupportedProtocol`

#### Commands
- `sh -c 'cd packages/smithy-codec && ../../bin/nupp test --fresh'`
- `sh -c 'cd packages/smithy-codec && ../../bin/nupp bench --file bench/jsoncodec.bench.nupp --forks 10 --json'`

#### Decisions implemented
- Architecture decisions: `A8`.
- Reference mappings: `R4`.
- Schema extensions: none added by this phase.
- Endpoint roles: none added by this phase.
- Runtime roles: none added by this phase.
- Major component contracts: `codec-primitives`, `protocol-implementations`.
### D9: t09b-http-binding

#### Files
- `packages/smithy-binding/src/smithy/binding/init.nupp` — **create**: Parent module of smithy.binding; exports the binding wrappers, both schema extensions, and the factory used by protocols.
- `packages/smithy-binding/src/smithy/binding/extensions.nupp` — **create**: The two HTTP binding schema extensions, their keys and providers, and the member route records they hold.
- `packages/smithy-binding/src/smithy/binding/uri.nupp` — **create**: Parsing and expansion of @http URI patterns with labels and greedy labels.
- `packages/smithy-binding/src/smithy/binding/serializer.nupp` — **create**: HttpBindingSerializer: routes input members to request parts and delegates document-body and structured payload members to the codec serializer.
- `packages/smithy-binding/src/smithy/binding/deserializer.nupp` — **create**: HttpBindingDeserializer: routes response status, headers, and body to output members and delegates document-body and structured payload members to the codec deserializer.
- `packages/smithy-binding/src/smithy/binding/binding.nupp` — **create**: HttpBinding.factory: the HttpBindingFactory implementation protocols are composed with.
- `packages/smithy-binding/tests/extensiontest.nupp` — **create**: Test suite extensiontest; returns a table of test functions discovered by nupp test.
- `packages/smithy-binding/tests/serializertest.nupp` — **create**: Test suite serializertest; returns a table of test functions discovered by nupp test.
- `packages/smithy-binding/tests/deserializertest.nupp` — **create**: Test suite deserializertest; returns a table of test functions discovered by nupp test.
- `packages/smithy-binding/tests/uritest.nupp` — **create**: Test suite uritest; returns a table of test functions discovered by nupp test.

#### Symbols and signatures
- Normative source designs: `design-pipeline`. Their accepted records above define complete signatures and behavior.
- `smithy.binding`
- `RouteLocation`
- `MemberRoute`
- `HttpBindingStructSchemaExtension`
- `HttpBindingOperationSchemaExtension`
- `HttpBindingStructProvider`
- `HttpBindingOperationProvider`
- `UriPattern`
- `HttpBindingSerializer`
- `HttpBindingDeserializer`
- `HttpBinding.factory`
- `testStructRoutesAllLocations`
- `testLoadedGeneratedExtensionParity`
- `testExtensionDerivedOnce`
- `testConflictingBindingsRejected`
- `testOperationExtension`
- `testRequestRoutesEveryLocation`
- `testRawAndStreamPayloadPassThrough`
- `testInvalidHeaderValueRejected`
- `testDynamicGeneratedRequestParity`
- `testResponseRoutesEveryLocation`
- `testStreamPayloadTransfersOwnership`
- `testBadHeaderValue`
- `testDynamicGeneratedResponseParity`
- `testExpandLabels`
- `testGreedyLabel`
- `testMissingLabel`

#### Algorithms
1. Implement HttpBindingStructSchemaExtension and HttpBindingOperationSchemaExtension with their providers, derived once through Schema:extension; smithy.binding holds no table keyed by schema.
2. Implement HttpBindingSerializer and HttpBindingDeserializer as the wrappers that route label, query, header, status, and payload members and delegate document-body and structured-payload content to the selected codec ShapeSerializer and ShapeDeserializer.
3. Implement UriPattern with label and greedy label expansion, and HttpBinding.factory as the HttpBindingFactory implementation.
4. The dynamic and generated parity cases in these test files are added by t17 once the generated slice exists.

#### Lifecycle and failure
- Rollback: Revert this task's commit; packages/smithy-binding is removed.
- Rollback: Re-run sh scripts/bootstrap.sh --verify and the previous task's commands to confirm the tree is back at the prior green state.

#### Integration
- Depends on merged phase `t08b-codec-protocol`.
- Exchanged types and package boundaries are those in the accepted `design-pipeline` records.

#### Tests
- `packages/smithy-binding/tests/extensiontest.nupp::testStructRoutesAllLocations`
- `packages/smithy-binding/tests/extensiontest.nupp::testExtensionDerivedOnce`
- `packages/smithy-binding/tests/extensiontest.nupp::testConflictingBindingsRejected`
- `packages/smithy-binding/tests/extensiontest.nupp::testOperationExtension`
- `packages/smithy-binding/tests/serializertest.nupp::testRequestRoutesEveryLocation`
- `packages/smithy-binding/tests/serializertest.nupp::testRawAndStreamPayloadPassThrough`
- `packages/smithy-binding/tests/serializertest.nupp::testInvalidHeaderValueRejected`
- `packages/smithy-binding/tests/deserializertest.nupp::testResponseRoutesEveryLocation`
- `packages/smithy-binding/tests/deserializertest.nupp::testStreamPayloadTransfersOwnership`
- `packages/smithy-binding/tests/deserializertest.nupp::testBadHeaderValue`
- `packages/smithy-binding/tests/uritest.nupp::testExpandLabels`
- `packages/smithy-binding/tests/uritest.nupp::testGreedyLabel`
- `packages/smithy-binding/tests/uritest.nupp::testMissingLabel`

#### Commands
- `sh -c 'cd packages/smithy-binding && ../../bin/nupp test --fresh'`

#### Decisions implemented
- Architecture decisions: `A8`.
- Reference mappings: `R4`.
- Schema extensions: `http-binding-struct`, `http-binding-operation`.
- Endpoint roles: none added by this phase.
- Runtime roles: none added by this phase.
- Major component contracts: `http-bindings-schema-extensions`.
### D10: t10b-client-pipeline

#### Files
- `packages/smithy-client/src/smithy/client/init.nupp` — **create**: Parent module of smithy.client; re-exports the public pipeline, retry, auth, configuration, error, and telemetry symbols and nothing from internal modules.
- `packages/smithy-client/src/smithy/client/call.nupp` — **create**: The per-invocation input to ClientPipeline:execute and its bounded per-call override overlay.
- `packages/smithy-client/src/smithy/client/context.nupp` — **create**: Invocation and attempt state, attempt outcomes, and the phase trace used by interceptors, telemetry, and the parity suite.
- `packages/smithy-client/src/smithy/client/interceptor.nupp` — **create**: The interceptor extension point and the private chain that runs interceptors in a fixed order with failure isolation.
- `packages/smithy-client/src/smithy/client/retry.nupp` — **create**: Provider-neutral retry: the RetryStrategy contract, the standard strategy, its scoped bounded token buckets, and the backoff computation.
- `packages/smithy-client/src/smithy/client/classify.nupp` — **create**: Turns an attempt failure into an ErrorClassification from modeled error traits, transport transfer state, provider classifiers, and retry-after.
- `packages/smithy-client/src/smithy/client/auth.nupp` — **create**: Generic auth contracts and ordered-first-supported auth scheme selection; implementations such as SigV4 live in smithy.aws.
- `packages/smithy-client/src/smithy/client/config.nupp` — **create**: The fields of the immutable client configuration snapshot that the pipeline reads, its resolver, and the per-call copy-on-write overlay.
- `packages/smithy-client/src/smithy/client/configkeys.nupp` — **create**: Define the generic ConfigKey record required by StandardConfigResolver; t11 adds the registered key set and validators.
- `packages/smithy-client/src/smithy/client/configerror.nupp` — **create**: Define ConfigSourceName, ConfigErrorKind, ConfigProblem, and ConfigError so configuration resolution and per-call overrides have their final public error contract before t11 extends configuration loading.
- `packages/smithy-client/src/smithy/client/redaction.nupp` — **create**: Define the one redaction routine used by ClientConfig, ConfigError, SdkError, and document string conversion before any of those public error paths format values.
- `packages/smithy-client/src/smithy/client/errors.nupp` — **create**: The user-facing error type, categories, metadata, modeled error projection through a type registry, and redaction.
- `packages/smithy-client/src/smithy/client/telemetry.nupp` — **create**: Telemetry contract, bounded-dimension completion events, and the emitter that isolates provider failures.
- `packages/smithy-client/src/smithy/client/pipeline.nupp` — **create**: ClientPipeline: the single ordered execution used by dynamic and generated clients, with its private attempt helper.
- `packages/smithy-client/src/smithy/client/runtime.nupp` — **create**: ClientRuntime: the affine owner that generated and dynamic clients embed, holding the configuration snapshot, the pipeline, and the transport claim or lease.
- `packages/smithy-client/src/smithy/client/concurrency.nupp` — **create**: The opt-in bounded concurrent execution model over a coroutine scope limit; it adds no second operation API.
- `packages/smithy-client/tests/helpers/scriptedtransport.nupp` — **create**: Test-only in-memory HttpTransport that replays a scripted list of responses or transport errors and records every request it receives.
- `packages/smithy-client/bench/pipeline.bench.nupp` — **create**: nupp bench program for client construction, first call, steady-state call cost, and allocation per operation over ScriptedTransport.
- `packages/smithy-client/tests/pipelinetest.nupp` — **create**: Test suite pipelinetest; returns a table of test functions discovered by nupp test.
- `packages/smithy-client/tests/retrytest.nupp` — **create**: Test suite retrytest; returns a table of test functions discovered by nupp test.
- `packages/smithy-client/tests/classifytest.nupp` — **create**: Test suite classifytest; returns a table of test functions discovered by nupp test.
- `packages/smithy-client/tests/authtest.nupp` — **create**: Test suite authtest; returns a table of test functions discovered by nupp test.
- `packages/smithy-client/tests/configtest.nupp` — **create**: Test suite configtest; returns a table of test functions discovered by nupp test.
- `packages/smithy-client/tests/errortest.nupp` — **create**: Test suite errortest; returns a table of test functions discovered by nupp test.
- `packages/smithy-client/tests/telemetrytest.nupp` — **create**: Test suite telemetrytest; returns a table of test functions discovered by nupp test.
- `packages/smithy-client/tests/lifecycletest.nupp` — **create**: Test suite lifecycletest; returns a table of test functions discovered by nupp test.
- `packages/smithy-client/tests/concurrencytest.nupp` — **create**: Test suite concurrencytest; returns a table of test functions discovered by nupp test.

#### Symbols and signatures
- Normative source designs: `design-pipeline`, `design-compatibility`. Their accepted records above define complete signatures and behavior, with the phase-allocation amendment below.
- `smithy.client`
- `ClientCall`
- `CallOverrides`
- `InvocationContext`
- `AttemptContext`
- `AttemptOutcome`
- `Phase`
- `PhaseTrace`
- `ClientInterceptor`
- `InterceptorChain`
- `RetryStrategy`
- `RetryToken`
- `RetryError`
- `RetryOptions`
- `TokenBucket`
- `StandardRetryStrategy`
- `StandardRetryStrategy.computeDelay`
- `ErrorClassification`
- `ErrorClassifier`
- `DefaultErrorClassifier.classify`
- `RetryAfter.parse`
- `AuthSchemeResolver`
- `AuthSchemeParams`
- `AuthSchemeOption`
- `AuthProperties`
- `AuthScheme`
- `IdentityResolver`
- `Identity`
- `IdentityError`
- `Signer`
- `SigningError`
- `NoAuthScheme`
- `SelectedAuth`
- `AuthSchemeSelector.select`
- `ClientConfig`
- `ConfigKey`
- `ConfigSourceName`
- `ConfigErrorKind`
- `ConfigProblem`
- `ConfigError`
- `ConfigSources`
- `ConfigResolver`
- `StandardConfigResolver`
- `ClientConfig:withOverrides`
- `SdkError`
- `ErrorCategory`
- `ErrorMetadata`
- `ErrorProjection.project`
- `Redaction`
- `Redaction.text`
- `Redaction.url`
- `Redaction.prefix`
- `TelemetryProvider`
- `AttemptEvent`
- `ExecutionEvent`
- `TelemetryEmitter`
- `ClientPipeline`
- `ClientPipeline.execute`
- `ClientPipeline.RELATIVE_ENDPOINT`
- `runAttempt`
- `ClientRuntime`
- `ConcurrentCalls.map`
- `ScriptedTransport`
- `pipelineBench`
- `testPhaseTraceForTwoRetries`
- `testSerializesOnceAcrossAttempts`
- `testCompletionExactlyOnceOnFailureAndCancellation`
- `testCannotSuspendReturnsNamedError`
- `testStreamingOutputTransfersBody`
- `testInterceptorFailureIsolation`
- `testDynamicGeneratedParity`
- `testTokenLifecycle`
- `testQuotaExhaustion`
- `testMaxAttemptsIndependentOfBucket`
- `testBackoffBounds`
- `testRetryAfterHonored`
- `testNonReplayableStreamNotRetried`
- `testCancellationInterruptsBackoff`
- `testScopeLimit`
- `testClassificationTable`
- `testRetryAfterParse`
- `testProviderClassifierRaisingIsIgnored`
- `testProviderClassifierNilFallsThrough`
- `testProviderClassifierResultWins`
- `testOrderedFirstSupported`
- `testPropertyPrecedence`
- `testNoSupportedScheme`
- `testFreshIdentityAndSignaturePerAttempt`
- `testPrecedenceOrder`
- `testRejectsUnknownKey`
- `testWithOverridesCopyOnWrite`
- `testNoRequestTimeReads`
- `testModeledErrorProjection`
- `testUnmodeledErrorPreservesMetadata`
- `testRedaction`
- `testAllowedDimensionsOnly`
- `testProviderFailureIsolated`
- `testCloseClaimedTransport`
- `testLeasedTransportLeftOpen`
- `testDoubleCloseIsNoOp`
- `testCloseDuringInFlightCall`
- `testAbandonedResponseBodyClosed`
- `testBoundedMapLimits`
- `testMapRetainsNoState`
- `testMapOnClosedClient`

#### Algorithms
1. Implement ClientPipeline.execute as the one pipeline for dynamic and generated calls: serialize once, then per attempt resolve the endpoint, select auth through AuthSchemeSelector.select, resolve a fresh identity, sign, send, classify, and retry through StandardRetryStrategy with TokenBucket, recording a PhaseTrace.
2. Implement InterceptorChain over ClientInterceptor with failure isolation, DefaultErrorClassifier.classify with RetryAfter.parse, ErrorProjection.project into SdkError and ErrorMetadata, modeled errors built through the client's own smithy.schema TypeRegistry with createBuilder and Document:asShape (the dynamic client's registry is empty and keeps Documents; there is no second TypeRegistry type), and TelemetryEmitter emitting allowed dimensions only.
3. Implement IdentityError and SigningError in smithy.client auth.nupp with the accepted r2 fields, so the generic IdentityResolver and Signer contracts compile before an AWS implementation exists. This phase allocation supersedes the r2 plan's placement of those two provider-neutral error records in t13; t13 imports and uses them.
4. Implement ConfigKey, ConfigSourceName, ConfigErrorKind, ConfigProblem, ConfigError, and Redaction with their accepted r2 signatures, including the closed ConfigSourceName values call, explicit, environment, shared-config, provider, and default and Redaction.text, url, and prefix. Then implement ClientConfig, ConfigSources, ConfigResolver, and StandardConfigResolver as the single definitions that t11 extends, with ClientConfig:withOverrides copy-on-write and no request-time reads. This phase allocation supersedes the r2 plan's t11 creation of these prerequisite contracts; t11 adds the registry, loaders, reports, and public construction surface without redefining them.
5. Implement ClientRuntime close (claimed transport closed, leased transport left open, double close a no-op) and ConcurrentCalls.map with a bound and no retained state.
6. tests/helpers/scriptedtransport.nupp carries no module line and every suite imports it by the bare name scriptedtransport, because t01 makes tests/helpers an include root here and in smithy-dynamic and the slice; the pipeline bench records durations only, since Nupp never gates them.

#### Lifecycle and failure
- Rollback: Revert this task's commit; packages/smithy-client is removed.
- Rollback: Re-run sh scripts/bootstrap.sh --verify and the previous task's commands to confirm the tree is back at the prior green state.

#### Integration
- Depends on merged phase `t09b-http-binding`.
- Exchanged types and package boundaries are those in the accepted `design-pipeline` records.

#### Tests
- `packages/smithy-client/tests/pipelinetest.nupp::testPhaseTraceForTwoRetries`
- `packages/smithy-client/tests/pipelinetest.nupp::testSerializesOnceAcrossAttempts`
- `packages/smithy-client/tests/pipelinetest.nupp::testCompletionExactlyOnceOnFailureAndCancellation`
- `packages/smithy-client/tests/pipelinetest.nupp::testCannotSuspendReturnsNamedError`
- `packages/smithy-client/tests/pipelinetest.nupp::testStreamingOutputTransfersBody`
- `packages/smithy-client/tests/pipelinetest.nupp::testInterceptorFailureIsolation`
- `packages/smithy-client/tests/pipelinetest.nupp::testDynamicGeneratedParity`
- `packages/smithy-client/tests/retrytest.nupp::testTokenLifecycle`
- `packages/smithy-client/tests/retrytest.nupp::testQuotaExhaustion`
- `packages/smithy-client/tests/retrytest.nupp::testMaxAttemptsIndependentOfBucket`
- `packages/smithy-client/tests/retrytest.nupp::testBackoffBounds`
- `packages/smithy-client/tests/retrytest.nupp::testRetryAfterHonored`
- `packages/smithy-client/tests/retrytest.nupp::testNonReplayableStreamNotRetried`
- `packages/smithy-client/tests/retrytest.nupp::testCancellationInterruptsBackoff`
- `packages/smithy-client/tests/retrytest.nupp::testScopeLimit`
- `packages/smithy-client/tests/classifytest.nupp::testClassificationTable`
- `packages/smithy-client/tests/classifytest.nupp::testRetryAfterParse`
- `packages/smithy-client/tests/classifytest.nupp::testProviderClassifierRaisingIsIgnored`
- `packages/smithy-client/tests/classifytest.nupp::testProviderClassifierNilFallsThrough`
- `packages/smithy-client/tests/classifytest.nupp::testProviderClassifierResultWins`
- `packages/smithy-client/tests/authtest.nupp::testOrderedFirstSupported`
- `packages/smithy-client/tests/authtest.nupp::testPropertyPrecedence`
- `packages/smithy-client/tests/authtest.nupp::testNoSupportedScheme`
- `packages/smithy-client/tests/authtest.nupp::testFreshIdentityAndSignaturePerAttempt`
- `packages/smithy-client/tests/configtest.nupp::testPrecedenceOrder`
- `packages/smithy-client/tests/configtest.nupp::testRejectsUnknownKey`
- `packages/smithy-client/tests/configtest.nupp::testWithOverridesCopyOnWrite`
- `packages/smithy-client/tests/configtest.nupp::testNoRequestTimeReads`
- `packages/smithy-client/tests/errortest.nupp::testModeledErrorProjection`
- `packages/smithy-client/tests/errortest.nupp::testUnmodeledErrorPreservesMetadata`
- `packages/smithy-client/tests/errortest.nupp::testRedaction`
- `packages/smithy-client/tests/telemetrytest.nupp::testAllowedDimensionsOnly`
- `packages/smithy-client/tests/telemetrytest.nupp::testProviderFailureIsolated`
- `packages/smithy-client/tests/lifecycletest.nupp::testCloseClaimedTransport`
- `packages/smithy-client/tests/lifecycletest.nupp::testLeasedTransportLeftOpen`
- `packages/smithy-client/tests/lifecycletest.nupp::testDoubleCloseIsNoOp`
- `packages/smithy-client/tests/lifecycletest.nupp::testCloseDuringInFlightCall`
- `packages/smithy-client/tests/lifecycletest.nupp::testAbandonedResponseBodyClosed`
- `packages/smithy-client/tests/concurrencytest.nupp::testBoundedMapLimits`
- `packages/smithy-client/tests/concurrencytest.nupp::testMapRetainsNoState`
- `packages/smithy-client/tests/concurrencytest.nupp::testMapOnClosedClient`

#### Commands
- `sh -c 'cd packages/smithy-client && ../../bin/nupp test --fresh'`
- `sh -c 'cd packages/smithy-client && ../../bin/nupp bench --file bench/pipeline.bench.nupp --forks 10 --json'`

#### Decisions implemented
- Architecture decisions: `A1`, `A3`, `A5`, `A7`, `A9`, `A13`.
- Reference mappings: `R2`, `R3`.
- Schema extensions: none added by this phase.
- Endpoint roles: none added by this phase.
- Runtime roles: `operation-pipeline`, `interceptor-chain`, `retry-strategy`, `auth-scheme-resolution`, `async-execution`, `configuration-resolution`, `configuration-snapshot`, `error-classification`, `modeled-error-projection`, `telemetry-emission`.
- Major component contracts: `client-execution-pipeline`, `async-concurrency`, `retries-timeouts`.
### D11: t11b-client-configuration-errors

#### Files
- `packages/smithy-client/src/smithy/client/options.nupp` — **create**: The public construction input of every client: the explicit configuration layer a caller passes to SliceClient or DynamicClient.create, kept separate from the resolved ClientConfig snapshot.
- `packages/smithy-client/src/smithy/client/configkeys.nupp` — **modify**: Add the closed, registered set of configuration keys with their environment names, shared-config names, types, defaults, validators, and sensitivity around the ConfigKey record created by t10.
- `packages/smithy-client/src/smithy/client/configerror.nupp` — **modify**: Add construction and source-loading helpers around the ConfigError contract created by t10 without redefining that public type.
- `packages/smithy-client/src/smithy/client/sharedconfig.nupp` — **create**: Bounded parser and reader for the shared configuration file, treated as untrusted input with no substitution or evaluation.
- `packages/smithy-client/src/smithy/client/configsources.nupp` — **create**: Builds the ConfigSources layers once at client construction: explicit options, an environment snapshot, the selected shared-config profile, and provider defaults, then resolves them through StandardConfigResolver.
- `packages/smithy-client/src/smithy/client/configreport.nupp` — **create**: Diagnostics for a resolved configuration: which layer won each key, printable without secrets.
- `packages/smithy-client/src/smithy/client/serviceerror.nupp` — **create**: The public error surface: the service error contract that generated modeled errors implement, error text formatting, and the named client-side errors.
- `packages/smithy-client/tests/helpers/scriptedtransportfactory.nupp` — **create**: Provider-neutral fake TransportFactory for configuration tests. It returns a fresh ScriptedTransport, counts calls, and can raise before returning a transport.
- `packages/smithy-client/tests/configsourcestest.nupp` — **create**: Configuration precedence, snapshot, and validation tests for smithy.client.
- `packages/smithy-client/tests/sharedconfigtest.nupp` — **create**: Shared configuration file parsing and limit tests.
- `packages/smithy-client/tests/publicredactiontest.nupp` — **create**: Redaction tests across ClientConfig, ConfigError, and SdkError text.
- `packages/smithy-client/tests/errorsurfacetest.nupp` — **create**: Public error surface tests: categories, metadata, cause chains, and the service error contract.
- `packages/smithy-client/bench/config.bench.nupp` — **create**: Lifecycle benchmark of client construction and per-call overlays, run by nupp bench with a committed baseline.
- `packages/smithy-client/bench/config.baseline.json` — **generate**: Committed nupp bench baseline record for config.bench.nupp, compared by every later bench run with --baseline.
- `packages/smithy-client/src/smithy/client/init.nupp` — **modify**: Adds the public configuration and error symbols of this design to the smithy.client export list that design-pipeline creates.

#### Symbols and signatures
- Normative source designs: `design-compatibility`. Their accepted records above define behavior except for this reviewed phase refinement: `ConfigSourceLoader.resolve` receives a provider-neutral TransportFactory as its fourth argument, so smithy.client never imports the later smithy.transport implementation.
- `ClientOptions`
- `ClientOptions.toLayer`
- `ConfigKeys`
- `ConfigKeys.standard`
- `ConfigKeys.extend`
- `ConfigKeys.validate`
- `SharedConfigLimits`
- `SharedConfigFile`
- `SharedConfigFile.parse`
- `SharedConfigFile.read`
- `ConfigSourceProvider`
- `ConfigLayersView`
- `EnvironmentSnapshot.capture`
- `ConfigSourceLoader`
- `ConfigSourceLoader.load`
- `ConfigSourceLoader.resolve`
- `TransportFactory`
- `ScriptedTransportFactory`
- `ScriptedTransportFactory:create`
- `ConfigReport`
- `ServiceError`
- `ErrorText`
- `ErrorText.format`
- `ClientErrors`
- `ClientErrorCode`
- `ClientErrors.category`
- `ClientErrors.closed`
- `ClientErrors.unknownOperation`
- `ClientErrors.invalidInput`
- `precedenceEveryAdjacentPair`
- `winningSourceReportedForEveryKey`
- `environmentReadOnceAtConstruction`
- `mutatingSourcesAfterConstructionChangesNothing`
- `reportsUnknownConflictingAndUnsupportedTogether`
- `sharedPropertyMapsToKeyName`
- `foreignSharedPropertiesIgnored`
- `failedResolutionClosesCreatedTransport`
- `failureAfterTransportCreationClosesIt`
- `parsesDefaultAndNamedProfiles`
- `refusesOversizedAndMalformedFiles`
- `skipsOtherSectionKinds`
- `ignoresIndentedSubProperties`
- `valuesAreNeverEvaluated`
- `configTextRedactsSecrets`
- `errorTextContainsNoSecretPatterns`
- `urlRedactionDropsQueryAndUserInfo`
- `everyFailureKindMapsToOneCategory`
- `causeChainSurvivesRetryUnwrap`
- `hostileErrorBodyIsBounded`
- `constructClient`
- `overlayNil`
- `overlayTwoFields`
- `smithy.client config bench baseline`
- `smithy.client exports`

The phase-refined signatures are:

```text
export interface TransportFactory
    create: function(self: TransportFactory): HttpTransport
end

function ConfigSourceLoader.resolve(
    options: ClientOptions,
    keys: {[string]: ConfigKey},
    providers: {ConfigSourceProvider},
    transportFactory: TransportFactory
): (ClientConfig?, ConfigReport?, ConfigError?)
```

ConfigSourceLoader borrows the factory for the duration of resolve and never
retains it. Each successful `create` call returns one open transport that the
resulting client claims; a factory failure raises before returning ownership.

#### Algorithms
1. Implement ClientOptions, ConfigKeys.standard, extend, and validate, use the t10 ConfigError contract to report every problem together, implement SharedConfigFile.parse and read with size limits and no value evaluation, and implement ConfigSourceLoader.load plus `ConfigSourceLoader.resolve(options, keys, providers, transportFactory: TransportFactory)`, which resolve into the t10 StandardConfigResolver and ClientConfig rather than defining new ones. `TransportFactory` is declared in smithy.client with `create(self): HttpTransport`, depends only on the t06 HttpTransport contract, and has no reference to NuppHttpTransport.
2. Read the environment once at construction through EnvironmentSnapshot.capture. ConfigSourceLoader calls no factory until validation and StandardConfigResolver succeed; a caller-supplied `options.transport` is leased and the factory is not called, while an absent transport invokes `transportFactory:create()` under a protected call and marks the result claimed. Close a claimed transport exactly once if any later object-valued option fails. ScriptedTransportFactory supplies the fake used by every t11 factory and cleanup test and by the config benchmark.
3. Use the Redaction contract created by t10 while implementing ServiceError, ErrorText, and ClientErrors, mapping UnknownOperation and InvalidInput to category protocol, and extend the smithy.client init exports.
4. Run the config bench; it records bench/config.baseline.json with --accept only when no baseline exists and otherwise compares with --margin 10, so a rerun never rewrites the committed baseline.

#### Lifecycle and failure
- Generated boundary: packages/smithy-client/bench/config.baseline.json is written by nupp bench --accept only when absent; reruns compare against it and never rewrite it.
- Rollback: Revert this task's commit; smithy.client returns to the t10 surface.
- Rollback: Re-run sh scripts/bootstrap.sh --verify and the previous task's commands to confirm the tree is back at the prior green state.

#### Integration
- Depends on merged phase `t10b-client-pipeline`.
- smithy.client owns the provider-neutral TransportFactory inversion point and must not import smithy.transport. t11 tests inject ScriptedTransportFactory; the concrete NuppHttpTransport constructor arrives in t12, and default client composition is deliberately deferred to t16 after that constructor exists.
- Exchanged types and package boundaries are those in the accepted `design-compatibility` records, with the explicit ConfigSourceLoader.resolve factory refinement above taking precedence over the accepted three-argument signature and implicit factory reference.

#### Tests
- `packages/smithy-client/tests/configsourcestest.nupp::precedenceEveryAdjacentPair`
- `packages/smithy-client/tests/configsourcestest.nupp::winningSourceReportedForEveryKey`
- `packages/smithy-client/tests/configsourcestest.nupp::environmentReadOnceAtConstruction`
- `packages/smithy-client/tests/configsourcestest.nupp::mutatingSourcesAfterConstructionChangesNothing`
- `packages/smithy-client/tests/configsourcestest.nupp::reportsUnknownConflictingAndUnsupportedTogether`
- `packages/smithy-client/tests/configsourcestest.nupp::sharedPropertyMapsToKeyName`
- `packages/smithy-client/tests/configsourcestest.nupp::foreignSharedPropertiesIgnored`
- `packages/smithy-client/tests/configsourcestest.nupp::failedResolutionClosesCreatedTransport`
- `packages/smithy-client/tests/configsourcestest.nupp::failureAfterTransportCreationClosesIt`
- `packages/smithy-client/tests/sharedconfigtest.nupp::parsesDefaultAndNamedProfiles`
- `packages/smithy-client/tests/sharedconfigtest.nupp::refusesOversizedAndMalformedFiles`
- `packages/smithy-client/tests/sharedconfigtest.nupp::skipsOtherSectionKinds`
- `packages/smithy-client/tests/sharedconfigtest.nupp::ignoresIndentedSubProperties`
- `packages/smithy-client/tests/sharedconfigtest.nupp::valuesAreNeverEvaluated`
- `packages/smithy-client/tests/publicredactiontest.nupp::configTextRedactsSecrets`
- `packages/smithy-client/tests/publicredactiontest.nupp::errorTextContainsNoSecretPatterns`
- `packages/smithy-client/tests/publicredactiontest.nupp::urlRedactionDropsQueryAndUserInfo`
- `packages/smithy-client/tests/errorsurfacetest.nupp::everyFailureKindMapsToOneCategory`
- `packages/smithy-client/tests/errorsurfacetest.nupp::causeChainSurvivesRetryUnwrap`
- `packages/smithy-client/tests/errorsurfacetest.nupp::hostileErrorBodyIsBounded`

#### Commands
- `sh scripts/pkg.sh smithy-client check`
- `sh scripts/pkg.sh smithy-client test`
- `sh -c 'mkdir -p build && if [ -f packages/smithy-client/bench/config.baseline.json ]; then sh scripts/pkg.sh smithy-client bench --file bench/config.bench.nupp --forks 10 --baseline bench/config.baseline.json --margin 10 --json > build/config.bench.json; else sh scripts/pkg.sh smithy-client bench --file bench/config.bench.nupp --forks 10 --baseline bench/config.baseline.json --accept --json > build/config.bench.json; fi'`

#### Decisions implemented
- Architecture decisions: `A3`, `A5`.
- Reference mappings: `R2`.
- Schema extensions: none added by this phase.
- Endpoint roles: none added by this phase.
- Runtime roles: none added by this phase.
- Major component contracts: `client-configuration`, `error-handling`.
### D12: t12b-native-transport

#### Files
- `packages/smithy-transport/src/smithy/transport/init.nupp` — **create**: Public module of smithy.transport. It exports NuppHttpTransport and re-exports TransportOptions, TransportError, and TransportErrorKind from smithy.http.
- `packages/smithy-transport/src/smithy/transport/adapter.nupp` — **create**: NuppHttpTransport: the contained adapter over io.http. Its module comment documents the replacement boundary: the SDK owns the contract, admission, timeouts mapping, transfer state, and disposal, and io.http owns pooling, DNS, TLS, and HTTP/1.1 framing.
- `packages/smithy-transport/src/smithy/transport/admission.nupp` — **create**: SDK-owned admission gate in front of io.http that turns pool bounds into connection slots with a deadline.
- `packages/smithy-transport/src/smithy/transport/body.nupp` — **create**: Response body that owns the native io.http response and its reader, implementing close, drain, and discard.
- `packages/smithy-transport/src/smithy/transport/errors.nupp` — **create**: Mapping from io.Error reasons and the observed stage to TransportError kinds and TransferState.
- `packages/smithy-transport/src/smithy/transport/native.nupp` — **create**: Conversion of an SDK HttpRequest into an io.http Request with an exact-length body.
- `packages/smithy-transport/tests/helpers/loopback.nupp` — **create**: Loopback HTTP/1.1 peer on 127.0.0.1 over io.net.listen used by every transport and provider network test; it never leaves the host.
- `packages/smithy-transport/tests/redirecttest.nupp` — **create**: Redirect and no-retry containment tests against the loopback peer.
- `packages/smithy-transport/tests/cancellationtest.nupp` — **create**: Cancellation during head wait, upload, and body read.
- `packages/smithy-transport/tests/pooltest.nupp` — **create**: Admission and pool exhaustion tests.
- `packages/smithy-transport/tests/lifecycletest.nupp` — **create**: Response disposal and transport close tests.
- `packages/smithy-transport/tests/suspensiontest.nupp` — **create**: Suspension and option validation tests.
- `packages/smithy-transport/tests/errormaptest.nupp` — **create**: Native failure mapping tests.
- `packages/smithy-transport/bench/transport.bench.nupp` — **create**: nupp bench program for client creation, first request, steady-state latency, and peak RSS against a bare io.http client on the loopback peer.

#### Symbols and signatures
- Normative source designs: `design-transport`. Their accepted records above define complete signatures and behavior.
- `smithy.transport exports`
- `NuppHttpTransport`
- `NuppHttpTransport:send`
- `NuppHttpTransport:close`
- `AdmissionGate`
- `AdmissionSlot`
- `NativeResponseBody`
- `TransportErrorMap.fromNative`
- `NativeRequest.from`
- `LoopbackPeer`
- `PeerStep`
- `PeerRequest`
- `doesNotFollowRedirects`
- `neverRetries`
- `cancelDuringHeadWait`
- `cancelDuringUploadAndBodyRead`
- `perHostExhaustionTimesOutBeforeRequestTimeout`
- `globalExhaustionAcrossHosts`
- `abandonedResponsesReturnCapacity`
- `drainReusesConnectionAndDiscardCancels`
- `doubleCloseAndCloseWithLiveResponses`
- `hostAndContentLengthMatchSignedValues`
- `sendOutsideSuspendableContextFails`
- `rejectsInvalidOptions`
- `mapsEveryNativeReason`
- `connectFailureAndTimeouts`
- `transportSteadyState`
- `transportCreateAndFirstRequest`

#### Algorithms
1. Implement NuppHttpTransport send and close over io.http, NativeRequest.from joining repeated header values with a comma and space, NativeResponseBody, and TransportErrorMap.fromNative for every native reason code.
2. Implement AdmissionGate and AdmissionSlot with per-host and global limits that time out before the request timeout and recover capacity from abandoned responses.
3. Never follow redirects or retry inside the transport; retry belongs to ClientPipeline.
4. Run errormaptest and hostAndContentLengthMatchSignedValues against the loopback peer to resolve U-host-header-and-config before t13 relies on it.
5. tests/helpers/loopback.nupp carries no module line and every suite, here and in smithy-aws, imports it by the bare name loopback, because t01 makes tests/helpers an include root in both packages.

#### Lifecycle and failure
- Rollback: Revert this task's commit; packages/smithy-transport is removed; clients keep the in-memory transport.
- Rollback: Re-run sh scripts/bootstrap.sh --verify and the previous task's commands to confirm the tree is back at the prior green state.

#### Integration
- Depends on merged phase `t11b-client-configuration-errors`.
- Exposes the public NuppHttpTransport constructor consumed by the t16 default TransportFactory composition. smithy.transport does not import smithy.client or implement the factory interface directly; the later composition adapter depends on both public contracts.
- Exchanged types and package boundaries are those in the accepted `design-transport` records.

#### Tests
- `packages/smithy-transport/tests/redirecttest.nupp::doesNotFollowRedirects`
- `packages/smithy-transport/tests/redirecttest.nupp::neverRetries`
- `packages/smithy-transport/tests/cancellationtest.nupp::cancelDuringHeadWait`
- `packages/smithy-transport/tests/cancellationtest.nupp::cancelDuringUploadAndBodyRead`
- `packages/smithy-transport/tests/pooltest.nupp::perHostExhaustionTimesOutBeforeRequestTimeout`
- `packages/smithy-transport/tests/pooltest.nupp::globalExhaustionAcrossHosts`
- `packages/smithy-transport/tests/pooltest.nupp::abandonedResponsesReturnCapacity`
- `packages/smithy-transport/tests/lifecycletest.nupp::drainReusesConnectionAndDiscardCancels`
- `packages/smithy-transport/tests/lifecycletest.nupp::doubleCloseAndCloseWithLiveResponses`
- `packages/smithy-transport/tests/lifecycletest.nupp::hostAndContentLengthMatchSignedValues`
- `packages/smithy-transport/tests/suspensiontest.nupp::sendOutsideSuspendableContextFails`
- `packages/smithy-transport/tests/suspensiontest.nupp::rejectsInvalidOptions`
- `packages/smithy-transport/tests/errormaptest.nupp::mapsEveryNativeReason`
- `packages/smithy-transport/tests/errormaptest.nupp::connectFailureAndTimeouts`

#### Commands
- `sh scripts/pkg.sh smithy-transport check`
- `sh scripts/pkg.sh smithy-transport test`
- `sh scripts/pkg.sh smithy-transport bench --file bench/transport.bench.nupp --forks 10 --json`

#### Decisions implemented
- Architecture decisions: `A5`, `A6`.
- Reference mappings: `R5`.
- Schema extensions: none added by this phase.
- Endpoint roles: none added by this phase.
- Runtime roles: `transport-engine`, `connection-management`.
- Major component contracts: `http-transport`.
### D13: t13b-aws-provider

#### Files
- `packages/smithy-aws/src/smithy/aws/init.nupp` — **create**: Public module of smithy.aws, the only package that knows AWS protocols, SigV4, credentials, regions, and AWS endpoint functions.
- `packages/smithy-aws/src/smithy/aws/signing/canonical.nupp` — **create**: SigV4 canonicalization functions, separate and unit-testable.
- `packages/smithy-aws/src/smithy/aws/signing/sigv4.nupp` — **create**: SigV4Signer, the AWS implementation of the generic Signer contract.
- `packages/smithy-aws/src/smithy/aws/signing/keys.nupp` — **create**: Bounded derived-key cache owned by the signer.
- `packages/smithy-aws/src/smithy/aws/signing/skew.nupp` — **create**: Clock-skew correction state for one client.
- `packages/smithy-aws/src/smithy/aws/auth/sigv4scheme.nupp` — **create**: AWS SigV4 auth scheme selection and per-attempt property set.
- `packages/smithy-aws/src/smithy/aws/identity/credentials.nupp` — **create**: AWS credentials identity with redaction.
- `packages/smithy-aws/src/smithy/aws/identity/static.nupp` — **create**: Explicit static credentials.
- `packages/smithy-aws/src/smithy/aws/identity/env.nupp` — **create**: Environment-variable credentials read once at construction.
- `packages/smithy-aws/src/smithy/aws/identity/profile.nupp` — **create**: Shared credentials and config file source.
- `packages/smithy-aws/src/smithy/aws/identity/chain.nupp` — **create**: The ordered credential provider chain.
- `packages/smithy-aws/src/smithy/aws/identity/cache.nupp` — **create**: Expiration-aware, concurrency-safe identity cache with the leader-runs-inline refresh rule.
- `packages/smithy-aws/src/smithy/aws/endpoints/functions.nupp` — **create**: AWS endpoint functions registered through the explicit function table.
- `packages/smithy-aws/src/smithy/aws/endpoints/partitions.nupp` — **create**: Hand-written single-partition PartitionMetadata stand-in until the vendored partitions file is acquired; then regenerated from it.
- `packages/smithy-aws/src/smithy/aws/endpoints/builtins.nupp` — **create**: AWS built-in context parameters.
- `packages/smithy-aws/src/smithy/aws/protocol/restjson1.nupp` — **create**: aws.protocols#restJson1 over the shared JSON codec and the HTTP binding wrappers.
- `packages/smithy-aws/src/smithy/aws/defaults.nupp` — **create**: AWS defaults applied to a client configuration at construction.
- `packages/smithy-aws/src/smithy/aws/useragent.nupp` — **create**: User agent string built once per client.
- `packages/smithy-aws/src/smithy/aws/invocation.nupp` — **create**: Per-call invocation ID.
- `packages/smithy-aws/src/smithy/aws/interceptors.nupp` — **create**: AWS interceptors added after generic interceptors.
- `packages/smithy-aws/src/smithy/aws/retry.nupp` — **create**: AWS retry classification over the generic classifier contract.
- `packages/smithy-aws/src/smithy/aws/checksums.nupp` — **create**: Default request checksum behavior for AWS operations.
- `packages/smithy-aws/src/smithy/aws/plugin.nupp` — **create**: The AWS service plugin that packages AWS registrations through the generic plugin contract.
- `packages/smithy-aws/tests/sigv4test.nupp` — **create**: SigV4 vector, freshness, and redaction tests.
- `packages/smithy-aws/tests/canonicaltest.nupp` — **create**: Canonicalization unit tests.
- `packages/smithy-aws/tests/skewtest.nupp` — **create**: Clock-skew correction tests.
- `packages/smithy-aws/tests/credentialstest.nupp` — **create**: Credential source and chain tests.
- `packages/smithy-aws/tests/cachetest.nupp` — **create**: Identity cache single-flight, expiry, and cancellation tests.
- `packages/smithy-aws/tests/endpointstest.nupp` — **create**: AWS endpoint function and built-in tests.
- `packages/smithy-aws/tests/restjson1test.nupp` — **create**: restJson1 protocol and error parsing tests.
- `packages/smithy-aws/tests/defaultstest.nupp` — **create**: AWS defaults, region precedence, user agent, and interceptor tests.
- `packages/smithy-aws/tests/retrytest.nupp` — **create**: AWS retry classification tests.
- `packages/smithy-aws/tests/boundarytest.nupp` — **create**: Provider isolation tests.
- `packages/smithy-aws/tests/networktest.nupp` — **create**: Loopback end-to-end tests of endpoint, signing, and transport together.
- `packages/smithy-aws/tests/fixtures/sigv4/README.md` — **create**: Index of the SigV4 vector fixtures and their provenance.
- `packages/smithy-aws/bench/sign.bench.nupp` — **create**: nupp bench program for signing and identity-cache cost.

#### Symbols and signatures
- Normative source designs: `design-transport`. Their accepted records above define complete signatures and behavior.
- `smithy.aws exports`
- `Canonical.uriPath`
- `Canonical.query`
- `Canonical.headers`
- `Canonical.request`
- `Canonical.stringToSign`
- `Canonical.payloadHash`
- `SigV4Signer`
- `SigningKeyCache`
- `ClockSkew`
- `SigV4AuthScheme`
- `AwsAuthProperties.merge`
- `AwsCredentials`
- `SecretRef`
- `StaticCredentialsProvider`
- `EnvironmentCredentialsProvider`
- `ProfileCredentialsProvider`
- `CredentialsProviderChain`
- `IdentityCache`
- `AwsFunctionTable.standard`
- `AwsFunctions.partition`
- `AwsFunctions.parseArn`
- `PartitionMetadata`
- `AwsBuiltIns.fill`
- `AwsRestJson1.protocol`
- `RestJson1ErrorParser.parse`
- `AwsDefaults.apply`
- `RegionResolver.resolve`
- `UserAgent`
- `InvocationId.generate`
- `AwsInterceptors`
- `AwsRetryClassifier`
- `AwsChecksumDefaults.policy`
- `AwsPlugin.standard`
- `passesOfficialVectors`
- `freshSignaturePerAttempt`
- `failsClosedWithoutSecrets`
- `canonicalizesPathQueryAndHeaders`
- `payloadHashRules`
- `correctsLargeSkewOnly`
- `skewCodeRetriesOnceThroughPipeline`
- `chainUsesDocumentedOrder`
- `stopsOnMalformedSource`
- `profileFilesParseAndLimit`
- `singleFlightRefresh`
- `neverReturnsExpiredIdentity`
- `cancelledWaiterLeavesRefreshRunning`
- `cancelledLeaderHandsOverToWaiter`
- `partitionResolution`
- `builtInsComeFromSnapshot`
- `endpointSuppliesCoherentSigningProperties`
- `parsesErrorCodeSources`
- `rejectsEventStreamsAndWrongContentType`
- `regionPrecedence`
- `userAgentAndInvocationId`
- `interceptorOrderIsStable`
- `classifiesThrottlingTransientAndOther`
- `freshSignatureOnRetry`
- `genericPackagesNeverImportAws`
- `genericPackagesHaveNoServiceBranches`
- `signedRequestIsTransmittedUnchanged`
- `retryAgainstLoopbackResigns`
- `sigv4 fixture index`
- `signSliceRequest`
- `identityCacheHit`

#### Algorithms
1. Implement Canonical, SigV4Signer, SigningKeyCache, and ClockSkew against the Signer, Identity, and SigningError contracts from smithy.client, failing closed without secrets and signing again on each attempt.
2. Implement AwsCredentials with SecretRef, the static, environment, and profile providers, CredentialsProviderChain in documented order, and IdentityCache with single-flight refresh, returning the generic IdentityError created by t10; ProfileCredentialsProvider reads files through the smithy.client SharedConfigFile.parse from t11 and defines no second parser.
3. Implement AwsFunctionTable.standard, AwsFunctions.partition and parseArn, AwsBuiltIns.fill, AwsRestJson1.protocol with RestJson1ErrorParser.parse, AwsDefaults.apply, RegionResolver.resolve, UserAgent, InvocationId.generate, AwsInterceptors, AwsRetryClassifier, AwsChecksumDefaults.policy, and AwsPlugin.standard.
4. Until the partitions acquisition blocker clears, create src/smithy/aws/endpoints/partitions.nupp by hand as a PartitionMetadata stand-in holding only the aws partition (dnsSuffix amazonaws.com, regionRegex for the standard commercial regions, and the slice region us-west-2), so functions.nupp imports a module that exists and smithy-aws check passes. When the vendored file arrives, the generator replaces it in place under the same module name.
5. Until the acquisition blockers clear, endpointstest partitionResolution and sigv4test passesOfficialVectors call test.suite.skip naming the blocker, so the suite exits 0 and the runner reports them as skipped, never as passed.
6. No generic package may import smithy.aws or branch on a service name.

#### Lifecycle and failure
- Generated boundary: packages/smithy-aws/src/smithy/aws/endpoints/partitions.nupp is a hand-written single-partition stand-in until the vendored partitions file is acquired, then it is generated from that file and never edited by hand.
- Rollback: Revert this task's commit; packages/smithy-aws is removed; generic packages are unchanged.
- Rollback: Re-run sh scripts/bootstrap.sh --verify and the previous task's commands to confirm the tree is back at the prior green state.

#### Integration
- Depends on merged phase `t12b-native-transport`.
- Exchanged types and package boundaries are those in the accepted `design-transport` records.

#### Tests
- `packages/smithy-aws/tests/sigv4test.nupp::passesOfficialVectors`
- `packages/smithy-aws/tests/sigv4test.nupp::freshSignaturePerAttempt`
- `packages/smithy-aws/tests/sigv4test.nupp::failsClosedWithoutSecrets`
- `packages/smithy-aws/tests/canonicaltest.nupp::canonicalizesPathQueryAndHeaders`
- `packages/smithy-aws/tests/canonicaltest.nupp::payloadHashRules`
- `packages/smithy-aws/tests/skewtest.nupp::correctsLargeSkewOnly`
- `packages/smithy-aws/tests/skewtest.nupp::skewCodeRetriesOnceThroughPipeline`
- `packages/smithy-aws/tests/credentialstest.nupp::chainUsesDocumentedOrder`
- `packages/smithy-aws/tests/credentialstest.nupp::stopsOnMalformedSource`
- `packages/smithy-aws/tests/credentialstest.nupp::profileFilesParseAndLimit`
- `packages/smithy-aws/tests/cachetest.nupp::singleFlightRefresh`
- `packages/smithy-aws/tests/cachetest.nupp::neverReturnsExpiredIdentity`
- `packages/smithy-aws/tests/cachetest.nupp::cancelledWaiterLeavesRefreshRunning`
- `packages/smithy-aws/tests/cachetest.nupp::cancelledLeaderHandsOverToWaiter`
- `packages/smithy-aws/tests/endpointstest.nupp::partitionResolution`
- `packages/smithy-aws/tests/endpointstest.nupp::builtInsComeFromSnapshot`
- `packages/smithy-aws/tests/endpointstest.nupp::endpointSuppliesCoherentSigningProperties`
- `packages/smithy-aws/tests/restjson1test.nupp::parsesErrorCodeSources`
- `packages/smithy-aws/tests/restjson1test.nupp::rejectsEventStreamsAndWrongContentType`
- `packages/smithy-aws/tests/defaultstest.nupp::regionPrecedence`
- `packages/smithy-aws/tests/defaultstest.nupp::userAgentAndInvocationId`
- `packages/smithy-aws/tests/defaultstest.nupp::interceptorOrderIsStable`
- `packages/smithy-aws/tests/retrytest.nupp::classifiesThrottlingTransientAndOther`
- `packages/smithy-aws/tests/retrytest.nupp::freshSignatureOnRetry`
- `packages/smithy-aws/tests/boundarytest.nupp::genericPackagesNeverImportAws`
- `packages/smithy-aws/tests/boundarytest.nupp::genericPackagesHaveNoServiceBranches`
- `packages/smithy-aws/tests/networktest.nupp::signedRequestIsTransmittedUnchanged`
- `packages/smithy-aws/tests/networktest.nupp::retryAgainstLoopbackResigns`

#### Commands
- `sh scripts/pkg.sh smithy-aws check`
- `sh scripts/pkg.sh smithy-aws test`

#### Decisions implemented
- Architecture decisions: `A3`, `A9`, `A12`.
- Reference mappings: `R6`.
- Schema extensions: none added by this phase.
- Endpoint roles: `provider-functions`, `context-parameters`.
- Runtime roles: `identity-resolution`, `request-signing`.
- Major component contracts: `identity-credentials`, `auth-signing`, `aws-shared-behavior`, `service-customizations`, `protocol-implementations`.
### D14: t14b-endpoint-compiler

#### Files
- `packages/smithy-endpoint-compiler/src/smithy/endpointcompiler/init.nupp` — **create**: Public module of smithy.endpointcompiler, used only at generation time.
- `packages/smithy-endpoint-compiler/src/smithy/endpointcompiler/compiler.nupp` — **create**: Compiler entry point running the five-stage pipeline.
- `packages/smithy-endpoint-compiler/src/smithy/endpointcompiler/cfg.nupp` — **create**: Ruleset to control-flow graph.
- `packages/smithy-endpoint-compiler/src/smithy/endpointcompiler/bdd.nupp` — **create**: Control-flow graph to reduced ordered binary decision diagram.
- `packages/smithy-endpoint-compiler/src/smithy/endpointcompiler/sifting.nupp` — **create**: BDD sifting optimization for node count.
- `packages/smithy-endpoint-compiler/src/smithy/endpointcompiler/reversal.nupp` — **create**: BDD node reversal into evaluation order.
- `packages/smithy-endpoint-compiler/src/smithy/endpointcompiler/emit.nupp` — **create**: Bytecode emission with sorted tables and the section layout that Bytecode.decode reads.
- `packages/smithy-endpoint-compiler/tests/compiletest.nupp` — **create**: Compiler pipeline tests.
- `packages/smithy-endpoint-compiler/tests/determinismtest.nupp` — **create**: Deterministic artifact tests.
- `packages/smithy-endpoint-compiler/bench/compile.bench.nupp` — **create**: nupp bench program for compile cost, which is part of the generation budget.
- `packages/smithy-endpoints/tests/vectorstest.nupp` — **create**: Smithy endpoint test vectors run against both resolvers.
- `packages/smithy-endpoints/tests/differentialtest.nupp` — **create**: Decision-tree versus evaluator differential tests.
- `packages/smithy-endpoints/tests/fuzztest.nupp` — **create**: Malformed-program fuzzing of the decoder and evaluator.
- `packages/smithy-endpoints/bench/resolve.bench.nupp` — **create**: nupp bench program for evaluation cost and allocation per resolution.
- `scripts/bootstrap.sh` — **modify**: Add test roots to package manifests once the packages they reach exist.
- `scripts/test-bootstrap.sh` — **modify**: Assert the added test roots.

#### Symbols and signatures
- Normative source designs: `design-transport`, `design-foundation`. Their accepted records above define complete signatures and behavior.
- `smithy.endpointcompiler exports`
- `BytecodeCompiler.compile`
- `BytecodeCompiler.encode`
- `CompileError`
- `Cfg`
- `CfgNode`
- `CfgBuilder.build`
- `Bdd`
- `BddNode`
- `BddBuilder.build`
- `BddSifting.optimize`
- `BddReversal.reverse`
- `BytecodeWriter.write`
- `compiledSliceMatchesTree`
- `rejectsUnregisteredFunction`
- `identicalRulesetsYieldIdenticalBytes`
- `siftingReducesOrKeepsNodeCount`
- `compileSliceRuleset`
- `vectorsPassForBytecodeResolver`
- `vectorsPassForDecisionTreeResolver`
- `treeAndEvaluatorAgreeOnVectors`
- `treeAndEvaluatorAgreeOnRandomContexts`
- `mutatedProgramsNeverExecuteUnvalidated`
- `limitsStopRunawayPrograms`
- `resolveSliceEndpoint`
- `smithy.endpoints manifest`

#### Algorithms
1. Implement BytecodeCompiler.compile as rule set to CfgBuilder.build to BddBuilder.build to BddSifting.optimize and BddReversal.reverse to BytecodeWriter.write, producing deterministic, versioned stack-VM bytecode, and BytecodeCompiler.encode.
2. Refuse a rule set that calls a function not registered in the given FunctionTable with CompileError.
3. Add the vector, differential, and fuzz suites and the resolve bench to smithy-endpoints, comparing BytecodeEndpointResolver with DecisionTreeEndpointResolver on every vector and on random contexts.
4. smithy.endpointcompiler is a build-time package; no runtime or generated package imports it. The vector, differential, and fuzz suites compile programs with it, so add ../smithy-endpoint-compiler/src as the smithy-endpoints test root in scripts/bootstrap.sh and test-bootstrap.sh, then rerun sh scripts/bootstrap.sh --force; the boundary check keeps smithy-endpoints src from importing it.

#### Lifecycle and failure
- Rollback: Revert this task's commit; packages/smithy-endpoint-compiler and the added endpoint suites are removed.
- Rollback: Re-run sh scripts/bootstrap.sh --verify and the previous task's commands to confirm the tree is back at the prior green state.

#### Integration
- Depends on merged phase `t13b-aws-provider`.
- Exchanged types and package boundaries are those in the accepted `design-transport`, `design-foundation` records.

#### Tests
- `packages/smithy-endpoint-compiler/tests/compiletest.nupp::compiledSliceMatchesTree`
- `packages/smithy-endpoint-compiler/tests/compiletest.nupp::rejectsUnregisteredFunction`
- `packages/smithy-endpoint-compiler/tests/determinismtest.nupp::identicalRulesetsYieldIdenticalBytes`
- `packages/smithy-endpoint-compiler/tests/determinismtest.nupp::siftingReducesOrKeepsNodeCount`
- `packages/smithy-endpoints/tests/vectorstest.nupp::vectorsPassForBytecodeResolver`
- `packages/smithy-endpoints/tests/vectorstest.nupp::vectorsPassForDecisionTreeResolver`
- `packages/smithy-endpoints/tests/differentialtest.nupp::treeAndEvaluatorAgreeOnVectors`
- `packages/smithy-endpoints/tests/differentialtest.nupp::treeAndEvaluatorAgreeOnRandomContexts`
- `packages/smithy-endpoints/tests/fuzztest.nupp::mutatedProgramsNeverExecuteUnvalidated`
- `packages/smithy-endpoints/tests/fuzztest.nupp::limitsStopRunawayPrograms`

#### Commands
- `sh scripts/bootstrap.sh --force`
- `sh scripts/bootstrap.sh --verify`
- `sh scripts/test-bootstrap.sh`
- `sh scripts/pkg.sh smithy-compat run src/smithy/compat/main.nupp boundaries --root ../..`
- `sh scripts/pkg.sh smithy-endpoint-compiler check`
- `sh scripts/pkg.sh smithy-endpoint-compiler test`
- `sh scripts/pkg.sh smithy-endpoints test`
- `sh scripts/pkg.sh smithy-endpoints bench --file bench/resolve.bench.nupp --forks 10 --json`

#### Decisions implemented
- Architecture decisions: `A10`.
- Reference mappings: `R6`.
- Schema extensions: none added by this phase.
- Endpoint roles: `compiler`.
- Runtime roles: none added by this phase.
- Major component contracts: `endpoint-resolution`.
### D15: t15b-code-generator

#### Files
- `packages/smithy-codegen/nupp/capabilities.json` — **create**: Advertise the generator capability that the Nupp build host selects.
- `packages/smithy-codegen/src/smithy/codegen/init.nupp` — **create**: Declare module smithy.codegen, re-export its public names, and export the top-level generate function that the generator worker calls for API 1.
- `packages/smithy-codegen/src/smithy/codegen/context.nupp` — **create**: Define the request, artifacts, context, and generation error.
- `packages/smithy-codegen/src/smithy/codegen/integration.nupp` — **create**: Define the CodegenIntegration extension surface and its stable ordering.
- `packages/smithy-codegen/src/smithy/codegen/manifest.nupp` — **create**: Define the provenance manifest written last from formatted bytes.
- `packages/smithy-codegen/src/smithy/codegen/symbols.nupp` — **create**: Assign Nupp symbols and names for every shape in one generation.
- `packages/smithy-codegen/src/smithy/codegen/lowering.nupp` — **create**: Lower Smithy shapes to Nupp types in one place.
- `packages/smithy-codegen/src/smithy/codegen/imports.nupp` — **create**: Compute minimal sorted imports per artifact.
- `packages/smithy-codegen/src/smithy/codegen/writer.nupp` — **create**: Provide an indentation- and import-aware source writer.
- `packages/smithy-codegen/src/smithy/codegen/models.nupp` — **create**: Generate records, tagged unions, and literal unions for structures, unions, and enums.
- `packages/smithy-codegen/src/smithy/codegen/errors.nupp` — **create**: Generate modeled error records and the generated type registry.
- `packages/smithy-codegen/src/smithy/codegen/schemas.nupp` — **create**: Generate schema descriptors and operation schemas as literal constructor calls.
- `packages/smithy-codegen/src/smithy/codegen/client.nupp` — **create**: Generate thin service clients and service-configuration helpers as part of Phases.generateArtifacts.
- `packages/smithy-codegen/src/smithy/codegen/phases.nupp` — **create**: Implement the eight ordered generation phases as small functions over the context.
- `packages/smithy-codegen/src/smithy/codegen/generator.nupp` — **create**: Implement NuppCodeGenerator, whose static generate runs the phases; smithy.codegen's top-level generate delegates to it.
- `packages/smithy-codegen/tests/generatortest.nupp` — **create**: Test the eight phases, collisions, undeclared reads, out-of-root writes, and deadline behavior.
- `packages/smithy-codegen/tests/symbolstest.nupp` — **create**: Test naming tables and collision resolution.
- `packages/smithy-codegen/tests/loweringtest.nupp` — **create**: Test lowering and the prelude property test.
- `packages/smithy-codegen/tests/goldentest.nupp` — **create**: Compare every generated slice file and the manifest byte for byte, and rebuild a clean tree.
- `packages/smithy-codegen/tests/errorsgentest.nupp` — **create**: Test generated modeled errors, unions, and open enums.
- `packages/smithy-codegen/tests/integrationtest.nupp` — **create**: Test integration ordering and failure isolation.
- `packages/smithy-codegen/tests/clientgentest.nupp` — **create**: Test thin client generation, its golden output, and unsupported-feature rejection.
- `packages/smithy-codegen/tests/fixtures/golden/slice/client.nupp.golden` — **create**: Golden expected output of ClientGenerator for the slice model.
- `packages/smithy-codegen/tests/fixtures/golden/index.json` — **create**: List the golden files of the slice generation and the expected manifest digest.
- `packages/smithy-codegen/bench/generate.bench.nupp` — **create**: Benchmark generation time, peak memory, and generated bytes per operation.
- `services/slice/codegen.json` — **create**: The generator instance configuration for example.slice used by the t15 golden and clean-tree generation tests and by t17's committed generation.
- `packages/smithy-dynamic/src/smithy/dynamic/support.nupp` — **create**: Define the accepted UnsupportedFeature and FeatureSupport contract used by ClientGenerator and, in t16, DynamicClient creation.
- `scripts/bootstrap.sh` — **modify**: Add ../smithy-dynamic/src to the smithy-codegen include roots so the generator can consume the shared feature-support contract.
- `scripts/test-bootstrap.sh` — **modify**: Assert the smithy-codegen manifest includes the shared smithy-dynamic source root.

#### Symbols and signatures
- Normative source designs: `design-models`, `design-compatibility`, `design-pipeline`, `design-foundation`. Their accepted records above define complete signatures and behavior, with the phase-allocation and generated-path amendments below.
- `capabilities.json`
- `smithy.codegen exports`
- `generate`
- `GeneratorRequest`
- `GenerationError`
- `Artifact`
- `GenerationContext`
- `CodegenIntegration`
- `IntegrationRunner`
- `IntegrationRunner.run`
- `FileDigest`
- `GenerationManifest`
- `Symbol`
- `SymbolTable`
- `SymbolProvider`
- `SymbolProvider.symbolFor`
- `SymbolProvider.assign`
- `Naming`
- `TypeLowering`
- `TypeLowering.lower`
- `ImportResolver`
- `ImportResolver.imports`
- `SourceWriter`
- `RecordGenerator`
- `RecordGenerator.generate`
- `UnionGenerator`
- `UnionGenerator.generate`
- `EnumGenerator`
- `EnumGenerator.generate`
- `ErrorGenerator`
- `ErrorGenerator.generate`
- `GeneratedTypeRegistry`
- `GeneratedTypeRegistry.build`
- `TypeRegistryGenerator`
- `TypeRegistryGenerator.generate`
- `SchemaGenerator`
- `SchemaGenerator.generate`
- `ClientGenerator`
- `ClientGenerator.generate`
- `UnsupportedFeature`
- `FeatureSupport`
- `FeatureSupport.check`
- `Phases`
- `Phases.validateModel`
- `Phases.projectService`
- `Phases.assignSymbols`
- `Phases.generateArtifacts`
- `Phases.runIntegrations`
- `Phases.resolveCollisions`
- `Phases.formatArtifacts`
- `Phases.writeManifest`
- `NuppCodeGenerator`
- `NuppCodeGenerator.generate`
- `runsPhasesInOrder`
- `rejectsCollisionNamingBothOwners`
- `rejectsUndeclaredReadAndOutOfRootWrite`
- `keepsLastGoodOutputOnCancel`
- `namingTables`
- `collisionSuffixIsStable`
- `rejectsHostileNames`
- `lowersEveryPreludeShape`
- `rejectsUnsupportedCombination`
- `slicesMatchGolden`
- `cleanTreeRebuildIsIdentical`
- `generatedSliceCompilesWithZeroDiagnostics`
- `buildsModeledAndUnknownErrors`
- `unionAndEnumUnknownRoundTrip`
- `runsInOrderByIntegerThenName`
- `reportsEveryFailureNamingIntegration`
- `emitsThinMethodsOnly`
- `generatedClientMatchesGolden`
- `refusesUnsupportedFeatures`
- `golden index`
- `slice client golden`
- `slice generator options`
- `generateSlice`

#### Algorithms
1. Implement NuppCodeGenerator.generate hosted by generator API 1 through capabilities.json, running Phases in order: validateModel, projectService, assignSymbols, generateArtifacts, runIntegrations, resolveCollisions, formatArtifacts, writeManifest.
2. Implement SymbolProvider with stable collision suffixes and hostile-name rejection, TypeLowering, ImportResolver, SourceWriter, the record, union, enum, error, schema, type-registry, and client generators, CodegenIntegration with IntegrationRunner ordering by integer then name, and GenerationManifest with file digests. Before ClientGenerator, implement UnsupportedFeature and FeatureSupport.check in their accepted smithy.dynamic support module; ClientGenerator emits only thin methods over ClientPipeline and refuses unsupported features through that shared contract. t16 consumes the same contract without redefining it.
3. Refuse undeclared reads and writes outside the output root, keep the last good output on cancellation, and verify the formatter entry is available to a generator worker.
4. goldentest runs NuppCodeGenerator.generate over services/slice/model with services/slice/codegen.json into packages/smithy-codegen/build/generated-slice, which is the module root, so the outputs land at example/slice/init.nupp, example/slice/client.nupp, and so on and derive the canonical names example.slice and example.slice.client (nupp docs/learn/language/modules.md, Canonical names). goldentest compares each output file with the path and SHA-256 recorded in tests/fixtures/golden/index.json; record those digests from the first successful generation in index.json, so no golden copy outside the designed fixtures is needed.
5. This phase allocation supersedes the r2 plan's t16 creation of UnsupportedFeature and FeatureSupport and t17 creation of ClientGenerator and services/slice/codegen.json. Add ../smithy-dynamic/src to the smithy-codegen include roots through scripts/bootstrap.sh, assert it in scripts/test-bootstrap.sh, and run sh scripts/bootstrap.sh --force then --verify before the package checks. t16 consumes the support contract created here; t17 consumes the generator and options created here to commit and exercise the generated service.
6. Keep the cross-package loaded-versus-generated schema parity suite in t17, after the generated service tree is committed; t15 proves the generator locally through its golden, clean-tree, and generated-registry tests.

#### Lifecycle and failure
- Rollback: Revert this task's commit; packages/smithy-codegen, the pre-created smithy.dynamic support module, and the smithy-codegen manifest amendment are removed while the t01 smithy-dynamic package manifest remains.
- Rollback: Re-run sh scripts/bootstrap.sh --verify and the previous task's commands to confirm the tree is back at the prior green state.

#### Integration
- Depends on merged phase `t14b-endpoint-compiler`.
- Exchanged types and package boundaries are those in the accepted `design-models` records.

#### Tests
- `packages/smithy-codegen/tests/generatortest.nupp::runsPhasesInOrder`
- `packages/smithy-codegen/tests/generatortest.nupp::rejectsCollisionNamingBothOwners`
- `packages/smithy-codegen/tests/generatortest.nupp::rejectsUndeclaredReadAndOutOfRootWrite`
- `packages/smithy-codegen/tests/generatortest.nupp::keepsLastGoodOutputOnCancel`
- `packages/smithy-codegen/tests/symbolstest.nupp::namingTables`
- `packages/smithy-codegen/tests/symbolstest.nupp::collisionSuffixIsStable`
- `packages/smithy-codegen/tests/symbolstest.nupp::rejectsHostileNames`
- `packages/smithy-codegen/tests/loweringtest.nupp::lowersEveryPreludeShape`
- `packages/smithy-codegen/tests/loweringtest.nupp::rejectsUnsupportedCombination`
- `packages/smithy-codegen/tests/goldentest.nupp::slicesMatchGolden`
- `packages/smithy-codegen/tests/goldentest.nupp::cleanTreeRebuildIsIdentical`
- `packages/smithy-codegen/tests/goldentest.nupp::generatedSliceCompilesWithZeroDiagnostics`
- `packages/smithy-codegen/tests/errorsgentest.nupp::buildsModeledAndUnknownErrors`
- `packages/smithy-codegen/tests/errorsgentest.nupp::unionAndEnumUnknownRoundTrip`
- `packages/smithy-codegen/tests/integrationtest.nupp::runsInOrderByIntegerThenName`
- `packages/smithy-codegen/tests/integrationtest.nupp::reportsEveryFailureNamingIntegration`
- `packages/smithy-codegen/tests/clientgentest.nupp::emitsThinMethodsOnly`
- `packages/smithy-codegen/tests/clientgentest.nupp::generatedClientMatchesGolden`
- `packages/smithy-codegen/tests/clientgentest.nupp::refusesUnsupportedFeatures`

#### Commands
- `sh scripts/bootstrap.sh --force`
- `sh scripts/bootstrap.sh --verify`
- `sh scripts/pkg.sh smithy-codegen check`
- `sh scripts/pkg.sh smithy-codegen test`
- `sh scripts/pkg.sh smithy-codegen bench --file bench/generate.bench.nupp --forks 12 --json`

#### Decisions implemented
- Architecture decisions: `A1`, `A11`, `A13`.
- Reference mappings: `R3`, `R7`.
- Schema extensions: none added by this phase.
- Endpoint roles: none added by this phase.
- Runtime roles: `codegen-director`, `codegen-integration`.
- Major component contracts: `codegen-orchestration`, `symbol-type-dependency-resolution`, `generated-models-errors`.
### D16: t16b-dynamic-client

#### Files
- `scripts/bootstrap.sh` — **modify**: Add `../smithy-transport/src` to the generated smithy-dynamic source roots so DynamicClient can compose the default transport without a hand-edited manifest.
- `scripts/test-bootstrap.sh` — **modify**: Assert that bootstrap generates the smithy-dynamic manifest with the smithy.transport source root in dependency order.
- `packages/smithy-dynamic/nupp.lua` — **generate**: Regenerate the manifest from scripts/bootstrap.sh; do not edit it by hand.
- `packages/smithy-dynamic/src/smithy/dynamic/init.nupp` — **create**: Public module of smithy.dynamic; exports the dynamic client and its creation error, and imports no code-generation package.
- `packages/smithy-dynamic/src/smithy/dynamic/errors.nupp` — **create**: The creation error of the dynamic client.
- `packages/smithy-dynamic/src/smithy/dynamic/client.nupp` — **create**: DynamicClient: loads a model at run time and invokes any operation of the selected service with document input and output through the shared pipeline.
- `packages/smithy-dynamic/tests/dynamicclienttest.nupp` — **create**: Dynamic client creation, call, error, and lifecycle tests over ScriptedTransport.
- `packages/smithy-dynamic/bench/dynamic.bench.nupp` — **create**: Benchmark of dynamic client creation from a loaded model; the post-checkpoint completion phase adds the generated-versus-dynamic call variant after SliceClient exists.
- `packages/smithy-dynamic/bench/dynamic.baseline.json` — **generate**: Committed baseline for the dynamic.create case; the post-checkpoint completion phase refreshes it in the same reviewed change that adds the generated-versus-dynamic call variant.
- `tools/behavior/segment-gate.json` — **create**: Versioned `assess-sdk-behavior` build-mode configuration. It records source identity `smithy-nupp`, SCP SDK identity `nupp`, the exact reviewed SCP revision, the pinned build-tool distribution and digest, the exact offline scopes or leaves approved by the prerequisite task, and the retained output directory.
- `scripts/check-behavior.sh` — **create**: Portable CI entry point that validates segment-gate.json, verifies the pinned assessment tool and SCP checkout, runs the configured offline behavioral build, and preserves its canonical JSON and TAP artifacts.
- `scripts/test-behavior-gate.sh` — **create**: Shell tests with fake assessment and SCP commands that prove argument construction, pin checks, artifact retention, and exit-code propagation.
- `.github/workflows/smithy-nupp.yml` — **modify**: Install the approved pinned assessment tool, acquire the exact approved SCP revision, run check-behavior.sh inside the existing `Smithy Nupp` job, and upload the behavioral artifacts even when the gate fails.

#### Symbols and signatures
- Normative source designs: `design-compatibility`. Their accepted records above define behavior with the t11 TransportFactory refinement: DynamicClient.create supplies the private default factory when it calls ConfigSourceLoader.resolve.
- `smithy.dynamic exports`
- `DynamicClientError`
- `DynamicClient`
- `DefaultTransportFactory`
- `DefaultTransportFactory:create`
- `DynamicClient.create`
- `DynamicClient:call`
- `DynamicClient.close`
- `invokesEveryOperationOfTheService`
- `rejectsUnsupportedFeaturesAtCreate`
- `unknownOperationAndInvalidInputAreNamed`
- `closeDoubleCloseAndUseAfterClose`
- `creationFailureReleasesLease`
- `neverLoadsCodegen`
- `defaultTransportFactoryIsWired`
- `createFromModel`
- `smithy.dynamic bench baseline`
- `segment-gate.json`
- `check-behavior.sh`
- `test-behavior-gate.sh`
- `assessment.build.json`
- `assessment.tap`
- `smithy.dynamic generated transport root`
- `bootstrap dynamic transport root assertion`

#### Algorithms
1. Implement DynamicClient.create from a Model, a service ShapeId, ClientOptions, and providers, resolving configuration through ConfigSourceLoader and returning DynamicClientError wrapping LoadError, and DynamicClient:call through ClientPipeline.execute. A private DefaultTransportFactory implements the t11 interface; its `create` method constructs `NuppHttpTransport(TransportOptions{})`, and DynamicClient.create passes that adapter as the fourth ConfigSourceLoader.resolve argument. This is composition only: smithy.client remains independent of smithy.transport, and a caller-supplied transport still bypasses the factory. `defaultTransportFactoryIsWired` creates and closes a client with no explicit transport, proving the default is claimed, then creates one with ScriptedTransport and proves that leased transport remains open.
2. Use the FeatureSupport.check contract created by t15 to reject unsupported features at create, and implement named UnknownOperation and InvalidInput errors, close, double close, use after close, and release of the transport lease when creation fails.
3. smithy.dynamic never imports smithy.codegen.
4. Run the loaded slice model's GetItem operation end to end through DynamicClient, ClientPipeline, restJson1, endpoint resolution, auth selection, and ScriptedTransport. The post-checkpoint completion phase adds the generated-client comparison to dynamic.bench.nupp and records the expanded baseline after SliceClient exists.
5. Add `../smithy-transport/src` to smithy-dynamic's source roots through scripts/bootstrap.sh, assert that exact generated root in scripts/test-bootstrap.sh, and run bootstrap with `--force` then `--verify` before package checks. packages/smithy-dynamic/nupp.lua remains generated and is never edited by hand.
6. Do not start the behavioral-gate work until the ordered manual prerequisite task records a reviewed SCP revision that registers the `nupp` backend, an immutable CI-consumable assessment-tool distribution, and exact offline scopes or leaves for the vertical segment. If any prerequisite is unavailable, leave that task open and t16b blocked; package tests or the milestone report are not substitutes.
7. check-behavior.sh reads only the committed segment-gate.json values, rejects placeholders or a mismatched tool digest, verifies that the SCP checkout HEAD equals the recorded revision and exposes the `nupp` backend, and invokes `sdk-behavior-assess run` with source `smithy-nupp`, the repository root as source-path, SDK `nupp`, the verified SCP checkout, every configured scope or leaf, TAP format, no live tests, no benchmarks, and the configured build output. This is the destination-CI implementation of `assess-sdk-behavior --mode build`.
8. Keep the behavioral run in the existing `Smithy Nupp` job rather than introducing a new required check. Upload the complete run directory with `if: always()` so assessment.build.json, assessment.tap, environment metadata, lane results, stdout, and stderr survive both passing and failing runs.
9. Preserve build-mode semantics exactly: PASS, XFAIL, and UNSUPPORTED do not fail the gate; FAIL or XPASS exits 1; ERROR or a blocked lane exits 2; and an invalid record exits 3. The workflow propagates every nonzero code after retaining the artifacts.

#### Lifecycle and failure
- Generated boundary: packages/smithy-dynamic/bench/dynamic.baseline.json is written by nupp bench --accept only when absent; reruns compare against it and never rewrite it.
- Behavioral artifacts live under the ignored build directory and are retained by CI; they are never committed as a passing snapshot or rewritten into an expectation.
- Rollback: Revert this task's commit; the dynamic client, errors, tests, benchmarks, behavioral wrapper and generated manifest change are removed, scripts/bootstrap.sh again generates the prior smithy-dynamic roots, and the existing workflow loses only the added gate steps while the t15 support module and the other t01 package manifests remain.
- Rollback: Re-run sh scripts/bootstrap.sh --verify and the previous task's commands to confirm the tree is back at the prior green state.

#### Integration
- Depends on merged phase `t15b-code-generator`.
- Depends on the ordered manual `t16b-behavior-gate-prerequisite` task and consumes its exact reviewed tool, SCP, backend, scope, acquisition, and artifact values without widening them.
- Consumes the t11 TransportFactory interface and the t12 public NuppHttpTransport constructor at this first concrete default-composition point. The private adapter lives in smithy.dynamic; neither smithy.client nor smithy.transport gains a reverse dependency.
- Exchanged types and package boundaries are those in the accepted `design-compatibility` records, with the reviewed factory refinement above taking precedence over their implicit factory reference.

#### Tests
- `packages/smithy-dynamic/tests/dynamicclienttest.nupp::invokesEveryOperationOfTheService`
- `packages/smithy-dynamic/tests/dynamicclienttest.nupp::rejectsUnsupportedFeaturesAtCreate`
- `packages/smithy-dynamic/tests/dynamicclienttest.nupp::unknownOperationAndInvalidInputAreNamed`
- `packages/smithy-dynamic/tests/dynamicclienttest.nupp::closeDoubleCloseAndUseAfterClose`
- `packages/smithy-dynamic/tests/dynamicclienttest.nupp::creationFailureReleasesLease`
- `packages/smithy-dynamic/tests/dynamicclienttest.nupp::neverLoadsCodegen`
- `packages/smithy-dynamic/tests/dynamicclienttest.nupp::defaultTransportFactoryIsWired`
- `scripts/test-behavior-gate.sh::passes_exact_pinned_arguments`
- `scripts/test-behavior-gate.sh::rejects_tool_or_scp_pin_mismatch`
- `scripts/test-behavior-gate.sh::retains_json_and_tap_on_failure`
- `scripts/test-behavior-gate.sh::propagates_build_exit_codes`
- `scripts/test-bootstrap.sh::smithy_dynamic_includes_transport_root`

#### Commands
- `sh scripts/bootstrap.sh --force`
- `sh scripts/bootstrap.sh --verify`
- `sh scripts/test-bootstrap.sh`
- `sh scripts/pkg.sh smithy-dynamic check`
- `sh scripts/pkg.sh smithy-dynamic test`
- `sh -c 'mkdir -p build && if [ -f packages/smithy-dynamic/bench/dynamic.baseline.json ]; then sh scripts/pkg.sh smithy-dynamic bench --file bench/dynamic.bench.nupp --forks 10 --baseline bench/dynamic.baseline.json --margin 10 --json > build/dynamic.bench.json; else sh scripts/pkg.sh smithy-dynamic bench --file bench/dynamic.bench.nupp --forks 10 --baseline bench/dynamic.baseline.json --accept --json > build/dynamic.bench.json; fi'`
- `sh scripts/test-behavior-gate.sh`
- `sh scripts/check-behavior.sh`

#### Decisions implemented
- Architecture decisions: `A1`, `A5`, `A7`.
- Reference mappings: `R3`.
- Schema extensions: none added by this phase.
- Endpoint roles: none added by this phase.
- Runtime roles: none added by this phase.
- Major component contracts: `dynamic-clients`.

## Breaking changes from previous version

None. There is no legacy Smithy Nupp SDK. Public commitments introduced by
these pre-release phases are tracked as one-way doors and validated before a
preview release.

PRs: split

## Tasks

- [x] `smithy-nupp-rewrite-phase-t08b-codec-protocol` Phase t08b: Build the smithy.codec JSON codec and the restJson1 protocol
  - [x] `smithy-nupp-rewrite-t08b-codec-protocol` Build the smithy.codec JSON codec and the restJson1 protocol (AR1, AR2, AR3, AR4, AR5, AR6, §D8)
    - Deliver every file and symbol in §D8 with the behavior and boundaries defined there.
    - Pass every test and command in §D8, plus the destination `Smithy Nupp` CI check.
    - The bench records encodeSdk, encodeReference, decodeSdk, and decodeReference medians in its --json output. Nupp never gates durations (docs/learn/performance/benchmarks.md, Run gates), so the 2.0x A8 budget of U-codec-performance is recorded, not gated, here; U-codec-performance stays open for the performance validation lane and the gate to decide from the recorded ratio.
    - restJson1 merges the endpoint base path into the request and sanitizes error codes.
    - Keep compiler commit `6fd533a0bd2ab333ea1b4122627714e64002135b`, the Nupp-only implementation boundary, and the accepted r2 compatibility policy.
    - Roll back only by the procedure in §D8, then rerun the preceding phase's commands.
    - Door: one-way: phase t08b adds reviewed SDK packages, public contracts, or generated surfaces that later phases consume.
- [ ] `smithy-nupp-rewrite-phase-t09b-http-binding` Phase t09b: Build smithy.binding HTTP binding extensions and wrappers
  - [ ] `smithy-nupp-rewrite-t09b-http-binding` Build smithy.binding HTTP binding extensions and wrappers (AR1, AR2, AR3, AR4, AR5, AR6, §D9)
    - Deliver every file and symbol in §D9 with the behavior and boundaries defined there.
    - Pass every test and command in §D9, plus the destination `Smithy Nupp` CI check.
    - Every member location routes through the wrappers and conflicting bindings are rejected.
    - Raw and stream payloads pass through without the codec, and invalid header values fail with a named error.
    - Keep compiler commit `6fd533a0bd2ab333ea1b4122627714e64002135b`, the Nupp-only implementation boundary, and the accepted r2 compatibility policy.
    - Roll back only by the procedure in §D9, then rerun the preceding phase's commands.
    - Door: one-way: phase t09b adds reviewed SDK packages, public contracts, or generated surfaces that later phases consume.
- [ ] `smithy-nupp-rewrite-phase-t10b-client-pipeline` Phase t10b: Build the smithy.client operation pipeline, retry, auth, and errors
  - [ ] `smithy-nupp-rewrite-t10b-client-pipeline` Build the smithy.client operation pipeline, retry, auth, and errors (AR1, AR2, AR3, AR4, AR5, AR6, §D10)
    - Deliver every file and symbol in §D10 with the behavior and boundaries defined there.
    - Pass every test and command in §D10, plus the destination `Smithy Nupp` CI check.
    - Two retries produce the expected phase trace, the input is serialized once, and completion happens exactly once on failure and cancellation.
    - Document and generated-style registries produce byte-identical requests on one ScriptedTransport.
    - Keep compiler commit `6fd533a0bd2ab333ea1b4122627714e64002135b`, the Nupp-only implementation boundary, and the accepted r2 compatibility policy.
    - Roll back only by the procedure in §D10, then rerun the preceding phase's commands.
    - Door: one-way: phase t10b adds reviewed SDK packages, public contracts, or generated surfaces that later phases consume.
- [ ] `smithy-nupp-rewrite-phase-t11b-client-configuration-errors` Phase t11b: Add configuration sources, shared config, redaction, and the public error surface
  - [ ] `smithy-nupp-rewrite-t11b-client-configuration-errors` Add configuration sources, shared config, redaction, and the public error surface (AR1, AR2, AR3, AR4, AR5, AR6, §D11)
    - Deliver every file and symbol in §D11 with the behavior and boundaries defined there.
    - Pass every test and command in §D11, plus the destination `Smithy Nupp` CI check.
    - ConfigSourceLoader.resolve accepts the §D11 provider-neutral TransportFactory, its tests use ScriptedTransportFactory, and smithy.client contains no import of smithy.transport.
    - Every adjacent pair of configuration sources resolves in documented precedence, and the winning source is reported for every key.
    - Error text contains no secret patterns, and hostile error bodies are bounded.
    - Keep compiler commit `6fd533a0bd2ab333ea1b4122627714e64002135b`, the Nupp-only implementation boundary, and the accepted r2 compatibility policy.
    - Roll back only by the procedure in §D11, then rerun the preceding phase's commands.
    - Door: one-way: phase t11b adds reviewed SDK packages, public contracts, or generated surfaces that later phases consume.
- [ ] `smithy-nupp-rewrite-phase-t12b-native-transport` Phase t12b: Build the contained NuppHttpTransport adapter over io.http
  - [ ] `smithy-nupp-rewrite-t12b-native-transport` Build the contained NuppHttpTransport adapter over io.http (AR1, AR2, AR3, AR4, AR5, AR6, §D12)
    - Deliver every file and symbol in §D12 with the behavior and boundaries defined there.
    - Pass every test and command in §D12, plus the destination `Smithy Nupp` CI check.
    - Cancellation during the head wait, the upload, and the body read releases the connection.
    - Pool exhaustion per host and across hosts times out before the request timeout.
    - Keep compiler commit `6fd533a0bd2ab333ea1b4122627714e64002135b`, the Nupp-only implementation boundary, and the accepted r2 compatibility policy.
    - Roll back only by the procedure in §D12, then rerun the preceding phase's commands.
    - Door: one-way: phase t12b adds reviewed SDK packages, public contracts, or generated surfaces that later phases consume.
- [ ] `smithy-nupp-rewrite-phase-t13b-aws-provider` Phase t13b: Build smithy.aws SigV4, credentials, endpoint functions, and defaults
  - [ ] `smithy-nupp-rewrite-t13b-aws-provider` Build smithy.aws SigV4, credentials, endpoint functions, and defaults (AR1, AR2, AR3, AR4, AR5, AR6, §D13)
    - Deliver every file and symbol in §D13 with the behavior and boundaries defined there.
    - Pass every test and command in §D13, plus the destination `Smithy Nupp` CI check.
    - A retry against the loopback peer carries a fresh signature and the same invocation ID.
    - The endpoint, the signing region, and the credential scope agree for the slice vector.
    - Keep compiler commit `6fd533a0bd2ab333ea1b4122627714e64002135b`, the Nupp-only implementation boundary, and the accepted r2 compatibility policy.
    - Roll back only by the procedure in §D13, then rerun the preceding phase's commands.
    - Door: one-way: phase t13b adds reviewed SDK packages, public contracts, or generated surfaces that later phases consume.
- [ ] `smithy-nupp-rewrite-phase-t14b-endpoint-compiler` Phase t14b: Build the endpoint BytecodeCompiler and prove it against both resolvers
  - [ ] `smithy-nupp-rewrite-t14b-endpoint-compiler` Build the endpoint BytecodeCompiler and prove it against both resolvers (AR1, AR2, AR3, AR4, AR5, AR6, §D14)
    - Deliver every file and symbol in §D14 with the behavior and boundaries defined there.
    - Pass every test and command in §D14, plus the destination `Smithy Nupp` CI check.
    - Identical rule sets compile to identical bytes, and sifting never increases the node count.
    - Mutated programs never execute unvalidated, and limits stop runaway programs.
    - Keep compiler commit `6fd533a0bd2ab333ea1b4122627714e64002135b`, the Nupp-only implementation boundary, and the accepted r2 compatibility policy.
    - Roll back only by the procedure in §D14, then rerun the preceding phase's commands.
    - Door: one-way: phase t14b adds reviewed SDK packages, public contracts, or generated surfaces that later phases consume.
- [ ] `smithy-nupp-rewrite-phase-t15b-code-generator` Phase t15b: Build the Nupp code generator for schemas, records, unions, enums, and errors
  - [ ] `smithy-nupp-rewrite-t15b-code-generator` Build the Nupp code generator for schemas, records, unions, enums, and errors (AR1, AR2, AR3, AR4, AR5, AR6, §D15)
    - Deliver every file and symbol in §D15 with the behavior and boundaries defined there.
    - Pass every test and command in §D15, plus the destination `Smithy Nupp` CI check.
    - A clean-tree rebuild of the slice is byte-identical, and the generated slice compiles with zero diagnostics.
    - Every generated slice file matches its digest in fixtures/golden/index.json.
    - Keep compiler commit `6fd533a0bd2ab333ea1b4122627714e64002135b`, the Nupp-only implementation boundary, and the accepted r2 compatibility policy.
    - Roll back only by the procedure in §D15, then rerun the preceding phase's commands.
    - Door: one-way: phase t15b adds reviewed SDK packages, public contracts, or generated surfaces that later phases consume.
- [ ] `smithy-nupp-rewrite-phase-t16b-dynamic-client` Phase t16b: Build smithy.dynamic DynamicClient over the shared pipeline
  - [ ] `smithy-nupp-rewrite-t16b-behavior-gate-prerequisite` Confirm the Nupp behavioral build-gate prerequisites (AR6, §D16) (**MANUAL**)
    - Do not mark this task done until a reviewed SCP revision registers the `nupp` backend and a pinned, immutable AwsSdkOmniBuildTools distribution is installable by the existing `Smithy Nupp` runner.
    - Inspect that SCP revision and approve the exact offline scopes or leaves that cover custom-model build, restJson1 success and modeled error, retry re-signing, endpoint and auth selection, and the runtime-loaded vertical-segment invocation without live AWS calls or benchmarks.
    - Run one dry build against the current destination commit and require assessment.build.json and assessment.tap with the documented build-mode exit semantics.
    - Record the exact tool version and digest, SCP revision, scopes or leaves, runner installation and acquisition commands, permissions, and retained artifact paths in this task's history for the implementation task to copy into segment-gate.json and the workflow.
    - If the backend, distribution, runner access, or exact scope set is unavailable, leave this task open and the phase blocked; do not substitute package tests or the later milestone report.
  - [ ] `smithy-nupp-rewrite-t16b-dynamic-client` Build smithy.dynamic DynamicClient over the shared pipeline (AR1, AR2, AR3, AR4, AR5, AR6, §D16)
    - Deliver every file and symbol in §D16 with the behavior and boundaries defined there.
    - Pass every test and command in §D16, plus the destination `Smithy Nupp` CI check.
    - DynamicClient.create supplies the private §D16 DefaultTransportFactory over the t12 NuppHttpTransport constructor, while an explicit ClientOptions transport bypasses it and remains leased.
    - The existing `Smithy Nupp` job runs the pinned offline `assess-sdk-behavior` build gate for every approved segment scope or leaf, preserves assessment.build.json and assessment.tap on every outcome, and fails on FAIL, XPASS, ERROR, blocked lanes, or invalid records.
    - A loaded slice model invokes GetItem end to end through DynamicClient and ClientPipeline over ScriptedTransport.
    - Unsupported features fail at create, and a failed create releases its lease.
    - Close is idempotent, and use after close fails with a named error.
    - Keep compiler commit `6fd533a0bd2ab333ea1b4122627714e64002135b`, the Nupp-only implementation boundary, and the accepted r2 compatibility policy.
    - Roll back only by the procedure in §D16, then rerun the preceding phase's commands.
    - Door: one-way: phase t16b adds reviewed SDK packages, public contracts, or generated surfaces that later phases consume.
