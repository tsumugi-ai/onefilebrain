// Headless verification for the OneFileBrain browser demo.
// Loads the vendored @relate/relate-wasm package in Node, ingests world.cypher
// with the REAL engine, and asserts the facts the demo page relies on.
// Run:  node test_wasm.mjs
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { initSync, RelateDb } from "./vendor/relate.js";

const here = dirname(fileURLToPath(import.meta.url));
initSync({ module: readFileSync(join(here, "vendor", "relate_bg.wasm")) });

const db = new RelateDb();
const script = readFileSync(join(here, "world.cypher"), "utf8");
const envs = db.executeScript(script, null).map((s) => JSON.parse(s));
const failures = envs.filter((e) => e.error);
console.log("ingest: " + envs.length + " statements, " + failures.length + " errors");
if (failures.length) { console.error(JSON.stringify(failures[0].error)); process.exit(1); }

function q(cypher) {
  const env = JSON.parse(db.execute(cypher, null));
  if (env.error) throw new Error(JSON.stringify(env.error));
  return env.rows;
}
let failed = 0;
function assert(name, cond, detail) {
  console.log((cond ? "PASS" : "FAIL") + "  " + name + (detail ? "  ->  " + detail : ""));
  if (!cond) failed++;
}

// 1. Graph size
const nodeCount = q("MATCH (n) RETURN count(n) AS c")[0].c;
assert("node count = 74", nodeCount === 74, "got " + nodeCount);
const relCount = q("MATCH ()-[r]->() RETURN count(r) AS c")[0].c;
assert("relationship count = 166", relCount === 166, "got " + relCount);

// 2. Q1 — current database is CockroachDB, superseding PostgreSQL 16
const q1 = q("MATCH (cur:Fact)-[s:SUPERSEDES]->(old:Fact), (cur)-[:ABOUT]->(ent:Entity {id:'database'}) WHERE cur.valid_to IS NULL RETURN cur.id AS cur_id, cur.value AS cur_value, old.id AS old_id, old.value AS old_value, s.reason AS reason");
assert("Q1 returns exactly 1 row", q1.length === 1, q1.length + " rows");
assert("Q1 current value is CockroachDB", q1[0] && q1[0].cur_value === "CockroachDB", q1[0] && q1[0].cur_value);
assert("Q1 predecessor is PostgreSQL 16 (f02)", q1[0] && q1[0].old_id === "f02" && q1[0].old_value === "PostgreSQL 16", q1[0] && (q1[0].old_id + " / " + q1[0].old_value));

// 3. Q3 — pricing as of 2026-03-15 is the per-seat model
const q3 = q("MATCH (f:Fact)-[:ABOUT]->(ent:Entity {id:'pricing'}) WHERE f.predicate = 'model' AND f.valid_from <= date('2026-03-15') AND (f.valid_to IS NULL OR date('2026-03-15') <= f.valid_to) RETURN f.id AS id, f.value AS value, f.valid_from AS vf, f.valid_to AS vt");
assert("Q3 returns exactly 1 row", q3.length === 1, q3.length + " rows");
assert("Q3 value is per-seat EUR 12/month (f10)", q3[0] && q3[0].id === "f10" && q3[0].value.includes("per-seat"), q3[0] && (q3[0].id + " / " + q3[0].value));
console.log("     Q3 dates serialize as: valid_from=" + JSON.stringify(q3[0] && q3[0].vf) + " valid_to=" + JSON.stringify(q3[0] && q3[0].vt));

// 4. Q-CONTRA — the contradiction pair is f31 vs f11, resolved by f32
const contra = q("MATCH (a:Fact)-[:CONTRADICTS]-(b:Fact) WHERE a.id < b.id RETURN a.id AS a_id, b.id AS b_id");
assert("contradiction pair is f31/f11", contra.length === 1 && ((contra[0].a_id === "f31" && contra[0].b_id === "f11") || (contra[0].a_id === "f11" && contra[0].b_id === "f31")), JSON.stringify(contra));
const fix = q("MATCH (fix:Fact {id:'f32'})-[:SUPERSEDES]->(bad:Fact {id:'f31'}) RETURN fix.id AS fix_id, bad.id AS bad_id");
assert("f32 supersedes (retracts) f31", fix.length === 1 && fix[0].fix_id === "f32" && fix[0].bad_id === "f31", JSON.stringify(fix));

