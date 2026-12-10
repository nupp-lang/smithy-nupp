return {
    include = {
        "src",
        "../smithy-model/src",
        "../smithy-schema/src",
        "../smithy-http/src",
        "tests/helpers",
        "../smithy-endpoints/src",
        "../smithy-codec/src",
    },
    build = { outDir = "build" },
}
