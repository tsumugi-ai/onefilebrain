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

console.log(failed === 0 ? "\nALL TESTS PASSED" : "\n" + failed + " TEST(S) FAILED");
process.exit(failed === 0 ? 0 : 1);
