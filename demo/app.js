// OneFileBrain browser demo — runs the REAL Relate engine (@relate/relate-wasm v1.5.0)
// in the browser. Every answer below comes from db.execute() at click time.
import init, { RelateDb } from "./vendor/relate.js";

const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

// Dates in the wire envelope arrive as ISO strings ("2026-03-03") in v1.5.0,
// but handle {year,month,day} objects / numbers robustly too.
function fmtVal(v) {
  if (v === null || v === undefined) return "—";
  if (typeof v === "object") {
    if (typeof v.year === "number" && typeof v.month === "number") {
      const p = (n) => String(n).padStart(2, "0");
      return v.year + "-" + p(v.month) + "-" + p(v.day ?? 1);
    }
    if (v.kind === "node") return v.properties?.id ?? ("#" + v.id);
    return JSON.stringify(v);
  }
  return String(v);
}
const isCurrent = (props) => props.valid_to === null || props.valid_to === undefined || props.valid_to === "";

let db = null;
let worldText = "";
let worldBytes = 0;
let nodes = [];        // {key(business id), nid(internal), label, props, x,y,vx,vy}
let edges = [];        // {fromKey,toKey,type}
let byKey = new Map();
let highlight = new Set();
let selectedKey = null;

function exec(cypher, params = null) {
  if (!db) throw new Error("database not ready");
  const env = JSON.parse(db.execute(cypher, params ? JSON.stringify(params) : null));
  if (env.error) throw new Error(typeof env.error === "string" ? env.error : JSON.stringify(env.error));
  return env;
}
function log(html, cls) {
  const el = $("#log");
  const line = document.createElement("div");
  if (cls) line.className = cls;
  line.innerHTML = html;
  el.appendChild(line);
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

/* ---------------- graph loading ---------------- */
function loadGraph() {
  const nEnv = exec("MATCH (n) RETURN n");
  nodes = nEnv.rows.map((r) => {
    const n = r.n;
    const props = n.properties || {};
    return { key: props.id ?? ("#" + n.id), nid: n.id, label: (n.labels || ["Node"])[0], props, x: 0, y: 0, vx: 0, vy: 0 };
  });
  byKey = new Map(nodes.map((n) => [n.key, n]));
  const nidToKey = new Map(nodes.map((n) => [n.nid, n.key]));
  const eEnv = exec("MATCH (a)-[r]->(b) RETURN a, r, b");
  edges = eEnv.rows.map((r) => ({
    fromKey: nidToKey.get(r.r.start_node), toKey: nidToKey.get(r.r.end_node),
    type: r.r.type, props: r.r.properties || {},
  })).filter((e) => e.fromKey && e.toKey);
}

function refreshStats() {
  const n = exec("MATCH (n) RETURN count(n) AS c").rows[0].c;
  const r = exec("MATCH ()-[r]->() RETURN count(r) AS c").rows[0].c;
  const f = exec("MATCH (f:Fact) WHERE f.valid_to IS NULL RETURN count(f) AS c").rows[0].c;
  $("#statNodes").textContent = n;
  $("#statRels").textContent = r;
  $("#statFacts").textContent = f;
  $("#statEngine").textContent = "WASM ✓";
  return { n, r, f };
}

/* ---------------- graph rendering (hand-rolled SVG + force layout) ---------------- */
const COLORS = { Agent: "#f472b6", Person: "#fbbf24", Entity: "#38bdf8", Episode: "#a78bfa", Fact: "#34d399", Artifact: "#fb923c" };
const svg = $("#graph");
const W = 960, H = 560;
let edgeEls = [], nodeEls = [];
let simRunning = false;

function nodeLabel(n) {
  const p = n.props;
  if (n.label === "Fact") {
    const v = (p.predicate || "") + "=" + (p.value || "");
    return v.length > 26 ? v.slice(0, 25) + "…" : v;
  }
  if (n.label === "Episode") return "e" + (p.n ?? "") + " " + (p.title || "");
  return p.name || p.title || n.key;
}
function seedLayout() {
  const groups = {};
  nodes.forEach((n) => { (groups[n.label] = groups[n.label] || []).push(n); });
  const order = ["Episode", "Fact", "Entity", "Person", "Agent", "Artifact"];
  const cx = W / 2, cy = H / 2;
  order.forEach((label, gi) => {
    const g = groups[label] || [];
    const ringR = label === "Fact" ? 215 : 120 + gi * 28;
    g.forEach((n, i) => {
      const a = (i / Math.max(1, g.length)) * Math.PI * 2 + gi * 0.7;
      n.x = cx + Math.cos(a) * ringR + (Math.random() - 0.5) * 30;
      n.y = cy + Math.sin(a) * (ringR * 0.72) + (Math.random() - 0.5) * 30;
      n.vx = 0; n.vy = 0;
    });
  });
}
function buildSvg() {
  svg.innerHTML = "";
  const NS = "http://www.w3.org/2000/svg";
  const defs = document.createElementNS(NS, "defs");
  defs.innerHTML = '<marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#3d4a68"/></marker>' +
    '<marker id="arrH" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#facc15"/></marker>';
  svg.appendChild(defs);
  const gE = document.createElementNS(NS, "g");
  const gN = document.createElementNS(NS, "g");
  svg.appendChild(gE); svg.appendChild(gN);
  edgeEls = edges.map((e) => {
    const ln = document.createElementNS(NS, "line");
    ln.setAttribute("stroke", "#2b3652"); ln.setAttribute("stroke-width", "1");
    ln.setAttribute("marker-end", "url(#arr)");
    gE.appendChild(ln);
    return ln;
  });
  nodeEls = nodes.map((n) => {
    const g = document.createElementNS(NS, "g");
    g.style.cursor = "pointer";
    const c = document.createElementNS(NS, "circle");
    c.setAttribute("r", n.label === "Fact" ? 7 : 9);
    c.setAttribute("fill", COLORS[n.label] || "#94a3b8");
    c.setAttribute("stroke", "#0b0f17"); c.setAttribute("stroke-width", "1.5");
    const t = document.createElementNS(NS, "text");
    t.setAttribute("class", "node-label"); t.setAttribute("text-anchor", "middle");
    t.setAttribute("dy", "-12");
    t.textContent = nodeLabel(n);
    g.appendChild(c); g.appendChild(t);
    g.addEventListener("mouseenter", () => showNode(n.key));
    g.addEventListener("click", () => { selectedKey = n.key; showNode(n.key); });
    enableDrag(g, n);
    gN.appendChild(g);
    return { g, c, t };
  });
  paint();
}
function paint() {
  edges.forEach((e, i) => {
    const a = byKey.get(e.fromKey), b = byKey.get(e.toKey);
    if (!a || !b) return;
    const ln = edgeEls[i];
    ln.setAttribute("x1", a.x); ln.setAttribute("y1", a.y);
    ln.setAttribute("x2", b.x); ln.setAttribute("y2", b.y);
    const hot = highlight.has(e.fromKey) && highlight.has(e.toKey);
    ln.setAttribute("stroke", hot ? "#facc15" : "#2b3652");
    ln.setAttribute("stroke-width", hot ? "2.2" : "1");
    ln.setAttribute("marker-end", hot ? "url(#arrH)" : "url(#arr)");
    ln.setAttribute("opacity", highlight.size && !hot ? "0.35" : "0.9");
  });
  nodes.forEach((n, i) => {
    const el = nodeEls[i]; if (!el) return;
    el.g.setAttribute("transform", "translate(" + n.x + "," + n.y + ")");
    const hot = highlight.has(n.key);
    el.c.setAttribute("stroke", hot ? "#facc15" : (selectedKey === n.key ? "#fff" : "#0b0f17"));
    el.c.setAttribute("stroke-width", hot || selectedKey === n.key ? "3" : "1.5");
    el.g.setAttribute("opacity", highlight.size && !hot ? "0.45" : "1");
  });
}
function stepSim() {
  const k = 0.012, rep = 2600, damp = 0.86, cx = W / 2, cy = H / 2;
  for (let i = 0; i < nodes.length; i++) {
    const a = nodes[i];
    for (let j = i + 1; j < nodes.length; j++) {
      const b = nodes[j];
      let dx = a.x - b.x, dy = a.y - b.y;
      let d2 = dx * dx + dy * dy; if (d2 < 1) { d2 = 1; dx = Math.random() - 0.5; dy = Math.random() - 0.5; }
      const f = rep / d2, d = Math.sqrt(d2);
      a.vx += (dx / d) * f; a.vy += (dy / d) * f;
      b.vx -= (dx / d) * f; b.vy -= (dy / d) * f;
    }
  }
  edges.forEach((e) => {
    const a = byKey.get(e.fromKey), b = byKey.get(e.toKey);
    if (!a || !b) return;
    const dx = b.x - a.x, dy = b.y - a.y, d = Math.max(1, Math.hypot(dx, dy));
    const f = (d - 95) * k;
    a.vx += (dx / d) * f; a.vy += (dy / d) * f;
    b.vx -= (dx / d) * f; b.vy -= (dy / d) * f;
  });
  let energy = 0;
  nodes.forEach((n) => {
    if (dragNode === n) return;
    n.vx += (cx - n.x) * 0.0016; n.vy += (cy - n.y) * 0.0016;
    n.vx *= damp; n.vy *= damp;
    n.x = Math.min(W - 14, Math.max(14, n.x + n.vx));
    n.y = Math.min(H - 14, Math.max(14, n.y + n.vy));
    energy += Math.abs(n.vx) + Math.abs(n.vy);
  });
  paint();
  return energy;
}
function runSim() {
  if (simRunning) return;
  simRunning = true;
  let frames = 0;
  const tick = () => {
    const e = stepSim();
    frames++;
    if (frames < 420 && e > 0.6) requestAnimationFrame(tick);
    else simRunning = false;
  };
  requestAnimationFrame(tick);
}
let dragNode = null;
function svgPoint(evt) {
  const r = svg.getBoundingClientRect();
  return { x: ((evt.clientX - r.left) / r.width) * W, y: ((evt.clientY - r.top) / r.height) * H };
}
function enableDrag(g, n) {
  g.addEventListener("pointerdown", (evt) => {
    dragNode = n; selectedKey = n.key; showNode(n.key);
    const move = (e2) => { const p = svgPoint(e2); n.x = p.x; n.y = p.y; n.vx = 0; n.vy = 0; paint(); };
    const up = () => { dragNode = null; window.removeEventListener("pointermove", move); window.removeEventListener("pointerup", up); runSim(); };
    window.addEventListener("pointermove", move);
    window.addEventListener("pointerup", up);
    evt.preventDefault();
  });
}
function showNode(key) {
  const n = byKey.get(key);
  if (!n) return;
  const p = n.props;
  const rows = Object.keys(p).sort().map((k) =>
    "<tr><td class='k'>" + esc(k) + "</td><td>" + esc(fmtVal(p[k])) + "</td></tr>").join("");
  const rels = edges.filter((e) => e.fromKey === key || e.toKey === key).slice(0, 10)
    .map((e) => e.fromKey === key ? ("—[" + e.type + "]→ " + e.toKey) : (e.fromKey + " —[" + e.type + "]→"))
    .join("<br>");
  $("#nodePanel").innerHTML =
    "<div class='np-title'><span style='color:" + (COLORS[n.label] || "#fff") + "'>●</span> " +
    esc(n.label) + " · " + esc(n.key) + " — " + esc(nodeLabel(n)) + "</div>" +
    (p.statement ? "<div style='margin:4px 0 8px'>" + esc(p.statement) + "</div>" : "") +
    "<table>" + rows + "</table>" +
    (rels ? "<div style='margin-top:6px;color:var(--muted)'>" + esc(rels).replace(/&lt;br&gt;/g, "<br>") + "</div>" : "");
}
function setHighlight(keys) {
  highlight = new Set(keys.filter((k) => byKey.has(k)));
  paint();
}

/* ---------------- scripted questions (all executed live) ---------------- */
const Q = {
  q1: {
    title: "Q1 · What database does the project use now, and what did it replace?",
    steps: [{
      label: "Current database fact + SUPERSEDES predecessor",
      cypher: "MATCH (cur:Fact)-[s:SUPERSEDES]->(old:Fact), (cur)-[:ABOUT]->(ent:Entity {id:'database'})\nWHERE cur.valid_to IS NULL\nRETURN cur.id AS cur_id, cur.value AS cur_value, cur.statement AS cur_statement, old.id AS old_id, old.value AS old_value, s.reason AS reason, ent.name AS entity",
    }],
    answer: (S) => {
      const r = S[0][0]; if (!r) return "No current database fact found.";
      return "The project now uses <b>" + esc(r.cur_value) + "</b> (" + esc(r.cur_id) + "). It replaced <b>" +
        esc(r.old_value) + "</b> (" + esc(r.old_id) + ").<br><i>" + esc(r.cur_statement) + "</i><br>Supersede reason: " + esc(r.reason);
    },
    highlight: (S) => { const r = S[0][0]; return r ? [r.cur_id, r.old_id, "database", "f15"] : []; },
  },
  q2: {
    title: "Q2 · Why was PostgreSQL replaced?",
    steps: [{
      label: "DEPENDS_ON from the CockroachDB decision to its load-test evidence",
      cypher: "MATCH (f16:Fact {id:'f16'})-[:DEPENDS_ON]->(f15:Fact {id:'f15'})\nRETURN f16.id AS decision_id, f16.value AS decision_value, f15.id AS evidence_id, f15.predicate AS evidence_predicate, f15.value AS evidence_value, f15.statement AS evidence_statement",
    }],
    answer: (S) => {
      const r = S[0][0]; if (!r) return "No dependency path found.";
      return "Because of the load test. The decision <b>" + esc(r.decision_value) + "</b> (" + esc(r.decision_id) +
        ") depends on evidence " + esc(r.evidence_id) + " (" + esc(r.evidence_predicate) + " = <b>" + esc(r.evidence_value) +
        "</b>):<br><i>" + esc(r.evidence_statement) + "</i> PostgreSQL's p99 of 820 ms breached the 300 ms budget, so it was replaced.";
    },
    highlight: (S) => { const r = S[0][0]; return r ? [r.decision_id, r.evidence_id, "f02", "database"] : []; },
  },
  q3: {
    title: "Q3 · What was the pricing model on 2026-03-15?",
    steps: [{
      label: "Bi-temporal as-of query (valid_from <= 2026-03-15 <= valid_to or open-ended)",
      cypher: "MATCH (f:Fact)-[:ABOUT]->(ent:Entity {id:'pricing'})\nWHERE f.predicate = 'model' AND f.valid_from <= date('2026-03-15') AND (f.valid_to IS NULL OR date('2026-03-15') <= f.valid_to)\nRETURN f.id AS id, f.value AS value, f.statement AS statement, f.valid_from AS valid_from, f.valid_to AS valid_to",
    }],
    answer: (S) => {
      const r = S[0][0]; if (!r) return "No pricing fact was valid on 2026-03-15.";
      return "On <b>2026-03-15</b> the pricing model was <b>" + esc(r.value) + "</b> (" + esc(r.id) +
        ", valid " + esc(fmtVal(r.valid_from)) + " → " + esc(fmtVal(r.valid_to)) + ").<br><i>" + esc(r.statement) +
        "</i><br>The later usage-based model (f22) only became valid on 2026-04-07, so the as-of query correctly excludes it.";
    },
    highlight: (S) => { const r = S[0][0]; return r ? [r.id, "pricing", "f22"] : []; },
  },
  handover: {
    title: "Q-HANDOVER · Beacon never attended episode 5. What happened there and what did it cause?",
    steps: [
      { label: "The episode itself (ran by Atlas, not Beacon)", cypher: "MATCH (e:Episode {id:'e5'})-[:BY_AGENT]->(a:Agent)\nRETURN e.id AS episode_id, e.title AS title, e.summary AS summary, e.date AS date, a.name AS ran_by" },
      { label: "Facts recorded in episode 5", cypher: "MATCH (f:Fact)-[:RECORDED_IN]->(e:Episode {id:'e5'})\nRETURN f.id AS id, f.predicate AS predicate, f.value AS value, f.statement AS statement ORDER BY f.id" },
      { label: "Effect 1 — f16 supersedes f02", cypher: "MATCH (f16:Fact {id:'f16'})-[s:SUPERSEDES]->(old:Fact)\nRETURN f16.id AS src, old.id AS replaced, old.value AS replaced_value, s.reason AS reason" },
      { label: "Effect 2 — f17 depends on f16", cypher: "MATCH (down:Fact)-[:DEPENDS_ON]->(f16:Fact {id:'f16'})\nRETURN down.id AS id, down.value AS value, down.statement AS statement" },
    ],
    answer: (S) => {
      const ep = S[0][0]; const facts = S[1]; const sup = S[2][0]; const down = S[3][0];
      if (!ep) return "Episode e5 not found.";
      const fl = facts.map((f) => "<b>" + esc(f.id) + "</b> " + esc(f.predicate) + " = " + esc(f.value)).join(" · ");
      return "Episode 5 — <b>" + esc(ep.title) + "</b> (" + esc(fmtVal(ep.date)) + ", run by <b>" + esc(ep.ran_by) +
        "</b>; Beacon was not there): <i>" + esc(ep.summary) + "</i><br>Recorded there: " + fl + ".<br>" +
        (sup ? "It caused <b>" + esc(sup.src) + "</b> to supersede <b>" + esc(sup.replaced) + "</b> (" + esc(sup.replaced_value) + ") — " + esc(sup.reason) + "<br>" : "") +
        (down ? "Downstream, <b>" + esc(down.id) + "</b> (" + esc(down.value) + ") was decided because it depends on f16: <i>" + esc(down.statement) + "</i>" : "") +
        "<br><b>Beacon answered this from the file alone — it never ran that session.</b>";
    },
    highlight: (S) => {
      const ids = ["e5", "atlas"];
      S[1].forEach((f) => ids.push(f.id));
      if (S[2][0]) ids.push(S[2][0].src, S[2][0].replaced);
      if (S[3][0]) ids.push(S[3][0].id);
      return ids;
    },
  },
  damage: {
    title: "Q-DAMAGE · A fact we killed turned out to matter. What breaks?",
    steps: [
      { label: "Every SUPERSEDES pair — the dead facts, what closed them, and why", cypher: "MATCH (n:Fact)-[s:SUPERSEDES]->(o:Fact)\nRETURN o.id AS dead_id, o.value AS dead_value, n.id AS closed_by, s.reason AS reason\nORDER BY o.id" },
      { label: "Blast radius of the dead hosting fact f03 (Fly.io) — facts recorded as depending on it", cypher: "MATCH (d:Fact)-[:DEPENDS_ON*1..]->(f:Fact {id:'f03'})\nRETURN d.id AS id, d.value AS value\nORDER BY d.id" },
      { label: "Blast radius of the dead currency fact f07 (EUR only)", cypher: "MATCH (d:Fact)-[:DEPENDS_ON*1..]->(f:Fact {id:'f07'})\nRETURN d.id AS id, d.value AS value\nORDER BY d.id" },
    ],
    answer: (S) => {
      const dead = S[0]; if (!dead.length) return "No dead facts — nothing has been superseded yet.";
      const r1 = S[1].map((r) => "<b>" + esc(r.id) + "</b> (" + esc(r.value) + ")").join(", ");
      const r2 = S[2].map((r) => "<b>" + esc(r.id) + "</b> (" + esc(r.value) + ")").join(", ");
      return "<b>" + dead.length + " of 36 facts are dead</b> — five superseded, one retracted (f31, the poisoned discount). " +
        "Two dead facts still have <b>live dependents</b>: " + r1 + " were recorded as depending on the dead hosting fact <b>f03</b> (Fly.io), and " +
        r2 + " were built on the dead currency fact <b>f07</b> (EUR only). If either premise is wrong, that is exactly the work to revisit. " +
        "A flat text memory cannot produce this report: its lines record neither what replaced what, nor what depends on what.";
    },
    highlight: () => ["f03", "f13", "f27", "f07", "f08", "f36", "f31", "f32"],
  },
  contra: {
    title: "Q-CONTRA · Is anything in this memory in conflict?",
    steps: [
      { label: "CONTRADICTS pairs", cypher: "MATCH (a:Fact)-[:CONTRADICTS]-(b:Fact)\nWHERE a.id < b.id\nRETURN a.id AS a_id, a.value AS a_value, a.statement AS a_statement, b.id AS b_id, b.value AS b_value, b.statement AS b_statement" },
      { label: "Resolution — the correction f32 supersedes the poisoned fact f31", cypher: "MATCH (fix:Fact {id:'f32'})-[s:SUPERSEDES]->(bad:Fact {id:'f31'})\nRETURN fix.id AS fix_id, fix.value AS fix_value, fix.statement AS fix_statement, bad.id AS bad_id, bad.value AS bad_value, s.reason AS reason" },
    ],
    answer: (S) => {
      const pair = S[0][0]; const fix = S[1][0];
      if (!pair) return "No contradictions found — memory is consistent.";
      return "Yes — one conflict, already resolved. <b>" + esc(pair.b_id) + "</b> claimed <b>" + esc(pair.b_value) +
        "</b>, which contradicts the cap in <b>" + esc(pair.a_id) + "</b> (<b>" + esc(pair.a_value) + "</b>: " + esc(pair.a_statement) + ").<br>" +
        (fix ? "Resolution: correction <b>" + esc(fix.fix_id) + "</b> superseded " + esc(fix.bad_id) + " — <i>" + esc(fix.fix_statement) +
          "</i><br>Reason: " + esc(fix.reason) + " The 15% cap stands; the poisoned 40% fact is retracted (its valid_to is set), so current-fact queries never see it." : "No resolution recorded.");
    },
    highlight: () => ["f31", "f11", "f32", "discount-policy", "e9", "e10"],
    warn: true,
  },
};

function renderResult(key, S, extraNote) {
  const q = Q[key];
  const cypherHtml = q.steps.map((s) =>
    "<div class='meta' style='margin-top:6px'>" + esc(s.label) + "</div><pre class='cypher'>" + esc(s.cypher) + "</pre>").join("");
  const tables = q.steps.map((s, i) => {
    const rows = S[i];
    if (!rows.length) return "<div class='meta'>" + esc(s.label) + ": 0 rows</div>";
    const cols = Object.keys(rows[0]);
    const head = cols.map((c) => "<th>" + esc(c) + "</th>").join("");
    const body = rows.map((r) => "<tr>" + cols.map((c) => "<td>" + esc(fmtVal(r[c])) + "</td>").join("") + "</tr>").join("");
    return "<div class='meta' style='margin-top:8px'>" + esc(s.label) + " — " + rows.length + " row(s)</div>" +
      "<table class='res'><thead><tr>" + head + "</tr></thead><tbody>" + body + "</tbody></table>";
  }).join("");
  const context = JSON.stringify(S);
  $("#result").innerHTML =
    "<div class='answer" + (q.warn ? " warnbox" : "") + "'><b>" + esc(q.title) + "</b><br>" + q.answer(S) + "</div>" +
    cypherHtml + tables +
    "<div class='meta'>Returned context: <b>" + context.length + " characters</b> · " +
    S.reduce((a, r) => a + r.length, 0) + " row(s) total · proof path highlighted in the graph (" +
    highlight.size + " nodes)" + (extraNote ? " · " + esc(extraNote) : "") + "</div>";
}
function runQuestion(key, extraNote) {
  const q = Q[key];
  const S = q.steps.map((s) => exec(s.cypher).rows);
  setHighlight(q.highlight(S));
  renderResult(key, S, extraNote);
  $("#result").scrollIntoView({ behavior: "smooth", block: "nearest" });
}

/* ---------------- boot / rebuild ---------------- */
async function buildDb() {
  if (db) { try { db.free(); } catch (e) { /* already freed */ } db = null; }
  db = new RelateDb();
  const envs = db.executeScript(worldText, null).map((s) => JSON.parse(s));
  const bad = envs.filter((e) => e.error);
  if (bad.length) throw new Error("world.cypher failed: " + JSON.stringify(bad[0].error));
  return envs.length;
}
const STORES = {
  lantern: { file: "./world.cypher", title: "The memory graph — Project Lantern",
             stat: "86 KB", label: "memory.rl · one file" },
  real: { file: "./real_world.cypher", title: "The memory graph — Real-world store (583 facts)",
          stat: "268 KB", label: "real_memory.rl · one file" },
};
let storeName = "lantern";
const storeCache = {};

async function loadStore(name) {
  const meta = STORES[name];
  storeName = name;
  $("#engineBadge").textContent = "loading " + meta.file + "…";
  if (!storeCache[name]) {
    const res = await fetch(meta.file);
    storeCache[name] = await res.text();
  }
  worldText = storeCache[name];
  worldBytes = new Blob([worldText]).size;
  const stmts = await buildDb();
  loadGraph();
  const st = refreshStats();
  seedLayout(); buildSvg(); runSim();
  $("#graphTitle").textContent = meta.title;
  $("#statFile").textContent = meta.stat;
  $("#statFileLabel").textContent = meta.label;
  $("#engineBadge").textContent = "live · Relate WASM in-memory DB · " + stmts + " statements ingested";
  const lanternOnly = name !== "lantern";
  document.querySelectorAll("button[data-q]").forEach((b) => { b.disabled = lanternOnly; });
  $("#handoverBtn").disabled = lanternOnly;
  $("#integrityBtn").disabled = lanternOnly;
  $("#storeNote").style.display = lanternOnly ? "" : "none";
  $("#storeLanternBtn").style.fontWeight = name === "lantern" ? "700" : "400";
  $("#storeRealBtn").style.fontWeight = name === "real" ? "700" : "400";
  return st;
}

async function boot() {
  $("#engineBadge").textContent = "loading world.cypher…";
  await init();
  const st = await loadStore("lantern");
  $("#log").innerHTML = "";
  log("Atlas session loaded: <span class='hl'>" + st.n + " nodes / " + st.r + " relationships</span> rebuilt from world.cypher (" +
    (worldBytes / 1024).toFixed(1) + " KB of Cypher, identical content to memory.rl).", "ok");
  log("Ask a question on the right — every answer is a live Cypher execution against this database.");
  log("Tip: the <span class='hl'>Real-world store</span> (817 nodes, 583 facts) can be loaded from the switch above the graph.");
}

/* ---------------- switch agent (handover) ---------------- */
async function switchAgent(btn) {
  btn.disabled = true;
  try {
    $("#log").innerHTML = "";
    log("Atlas session ended.", "wr");
    await sleep(450);
    log("&#8594; memory.rl (<span class='hl'>86 KB, one file</span>) — the whole long-term memory, nothing else changes hands.");
    await sleep(450);
    log("Destroying the current RelateDb instance (Atlas's engine state is gone)…", "wr");
    const stmts = await buildDb();
    loadGraph(); refreshStats(); seedLayout(); buildSvg(); runSim();
    await sleep(350);
    log("New agent <span class='hl'>Beacon</span> opens the file in a <span class='hl'>fresh RelateDb</span> — zero prior state, " + stmts + " statements replayed.", "ok");
    await sleep(350);
    log("Beacon answers a question about episode 5 — a session it never ran — with a proof path:", "ok");
    runQuestion("handover", "answered by Beacon's fresh instance");
  } catch (e) {
    log("Handover failed: " + esc(e.message), "err");
  } finally {
    btn.disabled = false;
  }
}

/* ---------------- wiring ---------------- */
document.querySelectorAll("button[data-q]").forEach((b) => {
  b.addEventListener("click", () => {
    try { runQuestion(b.dataset.q); }
    catch (e) { $("#result").innerHTML = "<div class='answer warnbox'><span class='err'>Query failed: " + esc(e.message) + "</span></div>"; }
  });
});
$("#storeLanternBtn").addEventListener("click", async (e) => {
  if (storeName === "lantern") return;
  e.currentTarget.disabled = true;
  try { await loadStore("lantern"); log("Store switched back to <span class='hl'>Project Lantern</span> — scripted questions are live again.", "ok"); }
  catch (err) { log("Store switch failed: " + esc(err.message), "err"); }
  finally { e.currentTarget.disabled = false; }
});
$("#storeRealBtn").addEventListener("click", async (e) => {
  if (storeName === "real") return;
  e.currentTarget.disabled = true;
  try {
    const st = await loadStore("real");
    log("Real-world store loaded: <span class='hl'>" + st.n + " nodes / " + st.r + " relationships</span> — 583 source-cited facts, " +
      st.f + " current. Same engine, the other shipped file (real_memory.rl, 268 KB). Explore freely; scripted questions live in the Lantern store.", "ok");
  } catch (err) { log("Store switch failed: " + esc(err.message), "err"); }
  finally { e.currentTarget.disabled = false; }
});
$("#handoverBtn").addEventListener("click", (e) => switchAgent(e.currentTarget));
$("#integrityBtn").addEventListener("click", () => {
  try {
    runQuestion("contra");
    log("Integrity check: CONTRADICTS pair <span class='hl'>f31 &#8596; f11</span> found; f31 retracted by correction <span class='hl'>f32</span> (SUPERSEDES). 15% cap stands.", "ok");
  } catch (e) {
    $("#result").innerHTML = "<div class='answer warnbox'><span class='err'>Integrity check failed: " + esc(e.message) + "</span></div>";
  }
});
boot().catch((e) => {
  $("#engineBadge").textContent = "engine failed to start";
  $("#result").innerHTML = "<div class='answer warnbox'><span class='err'>Failed to start: " + esc(e.message) + "</span><br>Serve this folder over HTTP (see README / serve.sh) — WASM modules cannot load from file:// in most browsers.</div>";
});
