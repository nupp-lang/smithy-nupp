# Smithy Nupp rewrite: endpoints design

The endpoint rules resolver of the `smithy.rules#endpointBdd` trait, the resolver contract and the one function library, in `smithy.endpoints`. It answers AR5.1 and AR5.2 of `smithy-nupp-rewrite-architecture`.

## Requirements
### Requirement E1: One input and one resolver
1. The endpoint rules resolver SHALL resolve endpoints from the `smithy.rules#endpointBdd` trait, walking its nodes as Smithy's `Bdd.evaluate` does and building each result as Smithy's `RuleEvaluator.evaluate(EndpointBddTrait, ...)` does (AR5.1).
2. Creating the resolver SHALL compile no condition or result; each SHALL compile on the first resolution that reaches it (AR5.1).
3. A service with no `smithy.rules#endpointBdd` trait SHALL fail with an error that names the trait (AR5.1).
### Requirement E2: One function library
1. Every condition SHALL call functions from one `RulesExtension`, the standard functions with any provider functions registered into it, and a function the extension lacks SHALL fail, naming the function, on the first resolution that reaches it (AR5.1).
### Requirement E3: The reference for generated resolvers
1. The rules resolver SHALL pass each service's endpoint tests and SHALL keep its compiled expressions where the client generator reads them, so a generated resolver is built from the same expressions and tested against it (AR5.2).

## Scope
This design owns the `endpoint-resolution` area of the architecture's `## Major component contracts`: the front end, the BDD-trait resolver, the function library and the generated resolver contract. It owns the `Endpoint rules` row of `## Components`, the `Endpoint resolver, function library` row of `## Runtime roles`, the Smithy-Java reference mapping for `endpoints/src/main/java/software/amazon/smithy/java/endpoints/EndpointResolver.java`, the `Endpoint tests` oracle row and the `C4` coverage row. Its package is `smithy.endpoints` at level 2, which imports `smithy.http`, `smithy.model` and `smithy.schema`. It builds on the `smithy.model` stubs of `smithy-nupp-rewrite-design-core-model` and the `smithy.schema` stubs of `smithy-nupp-rewrite-design-core-schema`, and redefines none of their symbols.

It audits the landed `smithy.endpoints`. It keeps the resolver contract, `Endpoint`, `EndpointError`, the standard functions, templates and the context filler. It renames `EndpointFunction` to Smithy-Java's `RulesFunction` and `FunctionTable` to `RulesExtension`. It retires the bytecode format, its evaluator and its resolver, and the empty `smithy-endpoint-compiler` package, as the architecture's D6 says: nothing consumes bytecode once a generated resolver works from the compiled expressions. It adds the endpoint rules resolver, `rulesResolver` in `smithy.endpoints.rules`, which the package doesn't export.

Out of scope: an `endpointRuleSet` reader for the rules resolver, CFG or BDD construction, a second compiler and evaluator pooling, which the architecture's `## Endpoint resolution` rules out.

Not designed here: the AWS endpoint functions, partitions and built-ins, which `smithy-nupp-rewrite-build-aws-endpoints` registers through `RulesExtension`; `EndpointRulesPlugin`, which installs the rules resolver in a client, which `smithy-nupp-rewrite-design-core-client` designs; the rules resolver as the dynamic client's default, in place of the landed decision-tree resolver, which `smithy-nupp-rewrite-design-dynamic-client` designs; the generated resolver, its size budget, its speed evidence and `endpointstest/differential`, which `smithy-nupp-rewrite-design-generated-clients` designs, as Open items 1 says.

## Files
Package: `smithy.endpoints` at `packages/smithy-endpoints/`. These changes land in this PR:
- `packages/smithy-endpoints/src/smithy/endpoints/functions.nupp` renames `EndpointFunction` to `RulesFunction` and `FunctionTable` to `RulesExtension`, keeping their members. `init.nupp`, `ruleset.nupp`, `tree.nupp`, `functionstest`, `treetest` and `packages/smithy-dynamic/src/smithy/dynamic/client.nupp` use the new names.
- The bytecode format, evaluator and resolver, `bytecode.nupp`, `evaluator.nupp` and `bytecoderesolver.nupp` in `packages/smithy-endpoints/src/smithy/endpoints/`, and their test `bytecodetest.nupp`, are deleted, and `init.nupp` stops exporting `Bytecode`, `BytecodeLimits`, `Opcodes`, `RegisterDef`, `BytecodeEvaluator` and `BytecodeEndpointResolver`.
- The `smithy-endpoint-compiler` package, which holds only its manifest, is deleted. `scripts/bootstrap.sh`, `scripts/check-all.sh` and `scripts/test-bootstrap.sh` drop it, and so do the import boundary lists in `packages/smithy-compat/src/smithy/compat/boundaries.nupp` and a doc example in `packages/smithy-compat/src/smithy/compat/syntax.nupp`.
- `packages/smithy-endpoints/surface.json` records the changes.

