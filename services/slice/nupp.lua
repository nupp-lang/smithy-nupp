return {
    include = {
        "build/generated/slice",
        "../../packages/smithy-model/src",
        "../../packages/smithy-schema/src",
        "../../packages/smithy-http/src",
        "../../packages/smithy-auth/src",
        "../../packages/smithy-codec/src",
        "../../packages/smithy-endpoints/src",
        "../../packages/smithy-client/src",
        "../../packages/smithy-binding/src",
        "../../packages/smithy-retry/src",
        "../../packages/smithy-credentials/src",
        "../../packages/smithy-aws/src",
        "../../packages/smithy-dynamic/src",
        "../../packages/smithy-client/tests/helpers",
    },
    build = { outDir = "build/out" },
}
