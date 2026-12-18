import { readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";

// Exploratory screen of the mirror's whole-number runs, not a full numeral parser.
const KU_RO = "\u{10642}\u{10601}";
const KI_RO_MARK = "\u{10638}\u{10601}\u{10101}";
const sum = a => a.reduce((x, y) => x + y, 0);
function integers(text) {
  return [...text.matchAll(/[\u{10107}-\u{10133}]+/gu)].map(([run]) =>
    sum([...run].map(ch => {
      const i = ch.codePointAt(0) - 0x10107;
      return (i % 9 + 1) * 10 ** Math.floor(i / 9);
    })));
}
export function screen(corpus) {
  const cases = [];
  for (const [id, row] of Object.entries(corpus)) {
    const chunks = row.unicode_text?.split(KU_RO);
    if (chunks?.length !== 2) continue;
    const [prefix, suffix] = chunks;
    const entries = integers(prefix), written = integers(suffix);
    if (entries.length < 3 || written.length !== 1) continue;
    const boundary = prefix.split(KI_RO_MARK);
    const tail = boundary.length === 2 ? integers(boundary[1]) : [];
    cases.push({
      id, wholeSum: sum(entries), written: written[0],
      local: tail.length >= 2 ? sum(tail) : null,
      listedFraction: !!row.signs?.some(s => s.role === "fraction")
    });
  }
  return cases.sort((a, b) => a.id.localeCompare(b.id, "en"));
}

// Diagnostic only. The strict screen and its denominator do not change.
function immediateTarget(suffix) {
  const match = /^\s*([\u{10107}-\u{10133}]+)/u.exec(suffix);
  return match ? integers(match[1])[0] : null;
}

export function auditCoverage(corpus) {
  let unicodeRows = 0, markerRows = 0, markerOccurrences = 0;
  const markerRowsBySite = {};
  const strict = screen(corpus);
  const diagnostics = [];
  for (const [id, row] of Object.entries(corpus)) {
    if (!row.unicode_text) continue;
    unicodeRows++;
    const parts = row.unicode_text.split(KU_RO);
    if (parts.length === 1) continue;
    markerRows++;
    markerOccurrences += parts.length - 1;
    const site = row.site ?? "unknown";
    markerRowsBySite[site] = (markerRowsBySite[site] ?? 0) + 1;
    if (parts.length !== 2) continue;
    const [prefix, suffix] = parts;
    const split = prefix.split(KI_RO_MARK);
    if (split.length !== 2) continue;
    diagnostics.push({
      id, immediate: immediateTarget(suffix), allPreceding: sum(integers(prefix)),
      section: sum(integers(split[1])), followingRuns: integers(suffix).length
    });
  }
  const distinguishing = diagnostics.filter(r => r.immediate !== null &&
    r.allPreceding !== r.section).map(r => r.id);
  return {
    unicodeRows, markerRows, markerOccurrences, markerRowsBySite,
    strictRows: strict.length,
    strictSites: [...new Set(strict.map(r => corpus[r.id].site ?? "unknown"))].sort(),
    strictParentKeys: new Set(strict.map(r => corpus[r.id].parent_object ?? r.id)).size,
    diagnostics: diagnostics.sort((a, b) => a.id.localeCompare(b.id, "en")),
    distinguishing
  };
}

if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url) {
  const args = process.argv.slice(2);
  const audit = args[0] === "--audit";
  if (audit) args.shift();
  if (args.length !== 1) {
    console.error("Usage: node research/section-screen.mjs [--audit] <pinned-corpus.json>");
    process.exit(2);
  }
  const corpus = JSON.parse(readFileSync(args[0], "utf8"));
  console.log(JSON.stringify(audit ? auditCoverage(corpus) : screen(corpus), null, 2));
}