| Path | Holds | Lands with |
| --- | --- | --- |
| `packages/smithy-endpoints/src/smithy/endpoints/rules.nupp` | stub | spec |
| `packages/smithy-endpoints/src/smithy/endpoints/functions.nupp` | build | spec |

## Symbols and signatures
The stubs give every signature; this section says what they can't.

- `EndpointResolver` and `EndpointResolverParams` (`resolver.nupp`): Smithy-Java's interface and parameter record, landed. `resolveEndpoint` returns an `Endpoint` or an `EndpointError` and never raises. The parameters carry the operation, the input, the client's parameters, built-ins, static context parameters and overrides, the five sources the context fills from, where Smithy-Java carries a `Context` its plugin filled.
- `Endpoint` and `EndpointError` (`endpoint.nupp`): the landed result and error records. `Endpoint` holds the URL, headers and properties, the auth schemes among them, where Smithy-Java's holds a `SmithyUri` and typed properties. `EndpointError` is the error value of `resolveEndpoint`, so it is public with the interface.
- `RulesFunction` (`functions.nupp`): Smithy-Java's `RulesFunction`, renamed from the landed `EndpointFunction`: an arity and a pure function of its arguments. Its name is its key in a `RulesExtension`, where Smithy-Java's carries `getFunctionName`.
- `RulesExtension` (`functions.nupp`): the landed function table, renamed to Smithy-Java's `RulesExtension`, the one function library. `RulesExtension.standard()` holds Smithy's standard functions, and `with` adds provider functions and returns a new extension; nothing is process-global. Smithy-Java's extension also adds built-in providers and endpoint property extraction; here the context filler reads built-ins from the parameters, and the result's properties come from the rule.
- `rulesResolver` (`rules.nupp`): the endpoint rules resolver, the tree back end of the design page. It is internal: `smithy.endpoints` doesn't export it, no `surface.json` lists it, and only the client's endpoint plugin and the client generator require the `smithy.endpoints.rules` module, across packages, as the binding's shared base requires `smithy.binding.extensions`. D1 to D4 give its rules.
- The landed rule set model, `EndpointRuleSet`, `EndpointRule`, `Condition`, `EndpointParameter` and `RuleSetParser`, the decision-tree resolver `DecisionTreeEndpointResolver`, `ContextFiller`, `EndpointContext` and `expandTemplate` stay as they are. The dynamic client uses the decision tree until its design makes the rules resolver its default.

## Contracts
### D1: Creating the resolver
`rulesResolver` reads the trait and compiles nothing. The trait's form is Smithy's `EndpointBddTrait`: `version`, `parameters`, `conditions`, `results`, `root`, `nodeCount`, and `nodes`, the base64 of `nodeCount` big-endian triples of 32-bit integers (condition index, high reference, low reference). Result 0 is Smithy's no-match result, ahead of the trait's `results`.

| Input | Expected |
| --- | --- |
| A service with a `smithy.rules#endpointBdd` trait of version `1.1` | A resolver; no condition or result compiled |
| A service with no `smithy.rules#endpointBdd` trait | nil and an `EndpointError` of kind `RuleError` naming `smithy.rules#endpointBdd` |
| A trait of version `1.0` | nil and kind `UnsupportedVersion` |
| `nodes` that decode to fewer bytes than `nodeCount * 12` | nil and kind `CorruptProgram` |
| A `root` that is neither a node, a terminal nor a result reference | nil and kind `CorruptProgram` |
| S3's trait, before any resolution | No condition or result compiled |

### D2: Walking the nodes
A resolution fills the parameters, walks the nodes from `root` and builds the result, as Smithy's `Bdd.evaluate` and `RuleEvaluator` do. A reference `r` of 2 up to 100000000 points at node `r - 1`, 1-based; `-r` is its complement, which flips the condition's outcome. 1 and -1 are the terminals. `100000000 + i` is result `i`.

| Input | Expected |
| --- | --- |
| A node whose condition is true, reached by a positive reference | The walk follows its high reference |
| The same node reached by a negative reference | The walk follows its low reference |
| A walk that ends at terminal 1 or -1 | kind `NoMatch` |
| A walk that ends at result 0 | kind `NoMatch` |
| A walk that ends at an error result with message `m` | kind `RuleError` with message `m` |
| A walk that ends at an endpoint result | An `Endpoint` with its URL, headers and properties, its templates filled |
| A condition that assigns `x`, then a result that reads `x` | The value assigned on that walk |
| A required parameter with no value and no default | kind `MissingParameter` naming it, before the walk |
| A parameter of the wrong type | kind `InvalidParameter` naming it |
| A condition reached twice, in two resolutions | Compiled once |

