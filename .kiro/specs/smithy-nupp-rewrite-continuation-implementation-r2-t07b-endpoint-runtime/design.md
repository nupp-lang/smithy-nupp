# Design: Smithy Nupp bounded slice implementation plan (revision r2): Build smithy.endpoints rule sets, the bytecode evaluator, and both resolvers

## References

- Architecture: `architecture/target-architecture-r2/architecture.json` (`3edab5c742f2ad9409231b1a352a06dad64a9a9a558da76df112a28e598a07b8`)
- Design: `design/design-transport-r2/design.json` (`aafd573401a3b49821be8435b9a0b64ccd0434ab96fa2eaa0f83698e02ef0ee8`)

## Validation lanes

- None

## Planned commit sequence

- 7. Build smithy.endpoints rule sets, the bytecode evaluator, and both resolvers: `t07b-endpoint-runtime`

## Task details

### T1. t07b-endpoint-runtime

Build smithy.endpoints rule sets, the bytecode evaluator, and both resolvers

- Repository: `smithy-nupp`
- Designs: `design-transport-r2`

#### Instructions

- Implement Endpoint, EndpointError, EndpointResolver with resolveEndpoint, EndpointResolverParams, EndpointRuleSet with RuleSetParser.parse, FunctionTable.standard with explicit registration, ContextFiller.fill, and Template.expand.
- Implement Bytecode.decode with BytecodeLimits and program validation before any execution, BytecodeEvaluator as a bounded register VM without pooling, BytecodeEndpointResolver over a decoded program, and DecisionTreeEndpointResolver as the direct rule-set fallback.
- Keep the generic VM free of provider branches; provider functions arrive only through FunctionTable registration.
- The vector, differential, and fuzz suites need compiled programs and are added in t14 after the compiler exists.

#### Rollback

- Revert this task's commit; packages/smithy-endpoints is removed.
- Re-run sh scripts/bootstrap.sh --verify and the previous task's commands to confirm the tree is back at the prior green state.

#### Files

- `packages/smithy-endpoints/src/smithy/endpoints/init.nupp` (create): Public module of smithy.endpoints, the endpoint runtime. It holds no compiler code and no provider names.
- `packages/smithy-endpoints/src/smithy/endpoints/endpoint.nupp` (create): The immutable endpoint result and the endpoint error.
- `packages/smithy-endpoints/src/smithy/endpoints/resolver.nupp` (create): The resolver contract and its parameter record.
- `packages/smithy-endpoints/src/smithy/endpoints/ruleset.nupp` (create): The parsed Smithy endpoint ruleset shared by the decision-tree resolver and the compiler. It lives in the runtime package so the runtime never imports the compiler.
- `packages/smithy-endpoints/src/smithy/endpoints/functions.nupp` (create): The explicit function table and the generic Smithy rules-engine functions.
- `packages/smithy-endpoints/src/smithy/endpoints/context.nupp` (create): Context-parameter filling from the five sources in precedence order.
- bytecode.nupp in `packages/smithy-endpoints/src/smithy/endpoints/` (create; retired since by `smithy-nupp-rewrite-design-endpoints`): The versioned binary endpoint program, its opcodes, limits, and the validating decoder.
- evaluator.nupp in `packages/smithy-endpoints/src/smithy/endpoints/` (create; retired since by `smithy-nupp-rewrite-design-endpoints`): The bounded stack evaluator over integer arrays.
- bytecoderesolver.nupp in `packages/smithy-endpoints/src/smithy/endpoints/` (create; retired since by `smithy-nupp-rewrite-design-endpoints`): Resolver used by generated clients over compiled bytecode.
- `packages/smithy-endpoints/src/smithy/endpoints/tree.nupp` (create): Decision-tree resolver used by dynamic clients directly over the parsed ruleset.
- `packages/smithy-endpoints/src/smithy/endpoints/template.nupp` (create): Shared string-template expansion used by both resolvers.
- `packages/smithy-endpoints/tests/contexttest.nupp` (create): Context-parameter precedence and type tests.
- `packages/smithy-endpoints/tests/functionstest.nupp` (create): Generic function and function-table tests.
- `packages/smithy-endpoints/tests/fixtures/vectors/slice.json` (create): Endpoint ruleset and test vectors for example.slice, written by hand from the slice model's endpointTests trait.
- `packages/smithy-endpoints/tests/fixtures/vectors/standard.json` (create): Hand-written vectors for each generic function and rule kind, written from the Smithy rules-engine specification text.

#### Tests

- `packages/smithy-endpoints/tests/contexttest.nupp::fillsFromFiveSourcesInPrecedence`
- `packages/smithy-endpoints/tests/contexttest.nupp::rejectsMissingAndMistypedParameters`
- `packages/smithy-endpoints/tests/functionstest.nupp::standardFunctionsMatchSpecification`
- `packages/smithy-endpoints/tests/functionstest.nupp::tableRegistrationIsExplicit`

#### Commands

- `["sh", "scripts/pkg.sh", "smithy-endpoints", "check"]`
- `["sh", "scripts/pkg.sh", "smithy-endpoints", "test"]`
