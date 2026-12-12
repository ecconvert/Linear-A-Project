# Linear A corpus pilot

Goal: inventory published Linear A inscriptions, preserve editorial uncertainty, and test narrow hypotheses before proposing translations. Scope includes tablets, seals, vessels and other inscribed objects. Doubtful attributions remain tagged, not silently included or discarded.

Start with [the source manifest](sources.tsv), [coverage audit](coverage.json), [HT 9 control](ht9-control.md), and [masked-test protocol](masked-test.md). The upstream JSON is linked, not redistributed. No copyrighted plates, tracings, private data or raw research transcripts are included.

## Reproduce the inventory audit

Requires Node.js 18+ and curl. Run from the repository root.

```sh
tmp=$(mktemp)
curl -fsSL 'https://raw.githubusercontent.com/Navarre-AI/linear-a/f787aebaefc328be5ae04bc4f53a538a5e7530b4/linear_a/data/corpus.json' -o "$tmp"
git hash-object "$tmp"
node research/audit-corpus.mjs "$tmp"
rm -- "$tmp"
```

Expected upstream Git blob: `c69a5641ca173939df8a892b94fe285de96b44ae`. We parsed the complete pinned JSON and exercised the audit function on that data. A deliberately separated HT 9 face, a missing join member, and a mismatched row ID were detected. Counts are for the pinned mirror, not independent coverage of published editions.

The 1,884 rows form 1,663 provisional groups using upstream parent IDs and explicit joins. Four source-reviewed overlaps in the [split policy](split-policy.json) reduce that to 1,659 groups without deleting or merging any witness rows. The policy also flags five witnesses from two unresolved families to exclude from the experiment. Neither group count is an artifact count or a guarantee against all overlap. The audit exits nonzero if it disagrees with the checked-in snapshot. There are 78 IDs that occur both as parent references and records; inspect their witness/edition role instead of merging them away. The 1,871 figure on lineara.eu and the ÉFA supplement's 1,534 inscriptions reflect different source snapshots and/or scope; do not subtract them as a count of new finds.

Next: reconcile missing and overlapping edition IDs against GORILA and RILA-S1, add post-2023 edition witnesses, and review enough distinct accounting objects for a sealed holdout. Ingest object, face and witness tables separately (identity, source locators, raw signs/numerals, damage and reading alternatives). Optional phonetic readings and semantic predictions should live in a separate layer. Links that copy one source are not independent witnesses.