### D3: Template literals
The front end parses a string literal as Smithy does: a literal with no parts or one literal part is plain text, and anything else is a template. These are the design page's cases.

| Input | Expected |
| --- | --- |
| `stringEquals(Region, "")` with `Region` set to `""` | true |
| `stringEquals(Region, "")` with `Region` set to `us-east-1` | false |
| `stringEquals(Region, "{Region}")` with `Region` set to `us-east-1` | true: the template reads `Region` |
| `stringEquals(Bucket, "{Region}")` with `Bucket` set to the text `{Region}` and `Region` to `us-east-1` | false: the template is never the text `{Region}` |

### D4: The function library
Conditions call functions of one `RulesExtension`.

| Input | Expected |
| --- | --- |
| `RulesExtension.standard()` | Smithy's standard functions, as the landed `functionstest` lists |
| `standard():with({f = RulesFunction(arity = 1, call = g)})` | A new extension with `f`; `standard()` unchanged |
| `with` of the name of a standard function, such as `substring` | nil and an `EndpointError` of kind `UnknownFunction` naming it; a standard function is never replaced |
| A condition calling `f`, which the extension lacks, on the first resolution that reaches it | kind `UnknownFunction` naming `f` |
| The same trait, with a resolution that never reaches that condition | No error |
| A function that returns nil | The condition is false |

### D5: The context
The landed context filler fills each parameter from the highest source that has it: overrides, then the input member bound by `smithy.rules#contextParam`, static context parameters, client parameters, built-ins, then the parameter's default. The rules resolver fills through it. The landed `contexttest` pins these cases.

| Input | Expected |
| --- | --- |
| `Region` set by an override, the input, static context, the client and a built-in | The override's value |
| `Region` set by the input, static context, the client and a built-in | The input's value |
| `Region` set by static context, the client and a built-in | The static context's value |
| `Region` set by the client and a built-in | The client's value |
| `Region` set by a built-in only, with a default | The built-in's value |
| `Region` set by no source, with a default | The default |
| A required parameter set by no source and with no default | kind `MissingParameter` naming it |
| A string parameter set to a boolean | kind `InvalidParameter` naming it |

### D6: Endpoint tests
Each service's `smithy.rules#endpointTests` cases run through every resolver against its `smithy.rules#endpointBdd` trait, and the S3 case file of the SEP repository runs through the rules resolver. `## Oracles` names the cases; a case's own expectation is its row.

| Input | Expected |
| --- | --- |
| An `endpointTests` case with an expected endpoint | That URL, those headers and those properties |
| An `endpointTests` case with an expected error | An `EndpointError` whose message is the case's |
| A case of `s3-optimized-bdd.json` | The case's endpoint or error |

## Lifecycle and failure
A rules resolver is immutable to callers. It holds the decoded trait and the expressions it has compiled, which it adds on first use and never changes; calls are blocking, so one resolution compiles at a time. It is safe to share across the calls of every client. Nothing in it holds a resource to close. Every failure is an `EndpointError` value; `resolveEndpoint` never raises, and an error message names a parameter, a function or the trait, never an input value.

## Integration
- `smithy-nupp-rewrite-design-core-client` designs `EndpointRulesPlugin`, which calls `rulesResolver` with the client's `RulesExtension` and installs the resolver.
- `smithy-nupp-rewrite-build-aws-endpoints` adds `AwsRulesExtension`, which a client merges into `RulesExtension.standard()` with `with`.
- `smithy-nupp-rewrite-design-dynamic-client` makes the rules resolver the dynamic client's default.
- `smithy-nupp-rewrite-design-generated-clients` emits a generated resolver from the expressions the rules resolver compiles, and tests it against the rules resolver.

## Tests
- `rulestest/creation`: the cases of D1, in `packages/smithy-endpoints/tests/rulestest.nupp`.
- `rulestest/walk`: the cases of D2.
- `rulestest/templates`: the cases of D3.
- `rulestest/functions`: the cases of D4.
- `rulestest/firstUse`: a resolver created from a fixture trait compiles nothing, and a resolution compiles only what it reaches.
- `endpointstest/endpointTests`: the endpoint tests of the fixture services through the rules resolver, in `packages/smithy-endpoints/tests/endpointstest.nupp`.
- `contexttest/*` and `functionstest/*`: the landed tests, which keep passing.
- Covers `C4`: `smithy-nupp-rewrite-endpoints-rules-resolver`, `endpointstest/endpointTests`; `smithy-nupp-rewrite-design-generated-clients`, `endpointstest/differential`, as Open items 1 says

