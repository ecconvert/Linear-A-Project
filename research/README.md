# Linear A corpus pilot

Goal: inventory published Linear A inscriptions, preserve editorial uncertainty, and test narrow hypotheses before proposing translations. Scope includes tablets, seals, vessels and other inscribed objects. Doubtful attributions remain tagged, not silently included or discarded.

Start with [the source manifest](sources.tsv), [coverage audit](coverage.json), [HT 9 control](ht9-control.md), and [masked-test protocol](masked-test.md). The upstream JSON is linked, not redistributed. No copyrighted plates, tracings, private data or raw research transcripts are included.

See [the Appendix B experiment](appendix-b-experiment.md) for investigator and reviewer prompts and the first falsification run. Strict screening yields nine rows from Hagia Triada (eight parent keys); only the development example HT 88 separates the two rules. This is not a cross-site or held-out result.

For a tablet you can inspect directly, see [HT 118 and its 3D viewer](ht118-control.md). It shows why two interleaved lists cannot be treated as one, and why better grouping does not erase a written mismatch.

The [PH 1 crosswalk](ph1-crosswalk.md) shows how a museum and edition record can fill a missing object findspot without overwriting separate face readings.

For the first [evidence-labeled English reading](ht85-english-reading.md), start with HT 85. It shows which parts can be rendered now and which proposed meanings still need a test. [HT 117](ht117-english-reading.md) then shows why the closing sign sometimes needs to be rendered as a subtotal.

[SY Za 2](sy-za-2-control.md) is a public offering-vessel control: a divider can be mistaken for 1, and the commodity readings are not secure.

[PK Za 8](pk-za-8-restoration.md) tests whether a restored ending is being scored as if it were observed. [IO Za 2 and IO Za 6](io-za-2-restoration.md) test the rule on a second damaged vessel and an edition-attested complete control.

The [HT 9 and HT 104 fraction controls](fraction-controls.md) compare two published fraction models without counting either as a held-out result.

The [cross-site accounting controls](cross-site-controls.md) test a half-unit discrepancy at Zakros and when to abstain on a damaged, mixed-commodity tablet.

[TEL Zb 1](tel-zb-1-crosswalk.md) shows how to keep a disputed-script candidate and its compound encoding in the inventory without counting it as a confirmed text.

[HT Zd 156](ht-zd-156-fraction-control.md) compares fraction models on plaster and separates the progression from a damaged fifth field and a possible continuation.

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

The 1,884 rows reduce to 1,663 provisional groups when linked parent IDs and explicit joins are kept together for test splits. That is **not** the number of physical artifacts. There are 78 IDs that occur both as parent references and records; inspect their witness/edition role instead of merging them away. The 1,871 figure on lineara.eu and the ÉFA supplement's 1,534 inscriptions reflect different source snapshots and/or scope; do not subtract them as a count of new finds.

Next: reconcile missing and overlapping edition IDs against GORILA and RILA-S1, add post-2023 edition witnesses, and review enough distinct accounting objects for a sealed holdout. Ingest object, face and witness tables separately (identity, source locators, raw signs/numerals, damage and reading alternatives). Optional phonetic readings and semantic predictions should live in a separate layer. Links that copy one source are not independent witnesses.
