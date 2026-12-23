return {
    include = {
        "src",
        "../smithy-model/src",
        "../smithy-schema/src",
        "../smithy-http/src",
        "../smithy-retry/src",
        "../smithy-telemetry/src",
        "../smithy-auth/src",
        "../smithy-endpoints/src",
        "../smithy-codec/src",
        "tests/helpers",
    },
    build = { outDir = "build" },
}