## Oracles
- Endpoint tests: the `smithy.rules#endpointTests` cases of each fixture service, with its `smithy.rules#endpointBdd` trait. The fixtures are the rule sets of the landed vectors, `packages/smithy-endpoints/tests/fixtures/vectors/standard.json` and `slice.json`, from `smithy-rules-engine-tests` at `e346e442ca51d3674b71639b5665bd2cc7d83c62`, with their traits compiled to `endpointBdd` by Smithy 1.75.0. Case IDs are the source path and the case's index.
- SEP case source: `shared/endpoints/endpoint-bdd/test-cases/s3-model/s3-optimized-bdd.json` of the SEP repository at `7dcea731f5927d0bfa954cae8edc9744e20f0d82`, under `seps/accepted/`. Case IDs are the source path and the case's index. Its tasks read it through `REWRITE_CASES`.
- The local case suites check is not run: there is no `REWRITE_CASES` checkout on this host.

## Commands
- Stub build: `sh scripts/pkg.sh packages/smithy-endpoints check`.
- Tests: `sh scripts/pkg.sh packages/smithy-endpoints test` and `sh scripts/pkg.sh packages/smithy-dynamic test`.
- Manifests: `sh scripts/bootstrap.sh --verify` and `sh scripts/test-bootstrap.sh`.
- Public surface: `nupp run src/smithy/compat/main.nupp surface --root ../..` from `packages/smithy-compat`.
- Spec checks: `python3 .github/rewrite/check_rewrite_docs.py rewrite --specs specs`.

## Decisions implemented
- AR5.1: one input, one front end, one resolver interface and one function library.
- AR5.2: the rules resolver is the reference a generated resolver is built from and tested against.
- The architecture's D6: the rules resolver is the tree back end, and the bytecode evaluator and `smithy.endpointcompiler` are not ported.

## Task order
The rules resolver needs only the landed function library, context filler and the trait, so it lands in one phase at the package's level. The plugin, the AWS functions, the dynamic client's default and the generated resolver build on it in the levels above.

## Breaking changes from previous version
None. The packages are pre-release, so the renames and the retired bytecode types break no released API.

## Open items
1. The generated resolver built from the rules resolver's compiled expressions, its size budget and speed evidence, and `endpointstest/differential` against the rules resolver: `smithy-nupp-rewrite-design-generated-clients`.

<!-- task-graph -->
```mermaid
graph TD
  subgraph phase_smithy_nupp_rewrite_endpoints_level_2["smithy-nupp-rewrite-endpoints-level-2 Fill the endpoint rules resolver stub"]
    smithy_nupp_rewrite_endpoints_rules_resolver["smithy-nupp-rewrite-endpoints-rules-resolver Build the endpoint rules resolver"]
  end
  spec_smithy_nupp_rewrite_design_core_model[["spec smithy-nupp-rewrite-design-core-model"]]
  spec_smithy_nupp_rewrite_design_core_schema[["spec smithy-nupp-rewrite-design-core-schema"]]
  spec_smithy_nupp_rewrite_design_core_model --> smithy_nupp_rewrite_endpoints_rules_resolver
  spec_smithy_nupp_rewrite_design_core_schema --> smithy_nupp_rewrite_endpoints_rules_resolver
```
<!-- /task-graph -->

## Tasks
- [ ] `smithy-nupp-rewrite-endpoints-level-2` Fill the endpoint rules resolver stub (**PHASE**)
  - [ ] `smithy-nupp-rewrite-endpoints-rules-resolver` Build the endpoint rules resolver
    - Depends on spec: `smithy-nupp-rewrite-design-core-model`
    - Depends on spec: `smithy-nupp-rewrite-design-core-schema`
    - Implements: E1.1, E1.2, E1.3, E2.1, E3.1, AR5.1, AR5.2, §D1, §D2, §D3, §D4, §D6
    - Replaces every stub body in `packages/smithy-endpoints/src/smithy/endpoints/rules.nupp`, keeping each stub signature.
    - Uses: `smithy.endpoints`, `smithy.model`, `smithy.schema`
    - Adds `packages/smithy-endpoints/tests/rulestest.nupp`, `packages/smithy-endpoints/tests/endpointstest.nupp` and `packages/smithy-endpoints/tests/fixtures/bdd/`, the fixture services with their `smithy.rules#endpointBdd` traits, generated from the rule sets of the landed vectors by Smithy 1.75.0, with the generating command and a check that regenerating them changes nothing.
    - `rulestest/creation`, `rulestest/walk`, `rulestest/templates`, `rulestest/functions` and `rulestest/firstUse` prove D1 to D4; `endpointstest/endpointTests` proves D6 and the endpoint tests of `C4`; the S3 SEP cases of `## Oracles` are on the pass list and pass; the landed `contexttest` and `functionstest` keep passing.
    - Rollback: revert the PR; the stub stays and still builds, and the decision-tree resolver keeps serving the dynamic client.
