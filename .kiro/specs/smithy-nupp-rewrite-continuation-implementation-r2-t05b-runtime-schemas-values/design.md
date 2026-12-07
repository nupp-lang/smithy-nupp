# Design: Smithy Nupp bounded slice implementation plan (revision r2): Build smithy.schema schemas, registry, extensions, and values

## References

- Architecture: `architecture/target-architecture-r2/architecture.json` (`3edab5c742f2ad9409231b1a352a06dad64a9a9a558da76df112a28e598a07b8`)
- Design: `design/design-models-r2/design.json` (`6d7f440f5a0dd17c754d6d23370d3c9bcbfb5562506b5a781bcad3f29bdd291f`)

## Validation lanes

- None

## Planned commit sequence

- 5. Build smithy.schema schemas, registry, extensions, and values: `t05b-runtime-schemas-values`

## Task details

### T1. t05b-runtime-schemas-values

Build smithy.schema schemas, registry, extensions, and values

- Repository: `smithy-nupp`
- Designs: `design-models-r2`

#### Instructions

- Implement Schema, MemberSchema, the shape schemas, OperationSchema, SchemaRegistry.build and SchemaRegistry.fromModel with interned identity per ShapeId, and TraitKey, TraitKeys and Schema:getTrait with decode-once trait fallback to the target shape.
- Implement SchemaExtensionKey, SchemaExtensionProvider, and ExtensionSlot so Schema:extension derives each extension at most once per schema and publishes with one atomic compare-and-set; confirm that call at compiler 343b2c5f before writing the slot, and leave the slot empty when a provider fails.
- Implement Value.validate, Value.construct, Value.withCopy and Value.redact over Documents; the serializer stack (ShapeSerializer, ShapeDeserializer, SerializableShape, SerializableStruct, ShapeBuilder); Document with one implementation per kind holding its Schema; and the per-instance TypeRegistry with builder, putType, createBuilder, deserialize and compose. No registry or weak table maps values to schemas, and no serde document, access or binding module is imported.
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
- `packages/smithy-schema/src/smithy/schema/traits.nupp` (create): Define TraitKey<T>, the predefined runtime trait keys, and the decode-once lookup behind Schema:getTrait; every other trait stays a Document.
- `packages/smithy-schema/src/smithy/schema/extension.nupp` (create): Implement typed schema extensions with write-once slots and the lookup function that Schema's default extension method calls.
- `packages/smithy-schema/src/smithy/schema/value.nupp` (create): Construct and validate schema-backed values and redact sensitive members.
- `packages/smithy-schema/src/smithy/schema/document.nupp` (create): Define Smithy-Java's Document interface, one implementation per kind, and its constructors; each Document holds its Schema directly.
- `packages/smithy-schema/src/smithy/schema/serialization.nupp` (create): Define Smithy-Java's serializer stack: ShapeSerializer, MapSerializer, ShapeDeserializer and its member consumers, SerializableShape, SerializableStruct and ShapeBuilder.
- `packages/smithy-schema/src/smithy/schema/typeregistry.nupp` (create): Map shape IDs to generated ShapeBuilder factories per client instance, with compose and Document deserialization as in Smithy-Java; no registry is global.
- `packages/smithy-schema/tests/identitytest.nupp` (create): Test interning, recursion, and member-index stability.
- `packages/smithy-schema/tests/registrytest.nupp` (create): Test registry construction failures and traits.
- `packages/smithy-schema/tests/extensiontest.nupp` (create): Test extension slots, including concurrent first use.
- `packages/smithy-schema/tests/valuetest.nupp` (create): Test value construction, validation, and unknown variants.
- `packages/smithy-schema/tests/redactiontest.nupp` (create): Test that sensitive members never reach string output.
- `packages/smithy-schema/tests/documenttest.nupp` (create): Test Documents holding their Schema, accessors, discriminator, and asShape.
- `packages/smithy-schema/tests/typeregistrytest.nupp` (create): Test per-instance TypeRegistry construction, compose, and Document deserialization.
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
- `packages/smithy-schema/tests/documenttest.nupp::documentHoldsSchemaAndAccessors`
- `packages/smithy-schema/tests/documenttest.nupp::asShapeBuildsGeneratedRecord`
- `packages/smithy-schema/tests/typeregistrytest.nupp::perInstanceRegistriesShareNothing`
- `packages/smithy-schema/tests/typeregistrytest.nupp::composeAsksFirstThenSecond`

#### Commands

- `["sh", "scripts/pkg.sh", "smithy-schema", "check"]`
- `["sh", "scripts/pkg.sh", "smithy-schema", "test"]`
- `["sh", "scripts/pkg.sh", "smithy-schema", "bench", "--file", "bench/registry.bench.nupp", "--forks", "12", "--json"]`
