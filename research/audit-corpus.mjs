import { readFileSync } from "node:fs";
function audit(corpus) {
  const ids = Object.keys(corpus);
  const parent = new Map();
  const root = id => {
    if (!parent.has(id)) parent.set(id, id);
    while (parent.get(id) !== id) id = parent.get(id);
    return id;
  };
  const join = (a, b) => {
    const ra = root(a), rb = root(b);
    if (ra !== rb) parent.set(ra, rb);
  };
  const aliases = new Set();
  let faceRows = 0, joinRows = 0, siglaRows = 0, conflictRows = 0;
  const danglingJoinMembers = [];
  for (const id of ids) {
    const row = corpus[id];
    if (id !== row.id || !Array.isArray(row.sources) || !row.sources.length)
      throw new Error("Invalid id or missing source: " + id);
    root(id);
    if (row.parent_object) {
      faceRows++;
      aliases.add(row.parent_object);
      join(id, row.parent_object);
    }
    if (row.join_of?.length) {
      joinRows++;
      for (const member of row.join_of) {
        if (!Object.hasOwn(corpus, member)) danglingJoinMembers.push(member);
        join(id, member);
      }
    }
    if (row.sources.includes("sigla")) siglaRows++;
    if (row.conflicts && Object.keys(row.conflicts).length) conflictRows++;
  }
  return {
    rows: ids.length, faceRows, namedParentGroups: aliases.size,
    parentIdsAlsoRecords: [...aliases].filter(id => Object.hasOwn(corpus, id)).length,
    joinRows, danglingJoinMembers, siglaRows, conflictRows,
    preliminarySplitGroups: new Set(ids.map(root)).size,
    ht9FacesTogether: Object.hasOwn(corpus, "HT 9a") &&
      Object.hasOwn(corpus, "HT 9b") && root("HT 9a") === root("HT 9b")
  };
}
if (process.argv.length !== 3) {
  console.error("Usage: node research/audit-corpus.mjs <corpus.json>");
  process.exit(2);
}
console.log(JSON.stringify(audit(JSON.parse(readFileSync(process.argv[2], "utf8"))), null, 2));
