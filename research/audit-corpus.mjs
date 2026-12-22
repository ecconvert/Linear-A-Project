import { readFileSync } from "node:fs";
export function audit(corpus, policy) {
  if (!Array.isArray(policy?.groupTogether) || !Array.isArray(policy?.excludePendingReview))
    throw new Error("Invalid split policy");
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
  const preliminarySplitGroups = new Set(ids.map(root)).size;
  const reviewFamily = family => {
    if (!Array.isArray(family.ids) || family.ids.length < 2 ||
        new Set(family.ids).size !== family.ids.length)
      throw new Error("Invalid split family: " + JSON.stringify(family));
    for (const id of family.ids) {
      if (!Object.hasOwn(corpus, id)) throw new Error("Unknown split record: " + id);
    }
  };
  let newlyConnectedFamilies = 0;
  for (const family of policy.groupTogether) {
    reviewFamily(family);
    if (!family.relation || !family.sources?.length) throw new Error("Unsourced split family");
    if (new Set(family.ids.map(root)).size > 1) newlyConnectedFamilies++;
    for (const id of family.ids.slice(1)) join(family.ids[0], id);
  }
  // Quarantine entire connected components, not just the listed witnesses.
  const excluded = new Set();
  for (const family of policy.excludePendingReview) {
    reviewFamily(family);
    for (const id of family.ids) excluded.add(root(id));
  }
  return {
    rows: ids.length, faceRows, namedParentGroups: aliases.size,
    parentIdsAlsoRecords: [...aliases].filter(id => Object.hasOwn(corpus, id)).length,
    joinRows, danglingJoinMembers, siglaRows, conflictRows,
    preliminarySplitGroups,
    reviewedSplitGroups: new Set(ids.map(root)).size,
    newlyConnectedFamilies,
    quarantinedRows: ids.filter(id => excluded.has(root(id))).sort(),
    reviewedFamiliesTogether: policy.groupTogether.every(family => new Set(family.ids.map(root)).size === 1),
    ht9FacesTogether: Object.hasOwn(corpus, "HT 9a") &&
      Object.hasOwn(corpus, "HT 9b") && root("HT 9a") === root("HT 9b")
  };
}
if (process.argv.length !== 3) {
  console.error("Usage: node research/audit-corpus.mjs <corpus.json>");
  process.exit(2);
}
const policy = JSON.parse(readFileSync(new URL("./split-policy.json", import.meta.url), "utf8"));
const result = audit(JSON.parse(readFileSync(process.argv[2], "utf8")), policy);
console.log(JSON.stringify(result, null, 2));
const expected = JSON.parse(readFileSync(new URL("./coverage.json", import.meta.url), "utf8"));
if (JSON.stringify(result) !== JSON.stringify(expected)) {
  console.error("Corpus audit disagrees with the pinned snapshot; review the input and split policy.");
  process.exitCode = 1;
}
