# Design: Smithy Nupp bounded slice implementation plan: Build smithy.schema schemas, registry, extensions, and values

## References

- Architecture: `architecture/target-architecture/architecture.json` (`037ea923c88880dab99480abe45e6864677cbc5909f625326e5e0aa8deaad57f`)
- Design: `design/design-models/design.json` (`826695f925f257864adcf0c42726afa6f2f2f607d1f0ab119afa0b9887714ab6`)

## Validation lanes

- None

## Planned commit sequence

- 5. Build smithy.schema schemas, registry, extensions, and values: `t05-runtime-schemas-values`

## Task details

### T1. t05-runtime-schemas-values

Build smithy.schema schemas, registry, extensions, and values

- Repository: `smithy-nupp`
- Designs: `design-models`

#### Instructions

- Implement Schema, MemberSchema, the shape schemas, OperationSchema, SchemaRegistry.build and SchemaRegistry.fromModel with interned identity per ShapeId, and RuntimeTraits with trait fallback to the target shape.
- Implement SchemaExtensionKey, SchemaExtensionProvider, and ExtensionSlot so Schema:extension derives each extension at most once per schema and publishes with one atomic compare-and-set; confirm that call at compiler 343b2c5f before writing the slot, and leave the slot empty when a provider fails.
- Implement Value.validate, Value.construct, Value.withCopy, Value.redact, SchemaDocument, SchemaBinding.of, and TypeRegistry as the one TypeRegistry definition that smithy.client consumes.
- Add no serde metadata cache outside Schema:extension.
- smithy.schema is the first package that imports a sibling (smithy.model); sh scripts/pkg.sh smithy-schema check proves the include-root linkage from t01, and the task result records that it resolved.

#### Rollback

- Revert this task's commit; packages/smithy-schema is removed; smithy.model is unchanged.
- Re-run sh scripts/bootstrap.sh --verify and the previous task's commands to confirm the tree is back at the prior green state.

#### Files

- `packages/smithy-schema/src/smithy/schema/init.nupp` (create): Declare module smithy.schema and export its public surface.
- `packages/smithy-schema/src/smithy/schema/schema.nupp` (create): Define the Schema interface and MemberSchema satisfied structurally by loaded and generated schemas.
- `packages/smithy-schema/src/smithy/schema/shapes.nupp` (create): Define the private concrete schema records for each shape family.
- `packages/smithy-schema/src/smithy/schema/operation.nupp` (create): Define OperationSchema, resolved once at registry construction.
- `packages/smithy-schema/src/smithy/schema/registry.nupp` (create): Build interned schema registries from descriptors, from a Model or from generated literals.
- `packages/smithy-schema/src/smithy/schema/traits.nupp` (create): Provide typed accessors for runtime-relevant traits and document preservation for the rest.
- `packages/smithy-schema/src/smithy/schema/extension.nupp` (create): Implement typed schema extensions with write-once slots and the lookup function that Schema's default extension method calls.
- `packages/smithy-schema/src/smithy/schema/value.nupp` (create): Construct and validate schema-backed values and redact sensitive members.
- `packages/smithy-schema/src/smithy/schema/document.nupp` (create): Attach a Schema to a serde document through a types.Key context.
- `packages/smithy-schema/src/smithy/schema/binding.nupp` (create): Expose a schema to serde codecs as a model-owned binding.
- `packages/smithy-schema/src/smithy/schema/typeregistry.nupp` (create): Map shape IDs to generated record constructors for modeled errors and union variants.
- `packages/smithy-schema/tests/identitytest.nupp` (create): Test interning, recursion, and member-index stability.
- `packages/smithy-schema/tests/registrytest.nupp` (create): Test registry construction failures and traits.
- `packages/smithy-schema/tests/extensiontest.nupp` (create): Test extension slots, including concurrent first use.
- `packages/smithy-schema/tests/valuetest.nupp` (create): Test value construction, validation, and unknown variants.
- `packages/smithy-schema/tests/redactiontest.nupp` (create): Test that sensitive members never reach string output.
- `packages/smithy-schema/bench/registry.bench.nupp` (create): Benchmark registry build, lookup, and first extension computation.

#### Tests

- `packages/smithy-schema/tests/identitytest.nupp::sameIdSameInstance`
- `packages/smithy-schema/tests/identitytest.nupp::recursiveReferenceIdentity`
- `packages/smithy-schema/tests/identitytest.nupp::memberIndexStableAcrossRuns`
- `packages/smithy-schema/tests/registrytest.nupp::buildsFromModel`
- `packages/smithy-schema/tests/registrytest.nupp::rejectsDuplicateUnknownAndUnsupported`
- `packages/smithy-schema/tests/registrytest.nupp::traitFallbackToTarget`
- `packages/smithy-schema/tests/extensiontest.nupp::publishesOneValueUnderConcurrency`
- `packages/smithy-schema/tests/extensiontest.nupp::providerErrorLeavesSlotEmpty`
- `packages/smithy-schema/tests/valuetest.nupp::validatesRequiredDefaultConstraintSparseNull`
- `packages/smithy-schema/tests/valuetest.nupp::preservesUnknownVariantAndOpenEnum`
- `packages/smithy-schema/tests/valuetest.nupp::withCopyRevalidates`
- `packages/smithy-schema/tests/redactiontest.nupp::sensitiveMembersRedacted`

#### Commands

- `["sh", "scripts/pkg.sh", "smithy-schema", "check"]`
- `["sh", "scripts/pkg.sh", "smithy-schema", "test"]`
- `["sh", "scripts/pkg.sh", "smithy-schema", "bench", "--file", "bench/registry.bench.nupp", "--forks", "12", "--json"]`
