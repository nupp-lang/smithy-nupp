return {
    include = {
        "src",
        "../smithy-model/src",
        "../smithy-schema/src",
        "../smithy-http/src",
        "../smithy-auth/src",
        "../smithy-endpoints/src",
        "../smithy-codec/src",
        "../smithy-binding/src",
        "../smithy-client/src",
        "../smithy-transport/src",
        "../smithy-transport/tests/helpers",
    },
    build = { outDir = "build" },
}