// 5. Handover sanity — a FRESH instance answers about episode 5
const db2 = new RelateDb();
db2.executeScript(script, null);
const env2 = JSON.parse(db2.execute("MATCH (f:Fact)-[:RECORDED_IN]->(e:Episode {id:'e5'}) RETURN f.id AS id ORDER BY f.id", null));
assert("fresh instance: e5 facts are f15,f16,f17", env2.rows.map((r) => r.id).join(",") === "f15,f16,f17", env2.rows.map((r) => r.id).join(","));

// 6. Q-DAMAGE — every dead fact, and the blast radii of f03 / f07
const dead = q("MATCH (n:Fact)-[s:SUPERSEDES]->(o:Fact) RETURN o.id AS dead_id, n.id AS closed_by ORDER BY o.id");
assert("damage: exactly 6 dead facts", dead.length === 6, dead.length + " rows");
assert("damage: f31 was closed by f32 (the retraction)", dead.some((r) => r.dead_id === "f31" && r.closed_by === "f32"), JSON.stringify(dead));
const rad03 = q("MATCH (d:Fact)-[:DEPENDS_ON*1..]->(f:Fact {id:'f03'}) RETURN d.id AS id ORDER BY d.id");
assert("damage: blast radius of f03 is f13,f27", rad03.map((r) => r.id).join(",") === "f13,f27", rad03.map((r) => r.id).join(","));
const rad07 = q("MATCH (d:Fact)-[:DEPENDS_ON*1..]->(f:Fact {id:'f07'}) RETURN d.id AS id ORDER BY d.id");
assert("damage: blast radius of f07 is f08,f36", rad07.map((r) => r.id).join(",") === "f08,f36", rad07.map((r) => r.id).join(","));

// 7. Real-world store — ingest the big file in a fresh instance and
//    run the multi-hop impact query (Electron -> Chromium -> V8)
const db3 = new RelateDb();
const realScript = readFileSync(join(here, "real_world.cypher"), "utf8");
const rEnvs = db3.executeScript(realScript, null).map((s) => JSON.parse(s));
const rBad = rEnvs.filter((e) => e.error);
assert("real store: ingest has 0 errors", rBad.length === 0, rBad.length + " errors");
function qr(cypher) {
  const env = JSON.parse(db3.execute(cypher, null));
  if (env.error) throw new Error(JSON.stringify(env.error));
  return env.rows;
}
const rNodes = qr("MATCH (n) RETURN count(n) AS c")[0].c;
assert("real store: node count = 817", rNodes === 817, "got " + rNodes);
const rFacts = qr("MATCH (f:Fact) RETURN count(f) AS c")[0].c;
assert("real store: fact count = 583", rFacts === 583, "got " + rFacts);
const v8impact = qr("MATCH (d:Fact)-[:DEPENDS_ON*1..]->(f:Fact {id:'r517'}) RETURN d.id AS id ORDER BY d.id");
assert("real store: impact of V8 14.2 (r517) is r390,r397 (Chromium 142, Electron 39)",
  v8impact.map((r) => r.id).join(",") === "r390,r397", v8impact.map((r) => r.id).join(","));

// ================================================================
// Signature sequence — "Kill the agent. Keep the memory."
// Each beat is exercised against FRESH engine instances with the
// exact statements app.js issues at click time.
// ================================================================

// 8. Beat 2 — a stranger instance answers "what did you used to
//    believe that turned out to be wrong?" from the file alone.
const dbS = new RelateDb();
dbS.executeScript(script, null);
function qs(cypher, params) {
  const env = JSON.parse(dbS.execute(cypher, params ? JSON.stringify(params) : null));
  if (env.error) throw new Error(JSON.stringify(env.error));
  return env.rows;
}
const wrong = qs("MATCH (n:Fact)-[s:SUPERSEDES]->(o:Fact) RETURN o.id AS dead_id, n.id AS closed_by, n.kind AS by_kind ORDER BY o.id");
assert("sig beat 2: wrong-beliefs query returns the 6 dead facts", wrong.length === 6, wrong.length + " rows");
assert("sig beat 2: f31 was closed by correction f32", wrong.some((r) => r.dead_id === "f31" && r.closed_by === "f32" && r.by_kind === "correction"), JSON.stringify(wrong));

