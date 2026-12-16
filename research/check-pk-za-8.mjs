import {pathToFileURL} from 'node:url';
import {readFileSync} from 'node:fs';

export function observedEdges(slots) {
  return slots.slice(1).flatMap((right, i) => {
    const left = slots[i];
    return right.position === left.position + 1 &&
      left.status === 'attested-in-cited-reading' &&
      right.status === 'attested-in-cited-reading'
      ? [[left.normalized, right.normalized]] : [];
  });
}

function expect(actual, expected, label) {
  if (JSON.stringify(actual) !== JSON.stringify(expected)) {
    throw new Error(label + ': expected ' + JSON.stringify(expected) + ', got ' + JSON.stringify(actual));
  }
}

export function check(corpus, fixture) {
  expect(corpus.inscriptions.length, fixture.corpus.records, 'pinned corpus size');
  const rows = corpus.inscriptions.filter(row => row.id === fixture.objectId);
  expect(rows.length, 1, 'unique object');
  const {line, token} = fixture.datasetLocus;
  const words = rows[0].lines.filter(l => l.line_number === line)
    .flatMap(l => l.tokens.filter(t => t.type === 'word' && t.text === token));
  expect(words.length, 1, 'unique target token');
  expect(rows[0].raw_text.includes(token), true, 'raw text matches target token label');
  const codes = fixture.slots.map(slot => slot.normalized);
  expect(words[0].ab_codes, codes, 'pinned structured signs');
  const eligibleEdges = observedEdges(fixture.slots);
  const normalizedExactHits = corpus.inscriptions.flatMap(row => row.lines)
    .flatMap(l => l.tokens).filter(t => JSON.stringify(t.ab_codes) === JSON.stringify(codes)).length;
  const result = {
    normalizedEdges: codes.length - 1, eligibleEdges, normalizedExactHits,
    eligibleExactHitForThisObject: eligibleEdges.length === codes.length - 1
  };
  for (const key of Object.keys(fixture.expected)) expect(result[key], fixture.expected[key], key);
  return result;
}

export function selfTest(corpus, fixture) {
  const positive = fixture.slots.map(slot => ({...slot, status: 'attested-in-cited-reading'}));
  expect(observedEdges(positive).length, 4, 'synthetic fully observed token');
  expect(observedEdges([positive[0], positive[2]]), [], 'synthetic omitted slot is not bridged');
  expect(observedEdges([positive[0], {...positive[1], status: 'disputed'}, positive[2]]), [],
    'synthetic marked gap is not bridged');
  const changed = JSON.parse(JSON.stringify(corpus));
  changed.inscriptions.find(row => row.id === fixture.objectId).lines
    .find(line => line.line_number === fixture.datasetLocus.line).tokens
    .find(token => token.text === fixture.datasetLocus.token).ab_codes[4] = 'AB80';
  let caught = false;
  try { check(changed, fixture); }
  catch (error) { if (error.message.startsWith('pinned structured signs:')) caught = true; else throw error; }
  expect(caught, true, 'synthetic changed token fails');
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const fixture = JSON.parse(readFileSync(new URL('./pk-za-8-restoration.json', import.meta.url), 'utf8'));
  if (!process.argv[2]) throw new Error('Usage: node research/check-pk-za-8.mjs <pinned-corpus.json>');
  const corpus = JSON.parse(readFileSync(process.argv[2], 'utf8'));
  const result = check(corpus, fixture);
  selfTest(corpus, fixture);
  console.log(JSON.stringify(result, null, 2));
}
