import { readFileSync } from 'node:fs';

const SEP = '\u{10101}', ONE = '\u{10107}';
const options = [
  {line: 'a', index: 11, glyph: '\u{1064b}', candidates: ['AB122', 'AB27']},
  {line: 'b', index: 5, glyph: '\u{10656}', candidates: ['A302', 'AB09']}
];

export function verify(row) {
  const a = (value, label) => { if (!value) throw Error(label); };
  const chars = [...row.unicode_text];
  const lines = Object.fromEntries(row.unicode_text.split('\n').map((l, i) => [['a','b','d'][i], [...l]]));
  const numerals = (seq) => seq.filter(s => s.codePointAt(0) >= 0x10107 && s.codePointAt(0) <= 0x10133);
  a(row.id === 'SY Za 2' && row.museum_inventory === 'HM 3429', 'object identity');
  a(Object.keys(lines).join() === 'a,b,d' && [13,6,2].every((n,i) => Object.values(lines)[i].length === n), 'nonempty line layout');
  a(chars.filter(x => x === SEP).length === 2 && lines.a[6] === SEP && lines.a[12] === SEP, 'two dividers');
  a(numerals(chars).length === 0, 'preferred reading has no numeral');
  for (const {line,index,glyph,candidates} of options) a(lines[line][index] === glyph && candidates.length === 2, 'retained reading alternatives');
  a(row.words.join('|') === 'a-ta-i-*301-wa-ja|ja-su-ma-tu|u-na-ka-na-si|a-ja', 'words layer intentionally omits isolated signs');

  const rawWitness = [...lines.a];
  rawWitness[12] = ONE;
  const conflicts = lines.a.flatMap((preferred, index) =>
    preferred === rawWitness[index] ? [] : [{line:'a', index, preferred, raw:rawWitness[index]}]);
  a(conflicts.length === 1 && conflicts[0].index === 12 && conflicts[0].preferred === SEP && conflicts[0].raw === ONE, 'divider/numeral conflict');
  a(numerals(rawWitness).length === 1 && numerals(chars).length === 0, 'keep witnesses separate');
  return {dividers:2, preferredNumerals:0, rawCounterexampleNumerals:1,
          conflictLine:'a', conflictSlot:13, alternativeSignLoci:options.length};
}

const corpus = JSON.parse(readFileSync(process.argv[2], 'utf8'));
console.log(JSON.stringify(verify(corpus['SY Za 2'])));
