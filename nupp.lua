return {
    include = { "scripts" },
    tasks = {
        ["check-all"] = {
            description = "Check, build, and test every package",
            argv = { "sh", "scripts/check-all.sh" },
        },
        ["test-wrapper"] = {
            description = "Test the compiler wrapper",
            argv = { "sh", "scripts/test-wrapper.sh" },
        },
    },
}