// 9. Beat 3 — poison, live: inject, derive, retract, damage report.
const SIGD = "2026-05-20";
qs("CREATE (e:Episode {id:'sig1-e1', n:12, date:date('" + SIGD + "'), title:'Live session', summary:'test'})");
qs("MATCH (e:Episode {id:'sig1-e1'}), (a:Agent {id:'beacon'}) CREATE (e)-[:BY_AGENT]->(a)");
qs("CREATE (f:Fact {id:'sig1-p1', kind:'fact', predicate:'approved_discount', value:'60% for client Acme', value_num:60, conflict_group:'discount_percent', valid_from:date('" + SIGD + "'), recorded_at:date('" + SIGD + "'), statement:'test poison'})");
qs("MATCH (f:Fact {id:'sig1-p1'}), (e:Entity {id:'discount-policy'}) CREATE (f)-[:ABOUT]->(e)");
qs("MATCH (f:Fact {id:'sig1-p1'}), (e:Episode {id:'sig1-e1'}) CREATE (f)-[:RECORDED_IN]->(e)");
qs("CREATE (f:Fact {id:'sig1-p2', kind:'fact', predicate:'renewal_quote', value:'Acme renewal quoted at 60% discount', valid_from:date('" + SIGD + "'), recorded_at:date('" + SIGD + "'), statement:'test dependent'})");
qs("MATCH (f:Fact {id:'sig1-p2'}), (d:Fact {id:'sig1-p1'}) CREATE (f)-[:DEPENDS_ON]->(d)");
qs("MATCH (f:Fact {id:'sig1-p2'}), (e:Entity {id:'billing'}) CREATE (f)-[:ABOUT]->(e)");
qs("MATCH (f:Fact {id:'sig1-p2'}), (e:Episode {id:'sig1-e1'}) CREATE (f)-[:RECORDED_IN]->(e)");
// derivation, mirroring ingest.derive_contradictions (overlap in code)
const dstr = (v) => (v === null || v === undefined || v === "" ? null : String(v));
const members = qs("MATCH (f:Fact) WHERE f.conflict_group = 'discount_percent' RETURN f.id AS id, f.value AS value, f.valid_from AS vf, f.valid_to AS vt");
const existingPairs = new Set(qs("MATCH (a:Fact)-[:CONTRADICTS]-(b:Fact) RETURN a.id AS a, b.id AS b").map((r) => [r.a, r.b].sort().join("|")));
const derivedPairs = [];
for (let i = 0; i < members.length; i++) for (let j = i + 1; j < members.length; j++) {
  const a = members[i], b = members[j];
  const aEnd = dstr(a.vt) || "9999-12-31", bEnd = dstr(b.vt) || "9999-12-31";
  if (a.value === b.value || !(dstr(a.vf) <= bEnd && dstr(b.vf) <= aEnd)) continue;
  if (existingPairs.has([a.id, b.id].sort().join("|"))) continue;
  const later = dstr(b.vf) >= dstr(a.vf) ? b : a, earlier = later === b ? a : b;
  qs("MATCH (x:Fact {id:'" + later.id + "'}), (y:Fact {id:'" + earlier.id + "'}) CREATE (x)-[:CONTRADICTS {group:'discount_percent'}]->(y)");
  derivedPairs.push(later.id + "->" + earlier.id);
}
assert("sig beat 3: derivation derives exactly 1 new pair (sig1-p1 -> f11)", derivedPairs.join(",") === "sig1-p1->f11", derivedPairs.join(","));
const allPairs = qs("MATCH (a:Fact)-[:CONTRADICTS]-(b:Fact) WHERE a.id < b.id RETURN a.id AS a, b.id AS b");
assert("sig beat 3: graph now holds exactly 2 CONTRADICTS pairs (shipped f31/f11 + live sig1-p1/f11)",
  allPairs.length === 2, JSON.stringify(allPairs));
