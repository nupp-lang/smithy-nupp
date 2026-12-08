# Code lens addendum

A PR here that works a task tracked in
`stobrien89/smithy-nupp-rewrite-control` has a
`<!-- task-issue: stobrien89/smithy-nupp-rewrite-control#N -->` marker. For
such a PR, read `.github/lenses/code.md` from
`stobrien89/smithy-nupp-rewrite-control` at its default branch and apply its
rules as this addendum's:

```sh
gh api "repos/stobrien89/smithy-nupp-rewrite-control/contents/.github/lenses/code.md?ref=$(gh api repos/stobrien89/smithy-nupp-rewrite-control --jq .default_branch)" -H 'Accept: application/vnd.github.raw'
```

Read the files it names where it says to read them. Add a second
`Addendum:` line with `stobrien89/smithy-nupp-rewrite-control`, that file
and the commit you read it at. When the spec doesn't share task text, quote
nothing you read there in this repository.
