import { readFileSync } from "node:fs";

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

if (process.argv.length !== 3) {
  console.error("Usage: node research/section-screen.mjs <pinned-corpus.json>");
  process.exit(2);
}
console.log(JSON.stringify(screen(JSON.parse(readFileSync(process.argv[2], "utf8"))), null, 2));
