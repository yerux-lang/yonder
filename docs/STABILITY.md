# API stability

Starting with Yonder 1.0.0, [semantic versioning](https://semver.org/) applies to the Yerux declarations in
[API.txt](API.txt), including public fields, enum variants, trait requirements and methods with generic
bounds. Fixes to correctness, accessibility or
security may change output for cases the earlier version handled incorrectly.

Patch releases preserve supported calls. Minor releases may add APIs, but cannot require existing clients
to change their code, with one exception: the enums that grow with each widget (`yonder.Kind`, `input.Kind`,
`painting.Drawing` and `yonder.Icon`) may gain variants in a minor release, announced at the top of its changelog entry. A `match`
on one of them should have a `_` arm. A variant added to any other public enum requires a major release.
Records that have constructor functions (`components.Destination`, `menus.Entry`) may likewise gain fields in a
minor release: build them with those functions, not as struct literals.
Deprecations get a changelog entry and a migration path before removal in a major release. Changes
that require a newer Yerux version are documented in the changelog.

Event kinds, stable keys, and the documented layout, hit testing and ownership rules are part of the contract.
Exact SVG or ASCII bytes, private implementation details, examples, Python development scripts and host
specific GTK protocols may evolve. Pin the version of Yonder and any rasterizer used by your snapshot tests.

Run `bash tools/api.sh > docs/API.txt` after an intentional API change. CI compares the generated snapshot
with the checked-in file. Review the diff for compatibility and describe user-visible changes in the changelog.
