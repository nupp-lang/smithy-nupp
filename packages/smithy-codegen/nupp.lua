return {
    include = {
        "src",
        "../smithy-model/src",
        "../smithy-schema/src",
        "../smithy-http/src",
        "../smithy-endpoints/src",
        "../smithy-auth/src",
        "../smithy-codec/src",
        "../smithy-binding/src",
        "../smithy-retry/src",
        "../smithy-telemetry/src",
        "../smithy-client/src",
        "../smithy-credentials/src",
        "../smithy-aws/src",
    },
    build = { outDir = "build" },
}
