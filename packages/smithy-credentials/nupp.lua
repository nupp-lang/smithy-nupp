return {
    include = {
        "src",
        "../smithy-model/src",
        "../smithy-schema/src",
        "../smithy-http/src",
        "../smithy-retry/src",
        "../smithy-auth/src",
    },
    build = { outDir = "build" },
}
