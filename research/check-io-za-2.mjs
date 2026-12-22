import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { observedEdges } from './check-pk-za-8.mjs';

const same = (actual, expected, label) => {
  if (JSON.stringify(actual) !== JSON.stringify(expected)) {
    throw new Error(label + ': expected ' + JSON.stringify(expected) + ', got ' + JSON.stringify(actual));
  }
};

export function check(corpus, fixture) {
  same(corpus.inscriptions.length, fixture.corpus.records, 'pinned corpus size');
  const firstToken = fixture.cases[0].tokens[0].slots.map(s => s.normalized);
  const hits = corpus.inscriptions.flatMap(row => row.lines.flatMap(line => line.tokens
    .filter(t => t.type === 'word' && JSON.stringify(t.ab_codes) === JSON.stringify(firstToken))
    .map(() => row.id))).sort();
  same(hits, fixture.sevenNormalizedFirstTokenIds, 'normalized first-token hit IDs');
  const classified = Object.values(fixture.disposition).flat().sort();
  same(classified, hits, 'exactly one disposition per hit');
  const cases = fixture.cases.map(witness => {
    const objects = corpus.inscriptions.filter(row => row.id === witness.id);
    same(objects.length, 1, witness.id + ' unique object');
    let normalizedEdges = 0, normalizedExact = 0, observedExact = 0;
    const edges = [];
    for (const token of witness.tokens) {
      const words = objects[0].lines.filter(l => l.line_number === token.line)
        .flatMap(l => l.tokens.filter(t => t.type === 'word' && t.text === token.label));
      same(words.length, 1, witness.id + ' unique token');
      same(objects[0].raw_text.split(/[\s|]+/u).includes(token.label), true,
        witness.id + ' raw normalized label');
      same(words[0].ab_codes, token.slots.map(s => s.normalized), witness.id + ' pinned signs');
      same(token.slots.map(s => s.position), token.slots.map((_, i) => i + 1), 'slot alignment');
      const pairs = observedEdges(token.slots);
      normalizedEdges += words[0].ab_codes.length - 1;
      normalizedExact++;
      if (token.slots.every(s => s.status === 'attested-in-cited-reading')) observedExact++;
      edges.push(...pairs);
    }
    const result = {normalizedEdges, observedEdges: edges, normalizedExact, observedExact};
    same(result, witness.expected, witness.id + ' expected score');
    return {id: witness.id, ...result};
  });
  return {firstTokenHits: hits.length, disposition: fixture.disposition, cases};
}

export function selfTest(corpus, fixture) {
  const {cases} = check(corpus, fixture);
  const io = cases.find(c => c.id === 'IO Za 2');
  same(io.observedEdges.some(([a,b]) => a === 'AB60' && b === 'AB41'), false, 'no RA-to-SI bridge');
  const changed = JSON.parse(JSON.stringify(fixture));
  changed.cases[0].tokens[0].slots[4].status = 'attested-in-cited-reading';
  let caught = false;
  try { check(corpus, changed); }
  catch (e) { caught = e.message.startsWith('IO Za 2 expected score'); }
  same(caught, true, 'synthetic restoration promotion caught');
  const dropped = [fixture.cases[0].tokens[0].slots[2], fixture.cases[0].tokens[0].slots[4]]
    .map(s => ({...s, status:'attested-in-cited-reading'}));
  same(observedEdges(dropped), [], 'synthetic missing slot cannot be bridged');
  return cases;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  if (process.argv.length !== 3) throw new Error('usage: node research/check-io-za-2.mjs PINNED_CORPUS.json');
  const j = JSON.parse(readFileSync(process.argv[2], 'utf8'));
  const f = JSON.parse(readFileSync(new URL('./io-za-2-restoration.json', import.meta.url), 'utf8'));
  selfTest(j, f);
  console.log(JSON.stringify(check(j, f), null, 2));
}
