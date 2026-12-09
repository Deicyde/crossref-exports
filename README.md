# crossref-exports

Auto-generated cross-reference index for [Mathlib](https://github.com/leanprover-community/mathlib4).

The file [`citations.jsonl`](citations.jsonl) has one
[Literature Links](https://github.com/mathlib-initiative/literature-links) annotation per line for
each citation in Mathlib: each [cross-reference attribute](https://leanmachinelearning.org/LML/docs/Mathlib/Tactic/CrossRefAttribute.html#Cross-reference-attributes)
(e.g. `@[stacks]`), linking the declaration to its entry in the external database, and each
citation of an entry of Mathlib's bibliography in a docstring. Every Lean end is pinned to a
mathlib4 commit and gives the line on which its declaration is named. It is made by Mathlib's
[`scripts/export_citations.lean`](https://github.com/leanprover-community/mathlib4/blob/master/scripts/export_citations.lean).

The older file [`crossrefs.json`](crossrefs.json) maps every Mathlib declaration with a
cross-reference attribute to its source location and the corresponding identifiers in those
external databases. It is still updated, for its existing readers, and will be retired once they
read `citations.jsonl`.

Each file is committed only when its entries change, so the mathlib4 commit that it records is
the latest at which they changed, not the latest that was exported.

## Redirects

A small [GitHub Pages](https://leanprover-community.github.io/crossref-exports/) site
redirects from an external identifier to the corresponding Mathlib documentation:

- `…/crossref-exports/?db=<db>&id=<id>#doc` → the declaration's documentation page
- `…/crossref-exports/?db=<db>&id=<id>#src` → the declaration's source location

where `<db>` is the databse (e.g. `stacks`) and `<id>` is the identifier in that
database — e.g.
[`?db=wikidata&id=Q83478#doc`](https://leanprover-community.github.io/crossref-exports/?db=wikidata&id=Q83478#doc).
The `#doc`/`#src` fragment (defaulting to `#doc`) mirrors mathlib4_docs' own
`/find?pattern=…#doc` convention. The lookup resolves to a declaration name and hands
off to [mathlib4_docs](https://leanprover-community.github.io/mathlib4_docs/)' own
`/find` endpoint. When a single identifier is shared by several declarations (e.g.
additive/multiplicative twins) a disambiguation page is shown instead.

## How it works

[`scripts/build_site.py`](scripts/build_site.py) turns the cross-reference tags of
`citations.jsonl` (or of `crossrefs.json`, without it) into a compact
`{db: {id: [decl, …]}}` index and assembles the static [`site/`](site/) into `_site/`.
Following [doc-gen4](https://github.com/leanprover/doc-gen4), the index is written with a
`.bmp` extension so GitHub Pages serves it gzip-compressed (the body is still JSON), and
the redirect happens client-side after fetching it.

The [`Deploy to GitHub Pages`](.github/workflows/pages.yml) workflow rebuilds and deploys
on every push to `master` — including the automated `citations.jsonl` and `crossrefs.json`
updates pushed from mathlib4. It also has a manual `workflow_dispatch` mode with a `dry_run` input that builds
and uploads the artifact without deploying.