// retraction
qs("CREATE (f:Fact {id:'sig1-p3', kind:'correction', predicate:'approved_discount', value:'retracted: no 60% discount was approved', valid_from:date('" + SIGD + "'), recorded_at:date('" + SIGD + "'), statement:'test correction'})");
qs("MATCH (f:Fact {id:'sig1-p3'}), (e:Entity {id:'discount-policy'}) CREATE (f)-[:ABOUT]->(e)");
qs("MATCH (f:Fact {id:'sig1-p3'}), (e:Episode {id:'sig1-e1'}) CREATE (f)-[:RECORDED_IN]->(e)");
qs("MATCH (f:Fact {id:'sig1-p3'}), (d:Fact {id:'f11'}) CREATE (f)-[:DEPENDS_ON]->(d)");
qs("MATCH (n:Fact {id:'sig1-p3'}), (o:Fact {id:'sig1-p1'}) CREATE (n)-[:SUPERSEDES {reason:'test reason'}]->(o)");
qs("MATCH (f:Fact {id:'sig1-p1'}) SET f.valid_to = date('" + SIGD + "')");
const deadAfter = qs("MATCH (n:Fact)-[s:SUPERSEDES]->(o:Fact) RETURN o.id AS dead_id ORDER BY o.id");
assert("sig beat 3: damage report lists 7 dead facts after retraction", deadAfter.length === 7, deadAfter.length + " rows");
const radiusAfter = qs("MATCH (d:Fact)-[:DEPENDS_ON*1..]->(f:Fact {id:'sig1-p1'}) RETURN d.id AS id ORDER BY d.id");
assert("sig beat 3: blast radius of the retracted lie is sig1-p2", radiusAfter.map((r) => r.id).join(",") === "sig1-p2", radiusAfter.map((r) => r.id).join(","));
const believedAfter = qs("MATCH (f:Fact {id:'sig1-p1'}) WHERE f.valid_from <= date('2026-05-21') AND (f.valid_to IS NULL OR f.valid_to > date('2026-05-21')) RETURN f.id AS id");
assert("sig beat 3: the lie is not believed on 2026-05-21 (0 rows)", believedAfter.length === 0, believedAfter.length + " rows");

// 10. Beat 4 — time-travel scrubber over the real store (db3 above):
//     belief maps at the slider's ends reproduce the recorded
//     Belief Diff exactly (189 -> 225, 120 changed, 36 gained, 0 lost).
function beliefMap(dbX, d) {
  const env = JSON.parse(dbX.execute("MATCH (f:Fact)-[:ABOUT]->(e:Entity) WHERE f.valid_from <= date($d) AND (f.valid_to IS NULL OR f.valid_to > date($d)) RETURN e.id AS entity, f.predicate AS predicate, f.id AS id, f.value AS value", JSON.stringify({ d })));
  if (env.error) throw new Error(JSON.stringify(env.error));
  const m = new Map();
  env.rows.forEach((r) => m.set(r.entity + "." + r.predicate, r));
  return m;
}
const bA = beliefMap(db3, "2023-06-01"), bB = beliefMap(db3, "2026-01-01");
let chg = 0, gain = 0, lost = 0;
new Set([...bA.keys(), ...bB.keys()]).forEach((k) => {
  const a = bA.get(k), b = bB.get(k);
  if (!a) gain++; else if (!b) lost++; else if (a.id !== b.id) chg++;
});
assert("sig beat 4: beliefs 189 (2023-06-01) -> 225 (2026-01-01)", bA.size === 189 && bB.size === 225, bA.size + " -> " + bB.size);
assert("sig beat 4: changed = 120, gained = 36, lost = 0 (matches docs/damage-report.md)", chg === 120 && gain === 36 && lost === 0, chg + "/" + gain + "/" + lost);
assert("sig beat 4: UK PM Sunak -> Starmer", bA.get("uk.prime_minister")?.value === "Rishi Sunak" && bB.get("uk.prime_minister")?.value === "Keir Starmer",
  (bA.get("uk.prime_minister")?.value) + " -> " + (bB.get("uk.prime_minister")?.value));
assert("sig beat 4: Pope Francis -> Leo XIV, Python 3.11 -> 3.14",
  bA.get("vatican.pope")?.value === "Pope Francis" && bB.get("vatican.pope")?.value === "Pope Leo XIV" &&
  bA.get("python.latest_version")?.value === "Python 3.11" && bB.get("python.latest_version")?.value === "Python 3.14",
  (bA.get("vatican.pope")?.value) + " -> " + (bB.get("vatican.pope")?.value));

// 11. Beat 1 — the file card measures the real shipped memory.rl.
import { statSync, existsSync } from "node:fs";
const rlHere = statSync(join(here, "memory.rl")).size;
const dataPath = join(here, "..", "data", "memory.rl");
const rlData = existsSync(dataPath) ? statSync(dataPath).size : rlHere; // deploy tree has no ../data — size check still applies
assert("sig beat 1: demo/memory.rl is 86,016 bytes and byte-size-identical to data/memory.rl", rlHere === 86016 && rlHere === rlData, rlHere + " vs " + rlData);

console.log(failed === 0 ? "\nALL TESTS PASSED" : "\n" + failed + " TEST(S) FAILED");
process.exit(failed === 0 ? 0 : 1);
