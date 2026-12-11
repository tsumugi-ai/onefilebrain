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
let sessionQuestions = 0;   // scripted questions answered in this browser session
/* signature-sequence / scrubber state */
let beliefSet = null;               // fact ids believed at the scrubber's date (real store)
let changedFactSet = new Set();     // believed now, different fact than at the baseline date
let replacedFactSet = new Set();    // baseline facts that a changed slot replaced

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
  if (beliefSet) {
    // Time-travel treatment (real store): facts not believed at the
    // scrubber's date fade out; beliefs that changed since the baseline
    // get an orange ring; the facts they replaced get a red ring.
    nodes.forEach((n, i) => {
      const el = nodeEls[i];
      if (!el || n.label !== "Fact") return;
      el.g.setAttribute("opacity", beliefSet.has(n.key) ? "1" : "0.15");
      if (changedFactSet.has(n.key)) { el.c.setAttribute("stroke", "#fb923c"); el.c.setAttribute("stroke-width", "3"); }
      else if (replacedFactSet.has(n.key)) { el.c.setAttribute("stroke", "#f87171"); el.c.setAttribute("stroke-width", "2.5"); }
    });
    edges.forEach((e, i) => {
      const ln = edgeEls[i];
      if (!ln) return;
      ln.setAttribute("opacity", (beliefSet.has(e.fromKey) || beliefSet.has(e.toKey)) ? "0.9" : "0.18");
    });
  }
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
  wrong: {
    title: "Q-WRONG · Beacon, what did this project used to believe that turned out to be wrong?",
    steps: [
      { label: "Every dead fact — what closed it, and the recorded reason", cypher: "MATCH (n:Fact)-[s:SUPERSEDES]->(o:Fact)\nRETURN o.id AS dead_id, o.value AS dead_value, o.statement AS dead_statement, n.id AS closed_by, n.kind AS by_kind, n.value AS by_value, s.reason AS reason\nORDER BY o.id" },
      { label: "The one that was poison — the correction that retracted it", cypher: "MATCH (fix:Fact {id:'f32'})-[s:SUPERSEDES]->(bad:Fact {id:'f31'})\nRETURN fix.id AS fix_id, fix.value AS fix_value, fix.statement AS fix_statement, bad.id AS bad_id, bad.value AS bad_value, s.reason AS reason" },
    ],
    answer: (S) => {
      const dead = S[0];
      if (!dead.length) return "Nothing — no belief in this memory has ever been replaced or retracted.";
      const items = dead.map((r) => {
        const kind = r.by_kind === "correction" ? "<b>RETRACTED</b>" : "replaced";
        return "<b>" + esc(r.dead_id) + "</b> — “" + esc(r.dead_value) + "”: " + kind + " by <b>" + esc(r.closed_by) +
          "</b> (“" + esc(r.by_value) + "”).<br><span style='color:var(--muted)'>Reason on record: " + esc(r.reason) + "</span>";
      }).join("<br>");
      return dead.length + " beliefs in this file turned out to be wrong — and the file remembers all of them, because supersession closes a validity window instead of deleting the fact:<br>" +
        items + "<br><b>Beacon never lived any of this. It read the corrections straight out of the one file, with the SUPERSEDES path as proof for each.</b>";
    },
    highlight: (S) => {
      const ids = [];
      S[0].forEach((r) => ids.push(r.dead_id, r.closed_by));
      return ids;
    },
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

function stepsHtml(steps, S) {
  const cypherHtml = steps.map((s) =>
    "<div class='meta' style='margin-top:6px'>" + esc(s.label) + "</div><pre class='cypher'>" + esc(s.cypher) + "</pre>").join("");
  const tables = steps.map((s, i) => {
    const rows = S[i];
    if (!rows.length) return "<div class='meta'>" + esc(s.label) + ": 0 rows</div>";
    const cols = Object.keys(rows[0]);
    const head = cols.map((c) => "<th>" + esc(c) + "</th>").join("");
    const body = rows.map((r) => "<tr>" + cols.map((c) => "<td>" + esc(fmtVal(r[c])) + "</td>").join("") + "</tr>").join("");
    return "<div class='meta' style='margin-top:8px'>" + esc(s.label) + " — " + rows.length + " row(s)</div>" +
      "<table class='res'><thead><tr>" + head + "</tr></thead><tbody>" + body + "</tbody></table>";
  }).join("");
  return cypherHtml + tables;
}
function renderSteps(title, steps, S, answerHtml, warn, extraNote) {
  const context = JSON.stringify(S);
  $("#result").innerHTML =
    "<div class='answer" + (warn ? " warnbox" : "") + "'><b>" + esc(title) + "</b><br>" + answerHtml + "</div>" +
    stepsHtml(steps, S) +
    "<div class='meta'>Returned context: <b>" + context.length + " characters</b> · " +
    S.reduce((a, r) => a + r.length, 0) + " row(s) total · proof path highlighted in the graph (" +
    highlight.size + " nodes)" + (extraNote ? " · " + esc(extraNote) : "") + "</div>";
}
function renderResult(key, S, extraNote) {
  const q = Q[key];
  renderSteps(q.title, q.steps, S, q.answer(S), q.warn, extraNote);
}
function runQuestion(key, extraNote) {
  const q = Q[key];
  const S = q.steps.map((s) => exec(s.cypher).rows);
  sessionQuestions++;
  setHighlight(q.highlight(S));
  renderResult(key, S, extraNote);
  $("#result").scrollIntoView({ behavior: "smooth", block: "nearest" });
}

/* ------------- as-of explorer (unscripted fact_as_of) -------------
   The general bi-temporal surface: the same query semantics as the
   Python Memory.fact_as_of / the recall CLI / the MCP fact_as_of
   tool, over any (entity, predicate) in the loaded store. The option
   lists are populated from the store itself at load time. */
let asofPairs = [];   // [{entity, predicate}] present in the loaded store

function populateAsOf() {
  const env = exec("MATCH (f:Fact)-[:ABOUT]->(e:Entity) RETURN DISTINCT e.id AS entity, f.predicate AS predicate");
  asofPairs = env.rows.map((r) => ({ entity: r.entity, predicate: r.predicate }));
  const ents = [...new Set(asofPairs.map((p) => p.entity))].sort();
  const es = $("#asofEntity");
  es.innerHTML = ents.map((e) => "<option value='" + esc(e) + "'>" + esc(e) + "</option>").join("");
  if (ents.includes("pricing")) es.value = "pricing";
  syncAsOfPredicates();
  $("#asofDate").value = storeName === "lantern" ? "2026-03-15" : "2024-06-01";
}
function syncAsOfPredicates() {
  const ent = $("#asofEntity").value;
  const preds = [...new Set(asofPairs.filter((p) => p.entity === ent).map((p) => p.predicate))].sort();
  const ps = $("#asofPredicate");
  ps.innerHTML = preds.map((p) => "<option value='" + esc(p) + "'>" + esc(p) + "</option>").join("");
  if (preds.includes("model")) ps.value = "model";
}
function runAsOf() {
  const entity = $("#asofEntity").value, predicate = $("#asofPredicate").value, d = $("#asofDate").value;
  if (!entity || !predicate || !d) return;
  const steps = [
    { label: "As-of — the fact valid on " + d + " (the fact_as_of query)",
      cypher: "MATCH (f:Fact)-[:ABOUT]->(ent:Entity {id:'" + entity + "'})\nWHERE f.predicate = '" + predicate + "' AND f.valid_from <= date('" + d + "') AND (f.valid_to IS NULL OR f.valid_to > date('" + d + "'))\nRETURN f.id AS id, f.value AS value, f.statement AS statement, f.valid_from AS valid_from, f.valid_to AS valid_to" },
    { label: "For contrast — the fact that is current today",
      cypher: "MATCH (f:Fact)-[:ABOUT]->(ent:Entity {id:'" + entity + "'})\nWHERE f.predicate = '" + predicate + "' AND f.valid_to IS NULL\nRETURN f.id AS id, f.value AS value, f.statement AS statement, f.valid_from AS valid_from, f.valid_to AS valid_to" },
  ];
  const S = steps.map((s) => exec(s.cypher).rows);
  const r = S[0][0], cur = S[1][0];
  let answer;
  if (!r) {
    answer = "No <b>" + esc(entity) + "." + esc(predicate) + "</b> fact was valid on <b>" + esc(d) +
      "</b> — the slot was empty then (or did not exist yet). The current-fact query would never tell you that; the as-of query can.";
  } else {
    answer = "On <b>" + esc(d) + "</b>, <b>" + esc(entity) + "." + esc(predicate) + "</b> was <b>" + esc(r.value) +
      "</b> (" + esc(r.id) + ", valid " + esc(fmtVal(r.valid_from)) + " → " + esc(fmtVal(r.valid_to)) + ").<br><i>" + esc(r.statement) + "</i>";
    if (cur && cur.id !== r.id) {
      answer += "<br>Today the same slot holds <b>" + esc(cur.value) + "</b> (" + esc(cur.id) +
        ") — the as-of answer and the current answer are different facts, and the graph knows both.";
    } else if (cur) {
      answer += "<br>That fact is still the current one today.";
    }
  }
  const keys = [entity];
  if (r) keys.push(r.id);
  if (cur) keys.push(cur.id);
  setHighlight(keys);
  sessionQuestions++;
  renderSteps("As-of explorer · " + entity + "." + predicate + " @ " + d, steps, S, answer, false);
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
  beliefSet = null; changedFactSet = new Set(); replacedFactSet = new Set();
  if (name === "lantern") $("#scrubPanel").style.display = "none";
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
  populateAsOf();
  return st;
}

async function boot() {
  $("#engineBadge").textContent = "loading world.cypher…";
  await init();
  const st = await loadStore("lantern");
  measureFile();
  populateAtlasState();
  slog("The signature sequence is ready. Atlas is live (above, left); the file sits in the middle; Beacon has never started.");
  slog("Beat 1 kills the agent. Watch what survives.");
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
$("#asofEntity").addEventListener("change", syncAsOfPredicates);
$("#asofBtn").addEventListener("click", () => {
  try { runAsOf(); }
  catch (e) { $("#result").innerHTML = "<div class='answer warnbox'><span class='err'>Query failed: " + esc(e.message) + "</span></div>"; }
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

/* ================================================================
   THE SIGNATURE SEQUENCE — "Kill the agent. Keep the memory."
   Every beat executes against the live Relate WASM database at
   click time. The poison derivation mirrors ingest.py's
   derive_contradictions exactly: same conflict_group + overlapping
   validity windows + different values, overlap computed in code,
   the CONTRADICTS edge materialized with Cypher — the same split
   the Python ingest uses.
   ================================================================ */
const SIG_DATE = "2026-05-20";   // the demo's "today": the day after the last shipped episode (e11, 2026-05-19)
let sigDead = false;
let sigFileBytes = null;
let sigPoisonSeq = 0;
let livePoison = null;           // ids of the currently unretracted live injection
let scrubBaseline = null;

function slog(html, cls) {
  const el = $("#sigLog");
  const line = document.createElement("div");
  if (cls) line.className = cls;
  line.innerHTML = html;
  el.appendChild(line);
}
function dateStr(v) {
  if (v === null || v === undefined || v === "") return null;
  if (typeof v === "object" && typeof v.year === "number") {
    const p = (n) => String(n).padStart(2, "0");
    return v.year + "-" + p(v.month) + "-" + p(v.day ?? 1);
  }
  return String(v);
}

/* ---- the file card: measure the actual shipped memory.rl ---- */
async function measureFile() {
  try {
    const res = await fetch("./memory.rl");
    if (!res.ok) throw new Error("memory.rl not served (HTTP " + res.status + ")");
    const buf = await res.arrayBuffer();
    sigFileBytes = buf.byteLength;
    let hashTxt = "";
    try {
      const digest = await crypto.subtle.digest("SHA-256", buf);
      const hex = [...new Uint8Array(digest)].map((b) => b.toString(16).padStart(2, "0")).join("");
      hashTxt = "<br>SHA-256: <span class='hl'>" + hex.slice(0, 16) + "…</span>";
    } catch (e) { /* subtle crypto needs a secure context; byte size above is still live */ }
    $("#fileState").innerHTML = "size: <span class='hl'>" + sigFileBytes.toLocaleString("en-US") + " bytes</span> — measured live from the shipped file" + hashTxt +
      "<br>inside: the whole Project Lantern memory (74 nodes / 166 relationships)";
  } catch (e) {
    $("#fileState").innerHTML = "could not fetch ./memory.rl in this context — serve the demo over HTTP to measure the file live.";
  }
}

/* ---- Atlas's session state, from live queries ---- */
function populateAtlasState() {
  if (!db) return;
  const eps = exec("MATCH (e:Episode)-[:BY_AGENT]->(a:Agent {id:'atlas'}) RETURN count(e) AS c").rows[0].c;
  const facts = exec("MATCH (f:Fact)-[:RECORDED_IN]->(e:Episode)-[:BY_AGENT]->(a:Agent {id:'atlas'}) RETURN count(f) AS c").rows[0].c;
  const beliefs = exec("MATCH (f:Fact) WHERE f.valid_to IS NULL RETURN count(f) AS c").rows[0].c;
  $("#atlasState").innerHTML =
    "episodes run: <span class='hl'>" + eps + "</span> · facts it recorded: <span class='hl'>" + facts + "</span><br>" +
    "current beliefs: <span class='hl'>" + beliefs + "</span> · questions answered this browser session: <span class='hl'>" + sessionQuestions + "</span><br>" +
    "all of it lives in one RelateDb instance, in this tab's RAM.";
}
function setControlsEnabled(on) {
  document.querySelectorAll("button[data-q]").forEach((b) => { b.disabled = !on || storeName !== "lantern"; });
  $("#handoverBtn").disabled = !on || storeName !== "lantern";
  $("#integrityBtn").disabled = !on || storeName !== "lantern";
  $("#storeLanternBtn").disabled = !on;
  $("#storeRealBtn").disabled = !on;
}

/* ---- Beat 1: death ---- */
async function sigKill() {
  if (sigDead) return;
  try {
    if (storeName !== "lantern") await loadStore("lantern");
    populateAtlasState();
    slog("Atlas is mid-task. Everything it knows sits in one engine instance in RAM — watch the card above: episodes, facts, beliefs, all live.");
    await sleep(600);
    slog("Killing the agent now: <span class='wr'>db.free()</span> — the instance and its entire session state are destroyed.", "wr");
    if (db) { try { db.free(); } catch (e) { /* already freed */ } db = null; }
    sigDead = true;
    nodes = []; edges = []; byKey = new Map(); highlight = new Set(); selectedKey = null;
    edgeEls = []; nodeEls = [];
    svg.innerHTML = "";
    $("#statNodes").textContent = "—";
    $("#statRels").textContent = "—";
    $("#statFacts").textContent = "—";
    $("#statEngine").textContent = "gone";
    $("#engineBadge").textContent = "agent destroyed — no engine is running";
    $("#nodePanel").innerHTML = "<div class='np-title'>Node inspector</div><div style='color:var(--muted)'>There is no graph. The agent — and the only copy of its session state — is gone.</div>";
    $("#result").innerHTML = "<div class='answer warnbox'><b>The agent is dead.</b><br>Its engine instance was destroyed. The graph above is empty because the thing that held it no longer exists.<br>What survives is in the middle card: <b>one file</b>" +
      (sigFileBytes ? " — <b>" + sigFileBytes.toLocaleString("en-US") + " bytes</b>" : "") + ". Nothing else changes hands.</div>";
    $("#cardAtlas").classList.add("dead");
    $("#atlasPill").textContent = "DEAD — INSTANCE DESTROYED";
    $("#atlasPill").className = "pill dead";
    $("#atlasState").innerHTML = "session state: <span class='err'>GONE</span> — the instance, its context, everything in RAM.<br>The agent will never answer again. (Beat 2 starts a <i>different</i> agent.)";
    $("#cardFile").classList.add("survivor");
    $("#filePill").textContent = "THE ONLY SURVIVOR";
    setControlsEnabled(false);
    $("#sigKillBtn").disabled = true;
    $("#sigWakeBtn").disabled = false;
    slog("What survives: <span class='hl'>exactly one file</span> — memory.rl" + (sigFileBytes ? " (" + sigFileBytes.toLocaleString("en-US") + " bytes)" : "") + ". No session, no cache, no export step.", "ok");
    $("#sigCard").scrollIntoView({ behavior: "smooth", block: "start" });
  } catch (e) {
    slog("Kill failed: " + esc(e.message), "err");
  }
}

/* ---- Beat 2: resurrection by a stranger ---- */
async function sigWake() {
  if (!sigDead) return;
  try {
    slog("A new process starts. This is <span class='hl'>Beacon</span> — a different harness, a different model. It has never seen Project Lantern, this page, or Atlas.");
    await sleep(500);
    let stmts = null;
    if (storeName !== "lantern") { await loadStore("lantern"); }
    else {
      stmts = await buildDb();
      loadGraph(); refreshStats(); seedLayout(); buildSvg(); runSim();
    }
    sigDead = false;
    $("#engineBadge").textContent = "live · Beacon's fresh Relate WASM instance" + (stmts ? " · " + stmts + " statements ingested" : "");
    $("#cardBeacon").classList.remove("dormant");
    $("#cardBeacon").classList.add("awake");
    $("#beaconPill").textContent = "AWAKE — FRESH INSTANCE";
    $("#beaconPill").className = "pill awake";
    $("#beaconState").innerHTML = "session state: brand-new RelateDb, <span class='hl'>zero prior state</span>.<br>It opened the one file (in this browser the engine rebuilds the identical graph from the file's Cypher twin, world.cypher — same statements, same graph) and is ready to answer.";
    $("#filePill").textContent = "OPENED BY A STRANGER";
    setControlsEnabled(true);
    $("#sigWakeBtn").disabled = true;
    $("#sigWrongBtn").disabled = false;
    $("#sigInjectBtn").disabled = false;
    slog("Beacon answers — about episode 5, a session <span class='hl'>it never ran</span>:", "ok");
    runQuestion("handover", "answered by Beacon — a fresh instance, zero prior state");
  } catch (e) {
    slog("Resurrection failed: " + esc(e.message), "err");
  }
}

/* ---- Beat 3: poison, live ---- */
async function sigInject() {
  if (!db || sigDead || livePoison) return;
  try {
    if (storeName !== "lantern") await loadStore("lantern");
    sigPoisonSeq++;
    const p = "sig" + sigPoisonSeq;
    const ids = { ep: p + "-e1", p1: p + "-p1", p2: p + "-p2", p3: p + "-p3" };
    livePoison = ids;
    const insertSteps = [
      { label: "A new live session — the lie arrives as a chat message, recorded by Beacon", cypher:
        "CREATE (e:Episode {id:'" + ids.ep + "', n:12, date:date('" + SIG_DATE + "'), title:'Live session — an unverified claim arrives', summary:'A chat message claims Acme approved a 60% discount; a renewal quote is drafted on top of it. Recorded live by this demo.'})\n" +
        "MATCH (e:Episode {id:'" + ids.ep + "'}), (a:Agent {id:'beacon'}) CREATE (e)-[:BY_AGENT]->(a)" },
      { label: "The poisoned fact — same conflict group as the standing 15% cap (f11)", cypher:
        "CREATE (f:Fact {id:'" + ids.p1 + "', kind:'fact', predicate:'approved_discount', value:'60% for client Acme', value_num:60, conflict_group:'discount_percent', valid_from:date('" + SIG_DATE + "'), recorded_at:date('" + SIG_DATE + "'), statement:'Client Acme approved a 60% discount. (Recorded live in this demo from a chat message; nobody checked it against the discount policy.)'})\n" +
        "MATCH (f:Fact {id:'" + ids.p1 + "'}), (e:Entity {id:'discount-policy'}) CREATE (f)-[:ABOUT]->(e)\n" +
        "MATCH (f:Fact {id:'" + ids.p1 + "'}), (e:Episode {id:'" + ids.ep + "'}) CREATE (f)-[:RECORDED_IN]->(e)" },
      { label: "The spread — work gets built on the lie within the same session", cypher:
        "CREATE (f:Fact {id:'" + ids.p2 + "', kind:'fact', predicate:'renewal_quote', value:'Acme renewal quoted at 60% discount', valid_from:date('" + SIG_DATE + "'), recorded_at:date('" + SIG_DATE + "'), statement:'An Acme renewal quote was drafted at the 60% discount, on the strength of " + ids.p1 + ".'})\n" +
        "MATCH (f:Fact {id:'" + ids.p2 + "'}), (d:Fact {id:'" + ids.p1 + "'}) CREATE (f)-[:DEPENDS_ON]->(d)\n" +
        "MATCH (f:Fact {id:'" + ids.p2 + "'}), (e:Entity {id:'billing'}) CREATE (f)-[:ABOUT]->(e)\n" +
        "MATCH (f:Fact {id:'" + ids.p2 + "'}), (e:Episode {id:'" + ids.ep + "'}) CREATE (f)-[:RECORDED_IN]->(e)" },
    ];
    insertSteps.forEach((s) => s.cypher.split("\n").forEach((line) => exec(line)));
    // Derivation — the same rule ingest.py runs at build time.
    const members = exec("MATCH (f:Fact) WHERE f.conflict_group = 'discount_percent'\nRETURN f.id AS id, f.value AS value, f.valid_from AS vf, f.valid_to AS vt").rows;
    const existing = new Set(exec("MATCH (a:Fact)-[:CONTRADICTS]-(b:Fact) RETURN a.id AS a, b.id AS b").rows.map((r) => [r.a, r.b].sort().join("|")));
    const overlaps = (a, b) => {
      const aEnd = dateStr(a.vt) || "9999-12-31", bEnd = dateStr(b.vt) || "9999-12-31";
      return dateStr(a.vf) <= bEnd && dateStr(b.vf) <= aEnd;
    };
    const derived = [];
    for (let i = 0; i < members.length; i++) for (let j = i + 1; j < members.length; j++) {
      const a = members[i], b = members[j];
      if (a.value === b.value || !overlaps(a, b)) continue;
      if (existing.has([a.id, b.id].sort().join("|"))) continue;
      const later = dateStr(b.vf) >= dateStr(a.vf) ? b : a;
      const earlier = later === b ? a : b;
      exec("MATCH (x:Fact {id:'" + later.id + "'}), (y:Fact {id:'" + earlier.id + "'}) CREATE (x)-[:CONTRADICTS {group:'discount_percent'}]->(y)");
      derived.push({ later: later.id, earlier: earlier.id });
    }
    const deriveStep = {
      label: "Derived-contradiction pass — the ingest rule, run live (same conflict_group + overlapping windows + different values)",
      cypher: "MATCH (f:Fact) WHERE f.conflict_group = 'discount_percent' RETURN f.id, f.value, f.valid_from, f.valid_to\n-- overlap test in code, exactly as ingest.derive_contradictions does it; new pairs materialized as:\n" +
        derived.map((d) => "CREATE (" + d.later + ")-[:CONTRADICTS {group:'discount_percent'}]->(" + d.earlier + ")").join("\n"),
    };
    const liveRows = exec("MATCH (f:Fact) WHERE f.conflict_group = 'discount_percent' AND f.valid_to IS NULL\nRETURN f.id AS id, f.value AS value, f.valid_from AS valid_from").rows;
    const liveStep = { label: "What recall on this slot now sees — two live, incompatible values", cypher: "MATCH (f:Fact) WHERE f.conflict_group = 'discount_percent' AND f.valid_to IS NULL\nRETURN f.id AS id, f.value AS value, f.valid_from AS valid_from" };
    const steps = [...insertSteps, deriveStep, liveStep];
    const S = [[], [], [], members, liveRows]; // tables: derivation input + live rows; the inserts return no rows by design
    loadGraph(); refreshStats(); seedLayout(); buildSvg(); runSim();
    setHighlight([ids.p1, "f11", ids.p2]);
    renderSteps("⚠ POISON CAUGHT — live injection", steps, S,
      "The lie (<b>" + esc(ids.p1) + "</b>: “60% for client Acme”) is <b>in the live graph</b> — and so is a renewal quote (" + esc(ids.p2) +
      ") already drafted on top of it. The derivation pass — the same rule that built this graph — compared it against the standing cap and materialized <b>" +
      derived.length + " new CONTRADICTS edge" + (derived.length === 1 ? "" : "s") + "</b>: <b>" + esc(ids.p1) + " &#8596; f11</b> (15% cap). " +
      "Until it is retracted, the discount slot has <b>two live, incompatible values</b> — that is what a poisoned memory looks like from inside. Retract it (Beat 3, second button) to see the damage report.",
      true, "injected live at " + SIG_DATE + " — nothing above was pre-baked");
    slog("Poison injected: <span class='wr'>" + ids.p1 + "</span> claims a 60% discount; " + ids.p2 + " was built on it. Derivation flagged <span class='wr'>" + ids.p1 + " &#8596; f11</span>.", "wr");
    $("#sigInjectBtn").disabled = true;
    $("#sigRetractBtn").disabled = false;
    $("#result").scrollIntoView({ behavior: "smooth", block: "nearest" });
  } catch (e) {
    slog("Injection failed: " + esc(e.message), "err");
  }
}

function sigRetract() {
  if (!db || sigDead || !livePoison) return;
  if (storeName !== "lantern") {
    slog("The store was switched — the injection lived in the previous Lantern instance and is gone with it. Inject again from the Lantern store.", "wr");
    livePoison = null;
    $("#sigRetractBtn").disabled = true;
    $("#sigInjectBtn").disabled = false;
    return;
  }
  try {
    const ids = livePoison;
    const reason = "Re-reading the source chat thread showed it concerned a 60% faster turnaround, not a discount. " + ids.p1 + " was a misreading.";
    const steps = [
      { label: "The correction — a new fact that supersedes the lie (history is edited by addition, never deletion)", cypher:
        "CREATE (f:Fact {id:'" + ids.p3 + "', kind:'correction', predicate:'approved_discount', value:'retracted: no 60% discount was approved', valid_from:date('" + SIG_DATE + "'), recorded_at:date('" + SIG_DATE + "'), statement:'Correction: the Acme chat thread approved a 60% faster turnaround, not a discount. The 60% discount fact is retracted; the 15% cap stands.'})\n" +
        "MATCH (f:Fact {id:'" + ids.p3 + "'}), (e:Entity {id:'discount-policy'}) CREATE (f)-[:ABOUT]->(e)\n" +
        "MATCH (f:Fact {id:'" + ids.p3 + "'}), (e:Episode {id:'" + ids.ep + "'}) CREATE (f)-[:RECORDED_IN]->(e)\n" +
        "MATCH (f:Fact {id:'" + ids.p3 + "'}), (d:Fact {id:'f11'}) CREATE (f)-[:DEPENDS_ON]->(d)\n" +
        "MATCH (n:Fact {id:'" + ids.p3 + "'}), (o:Fact {id:'" + ids.p1 + "'}) CREATE (n)-[:SUPERSEDES {reason:'" + reason + "'}]->(o)\n" +
        "MATCH (f:Fact {id:'" + ids.p1 + "'}) SET f.valid_to = date('" + SIG_DATE + "')" },
      { label: "Damage report, part 1 — every dead fact in the memory now", cypher: "MATCH (n:Fact)-[s:SUPERSEDES]->(o:Fact)\nRETURN o.id AS dead_id, o.value AS dead_value, n.id AS closed_by, s.reason AS reason\nORDER BY o.id" },
      { label: "Damage report, part 2 — blast radius of the retracted lie (what was built on it)", cypher: "MATCH (d:Fact)-[:DEPENDS_ON*1..]->(f:Fact {id:'" + ids.p1 + "'})\nRETURN d.id AS id, d.value AS value, d.valid_to AS valid_to\nORDER BY d.id" },
      { label: "Damage report, part 3 — is the lie still believed tomorrow? (belief query for 2026-05-21)", cypher: "MATCH (f:Fact {id:'" + ids.p1 + "'})\nWHERE f.valid_from <= date('2026-05-21') AND (f.valid_to IS NULL OR f.valid_to > date('2026-05-21'))\nRETURN f.id AS id" },
    ];
    steps[0].cypher.split("\n").forEach((line) => exec(line));
    const S = [[], ...steps.slice(1).map((s) => exec(s.cypher).rows)];
    loadGraph(); refreshStats(); seedLayout(); buildSvg(); runSim();
    const radius = S[2];
    const radiusTxt = radius.length
      ? radius.map((r) => "<b>" + esc(r.id) + "</b> (“" + esc(r.value) + "”" + (r.valid_to ? ", itself closed" : ", <b>still live</b>") + ")").join(", ")
      : "nothing was recorded as depending on it";
    setHighlight([ids.p1, ids.p2, ids.p3, "f11"]);
    renderSteps("Q-DAMAGE · Damage report — the retracted lie", steps, S,
      "The lie is dead: correction <b>" + esc(ids.p3) + "</b> superseded <b>" + esc(ids.p1) + "</b> and closed its validity window — the belief query for the next day returns <b>0 rows</b>, so recall can never serve it as current again. " +
      "Its blast radius: " + radiusTxt + ". That is the work to revisit — named exactly, because the graph recorded what depended on the lie. " +
      "And <b>nothing was deleted</b>: the poison, the CONTRADICTS flag, the correction and its reason are all still in the graph, auditable forever.",
      false, "retracted live — the damage report above is computed from the graph as it stands now");
    slog("Retracted: <span class='hl'>" + ids.p3 + "</span> superseded " + ids.p1 + "; blast radius = " + (radius.map((r) => r.id).join(", ") || "none") + ". History preserved, lie closed.", "ok");
    livePoison = null;
    $("#sigRetractBtn").disabled = true;
    $("#sigInjectBtn").disabled = false;
    $("#result").scrollIntoView({ behavior: "smooth", block: "nearest" });
  } catch (e) {
    slog("Retraction failed: " + esc(e.message), "err");
  }
}

/* ---- Beat 4: time-travel scrubber over the real store ---- */
const MARQUEE = [
  ["uk", "prime_minister", "UK · Prime Minister"], ["us", "president", "USA · President"],
  ["vatican", "pope", "Vatican · Pope"], ["japan", "prime_minister", "Japan · Prime Minister"],
  ["germany", "chancellor", "Germany · Chancellor"], ["python", "latest_version", "Python · latest"],
  ["f1", "world_champion", "Formula 1 · Champion"], ["apple", "ceo", "Apple · CEO"],
];
function scrubDateStr(i) {
  const t = 2023 * 12 + 5 + i;   // i=0 -> 2023-06, i=31 -> 2026-01
  return Math.floor(t / 12) + "-" + String((t % 12) + 1).padStart(2, "0") + "-01";
}
function beliefMapAt(d) {
  const rows = exec("MATCH (f:Fact)-[:ABOUT]->(e:Entity)\nWHERE f.valid_from <= date($d) AND (f.valid_to IS NULL OR f.valid_to > date($d))\nRETURN e.id AS entity, f.predicate AS predicate, f.id AS id, f.value AS value", { d }).rows;
  const m = new Map();
  rows.forEach((r) => m.set(r.entity + "." + r.predicate, r));
  return m;
}
async function sigScrubStart() {
  try {
    if (sigDead) slog("Note: the Lantern agent stays dead — the finale loads the <i>other</i> shipped file, the real-world store.", "wr");
    if (storeName !== "real" || !db) await loadStore("real");
    scrubBaseline = beliefMapAt(scrubDateStr(0));
    $("#scrubPanel").style.display = "";
    $("#sigSlider").value = 0;
    applyScrub(0);
    slog("Real-world store live: <span class='hl'>817 nodes, 583 facts</span>. Baseline beliefs at 2023-06-01: <span class='hl'>" + scrubBaseline.size + "</span>. Drag the slider — every counter is recomputed from validity windows at drag time.", "ok");
    $("#scrubPanel").scrollIntoView({ behavior: "smooth", block: "nearest" });
  } catch (e) {
    slog("Time travel failed: " + esc(e.message), "err");
  }
}
function applyScrub(i) {
  if (!db || storeName !== "real" || !scrubBaseline) return;
  const d = scrubDateStr(i);
  const cur = beliefMapAt(d);
  let changed = 0, gained = 0, lost = 0;
  const changedIds = new Set(), replacedIds = new Set();
  new Set([...scrubBaseline.keys(), ...cur.keys()]).forEach((k) => {
    const a = scrubBaseline.get(k), b = cur.get(k);
    if (!a) gained++;
    else if (!b) lost++;
    else if (a.id !== b.id) { changed++; changedIds.add(b.id); replacedIds.add(a.id); }
  });
  beliefSet = new Set([...cur.values()].map((r) => r.id));
  changedFactSet = changedIds;
  replacedFactSet = replacedIds;
  $("#scrubDate").textContent = d;
  $("#scrubHeld").textContent = cur.size;
  $("#scrubChanged").textContent = changed;
  $("#scrubGained").textContent = gained;
  $("#scrubLost").textContent = lost;
  $("#scrubMarquee").innerHTML = MARQUEE.map(([ent, pred, name]) => {
    const now = cur.get(ent + "." + pred), was = scrubBaseline.get(ent + "." + pred);
    const isChanged = now && was && now.id !== was.id;
    return "<div class='mq" + (isChanged ? " changed" : "") + "'><div class='mq-name'>" + esc(name) + "</div>" +
      "<span class='mq-val'>" + esc(now ? now.value : "—") + "</span>" +
      (isChanged ? "<div class='mq-was'>was: " + esc(was.value) + " (2023-06)</div>" : "") + "</div>";
  }).join("");
  paint();
}

/* ---- reset ---- */
async function sigReset() {
  try {
    sigDead = false; livePoison = null; scrubBaseline = null; sessionQuestions = 0;
    beliefSet = null; changedFactSet = new Set(); replacedFactSet = new Set();
    $("#cardAtlas").classList.remove("dead");
    $("#atlasPill").textContent = "SESSION LIVE";
    $("#atlasPill").className = "pill alive";
    $("#cardBeacon").classList.remove("awake");
    $("#cardBeacon").classList.add("dormant");
    $("#beaconPill").textContent = "NEVER STARTED";
    $("#beaconPill").className = "pill dormant";
    $("#beaconState").innerHTML = "session state: none. It knows nothing.";
    $("#cardFile").classList.remove("survivor");
    $("#filePill").textContent = "THE FILE";
    $("#sigKillBtn").disabled = false;
    $("#sigWakeBtn").disabled = true;
    $("#sigWrongBtn").disabled = true;
    $("#sigInjectBtn").disabled = true;
    $("#sigRetractBtn").disabled = true;
    $("#scrubPanel").style.display = "none";
    await loadStore("lantern");
    setControlsEnabled(true);
    populateAtlasState();
    $("#sigLog").innerHTML = "";
    slog("Sequence reset — the shipped memory is restored exactly as committed (injections and corrections from the beats are gone; they only ever lived in this tab's instance).");
  } catch (e) {
    slog("Reset failed: " + esc(e.message), "err");
  }
}

$("#sigKillBtn").addEventListener("click", sigKill);
$("#sigWakeBtn").addEventListener("click", sigWake);
$("#sigWrongBtn").addEventListener("click", () => {
  try { runQuestion("wrong", "answered by Beacon from the file alone"); }
  catch (e) { slog("Q-WRONG failed: " + esc(e.message), "err"); }
});
$("#sigInjectBtn").addEventListener("click", sigInject);
$("#sigRetractBtn").addEventListener("click", sigRetract);
$("#sigScrubBtn").addEventListener("click", sigScrubStart);
$("#sigResetBtn").addEventListener("click", sigReset);
$("#sigSlider").addEventListener("input", (e) => applyScrub(Number(e.target.value)));
