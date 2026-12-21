return {
    include = {
        "src",
        "../smithy-model/src",
        "../smithy-schema/src",
        "../smithy-http/src",
        "../smithy-endpoints/src",
        "../smithy-endpoint-compiler/src",
        "../smithy-auth/src",
        "../smithy-codec/src",
        "../smithy-binding/src",
        "../smithy-client/src",
        "../smithy-aws/src",
    },
    build = { outDir = "build" },
}
