return {
    include = {
        "src",
        "../smithy-model/src",
        "../smithy-schema/src",
        "../smithy-http/src",
        "tests/helpers",
        "../smithy-auth/src",
        "../smithy-endpoints/src",
        "../smithy-codec/src",
        "../smithy-client/src",
        "../smithy-binding/src",
        "../smithy-retry/src",
        "../smithy-credentials/src",
        "../smithy-aws/src",
        "../smithy-dynamic/src",
    },
    build = { outDir = "build" },
}
