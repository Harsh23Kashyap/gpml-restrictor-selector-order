import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface GraphRow { condition: "sparse" | "dense"; seed: number; two_eligible: number; two_discordant: number; two_rate: number; one_eligible: number; one_discordant: number }
interface Walks { trail_first: string[][]; shortest_first: string[][]; shortest_first_trails: number; paper_5_2: string[]; ours_5_2: string[] }
interface Summary { mean_rate: Record<string, number>; graphs: Record<string, number> }
type Site = StudyData & { graphs: GraphRow[]; walks: Walks; summary: Summary; progress_sha256: string; paper: string };

const PREFS = "study-098-prefs";
const SVG = "http://www.w3.org/2000/svg";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends Element = HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

let data: Site;
let current: GraphRow;
let compared: GraphRow;
let playback: Playback | undefined;
let wired = false;

const key = (g: GraphRow) => `${g.condition}:${g.seed}`;
const find = (k: string) => data.graphs.find((g) => key(g) === k);
const label = (g: GraphRow) => `${g.condition === "sparse" ? "Sparse" : "Dense"} graph, seed ${g.seed}`;
const rate = (x: number) => x.toFixed(4);

function walkStrip(path: string[], mark: boolean): HTMLElement {
  const ol = document.createElement("ol");
  ol.className = "walk" + (mark ? " marked" : "");
  const used = new Map<string, number>();
  for (let i = 1; i < path.length; i += 2) used.set(path[i], (used.get(path[i]) ?? 0) + 1);
  const edges = (path.length - 1) / 2;
  const repeated = [...used].filter(([, n]) => n > 1).map(([t]) => t);
  ol.setAttribute("aria-label", `Walk of ${edges} transfers: ${path.join(", ")}${repeated.length ? `; transfer ${repeated.join(", ")} used twice` : ""}`);
  path.forEach((id, i) => {
    const li = document.createElement("li");
    li.setAttribute("aria-hidden", "true");
    if (i % 2 === 0) { li.className = "stop"; li.textContent = id; }
    else { li.className = "link" + ((used.get(id) ?? 0) > 1 ? " twice" : ""); li.textContent = id; }
    ol.append(li);
  });
  return ol;
}

function tally(box: HTMLElement, g: GraphRow): void {
  box.replaceChildren();
  for (let i = 0; i < g.two_eligible; i++) {
    const cell = document.createElement("span");
    cell.className = i < g.two_discordant ? "cell hit" : "cell";
    box.append(cell);
  }
}

function tallyCaption(g: GraphRow): string {
  return `${g.two_discordant} of ${g.two_eligible} eligible two-segment tuples changed answer when the order was swapped (filled cells; cells are counts, not positions).`;
}

function fillClaims(): void {
  const byId = new Map(data.claims.map((c) => [c.id, c]));
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((el) => {
    const c = byId.get(el.dataset.claim!);
    if (c) el.textContent = c.text;
  });
  const list = $("#claims-list");
  list.replaceChildren(...data.claims.map((c) => {
    const li = document.createElement("li");
    const id = document.createElement("span");
    id.className = "mono";
    id.textContent = c.id;
    li.append(id, document.createTextNode(` ${c.text}`));
    return li;
  }));
}

function fillWalks(): void {
  $("#walks-trail").replaceChildren(...data.walks.trail_first.map((p) => walkStrip(p, false)));
  $("#walks-short").replaceChildren(...data.walks.shortest_first.map((p) => walkStrip(p, true)));
  $("#walks-paper52").replaceChildren(walkStrip(data.walks.paper_5_2, false));
  $("#walks-ours52").replaceChildren(walkStrip(data.walks.ours_5_2, true));
}

function savedCase(): GraphRow {
  return data.graphs.filter((g) => g.condition === "dense").reduce((a, b) => (b.two_rate > a.two_rate ? b : a));
}

function fillSaved(): void {
  const g = savedCase();
  $("#saved-name").textContent = label(g);
  tally($("#saved-tally"), g);
  $("#saved-caption").textContent = `${tallyCaption(g)} Single-segment control on this graph: ${g.one_discordant} of ${g.one_eligible}.`;
  $("#open-saved").onclick = () => {
    select(g);
    const bench = $("#bench");
    bench.scrollIntoView({ behavior: reducedMotion.matches ? "auto" : "smooth", block: "start" });
    bench.focus({ preventScroll: true });
  };
}

function seedOptions(sel: HTMLSelectElement, rows: GraphRow[], withCondition: boolean): void {
  sel.replaceChildren(...rows.map((g) => {
    const o = document.createElement("option");
    o.value = key(g);
    o.textContent = `${withCondition ? label(g) : `Seed ${g.seed}`}: ${g.two_discordant} of ${g.two_eligible} changed`;
    return o;
  }));
}

function changedInCondition(): GraphRow[] {
  return data.graphs.filter((g) => g.condition === current.condition && g.two_discordant > 0);
}

function select(g: GraphRow, fromPlayback = false): void {
  const conditionChanged = !current || current.condition !== g.condition;
  current = g;
  document.querySelectorAll<HTMLInputElement>("input[name=condition]").forEach((r) => { r.checked = r.value === g.condition; });
  const seedSel = $<HTMLSelectElement>("#seed");
  if (conditionChanged) {
    seedOptions(seedSel, data.graphs.filter((x) => x.condition === g.condition), false);
    if (!fromPlayback) makePlayback();
  }
  seedSel.value = key(g);
  if (!compared || key(compared) === key(g)) compared = data.graphs.find((x) => x.condition !== g.condition && x.seed === g.seed)!;
  $<HTMLSelectElement>("#compare").value = key(compared);
  renderEvidence();
  renderStrip();
  writePrefs(PREFS, { graph: key(g) });
}

function renderEvidence(): void {
  const g = current;
  $("#ev-title").textContent = label(g);
  tally($("#ev-tally"), g);
  $("#ev-tally-caption").textContent = tallyCaption(g);
  const rows: [string, string][] = [
    ["Two-segment tuples, eligible", String(g.two_eligible)],
    ["Two-segment tuples, answer changed", String(g.two_discordant)],
    ["Rate on this graph", rate(g.two_rate)],
    ["Single-segment control", `${g.one_discordant} of ${g.one_eligible} changed`],
    ["Condition mean rate", rate(data.summary.mean_rate[g.condition])],
    ["Saved row", `results/extension/progress.jsonl, ${g.condition} seed ${g.seed}`],
  ];
  $("#ev-list").replaceChildren(...rows.flatMap(([k, v]) => {
    const dt = document.createElement("dt"); dt.textContent = k;
    const dd = document.createElement("dd"); dd.textContent = v;
    return [dt, dd];
  }));
  const table = $("#cmp-table");
  const head = `<caption class="caption">Selected graph against the compared graph</caption><thead><tr><th scope="col">Graph</th><th scope="col">Eligible</th><th scope="col">Changed</th><th scope="col">Rate</th><th scope="col">Control changed</th></tr></thead>`;
  const line = (x: GraphRow) => `<tr><th scope="row">${label(x)}</th><td>${x.two_eligible}</td><td>${x.two_discordant}</td><td>${rate(x.two_rate)}</td><td>${x.one_discordant} of ${x.one_eligible}</td></tr>`;
  table.innerHTML = `${head}<tbody>${line(g)}${line(compared)}</tbody>`;
}

const compactStrip = matchMedia("(max-width: 640px)");

function renderStrip(): void {
  const compact = compactStrip.matches;
  const width = compact ? 270 : 720;
  const left = compact ? 26 : 70;
  const right = compact ? 28 : 40;
  const rowH = 130, top = 16;
  const max = Math.max(...data.graphs.map((g) => g.two_rate));
  const x = (v: number) => left + (v / max) * (width - left - right);
  const svg = document.createElementNS(SVG, "svg");
  svg.setAttribute("viewBox", `0 0 ${width} ${top + rowH * 2 + 56}`);
  svg.classList.toggle("compact-strip", compact);
  svg.setAttribute("role", "img");
  const sparse = data.summary.mean_rate.sparse, dense = data.summary.mean_rate.dense;
  svg.setAttribute("aria-label", `Dot strip of per-graph rates. Sparse mean ${rate(sparse)}, dense mean ${rate(dense)}. Most graphs in both conditions have rate 0.`);
  const add = (tag: string, attrs: Record<string, string | number>, text?: string) => {
    const el = document.createElementNS(SVG, tag);
    for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, String(v));
    if (text) el.textContent = text;
    svg.append(el);
    return el;
  };
  (["sparse", "dense"] as const).forEach((cond, r) => {
    const base = top + rowH * (r + 1) - 12;
    add("text", { x: 0, y: compact ? base - rowH + 34 : base - 4, class: "axis-label" }, cond === "sparse" ? "Sparse" : "Dense");
    add("line", { x1: left, x2: width - right, y1: base, y2: base, class: "axis" });
    const stacks = new Map<number, number>();
    const rows = data.graphs.filter((g) => g.condition === cond);
    const tallest = Math.max(...[...rows.reduce((m, g) => m.set(g.two_rate, (m.get(g.two_rate) ?? 0) + 1), new Map<number, number>()).values()]);
    const gap = Math.min(5.5, (rowH - 40) / tallest);
    const zeros = rows.filter((g) => g.two_rate === 0).length;
    add("text", { x: compact ? width - 2 : left + 8, y: base - rowH + 34, class: "tick", "text-anchor": compact ? "end" : "start" }, `${zeros} graphs at 0`);
    rows.forEach((g) => {
      const n = stacks.get(g.two_rate) ?? 0;
      stacks.set(g.two_rate, n + 1);
      const cy = base - 4 - n * gap;
      const isSel = key(g) === key(current);
      add("circle", { cx: x(g.two_rate), cy: isSel ? base - 6 : cy, r: isSel ? 6 : 2, class: isSel ? "dot sel" : g.two_discordant ? "dot hit" : "dot" });
    });
    const m = data.summary.mean_rate[cond];
    add("line", { x1: x(m), x2: x(m), y1: base + 2, y2: base - rowH + 54, class: "mean" });
    if (!compact) add("text", { x: x(m) + 4, y: base - rowH + 64, class: "mean-label" }, `mean ${rate(m)}`);
  });
  const axisY = top + rowH * 2 + 10;
  [0, max / 2, max].forEach((v) => add("text", { x: x(v), y: axisY + 14, class: "tick", "text-anchor": "middle" }, rate(v)));
  add("text", { x: compact ? width / 2 : left, y: axisY + 36, class: "tick", "text-anchor": compact ? "middle" : "start" }, "Rate of changed answers per graph");
  $("#strip").replaceChildren(svg);
  const zeros = (c: string) => data.graphs.filter((g) => g.condition === c && g.two_discordant === 0).length;
  const legend: [string, string][] = [["Sparse mean rate", rate(data.summary.mean_rate.sparse)], ["Dense mean rate", rate(data.summary.mean_rate.dense)], ["Graph open on the bench", `${label(current)}, rate ${rate(current.two_rate)}`]];
  $("#strip-legend").replaceChildren(...legend.flatMap(([k, v]) => { const dt = document.createElement("dt"); dt.textContent = k; const dd = document.createElement("dd"); dd.textContent = v; return [dt, dd]; }));
  $("#strip-caption").textContent = `${zeros("sparse")} of ${data.summary.graphs.sparse} sparse graphs and ${zeros("dense")} of ${data.summary.graphs.dense} dense graphs had no changed answer. Outlined: ${label(current)}.`;
}

function makePlayback(): void {
  playback?.pause();
  const list = changedInCondition();
  playback = new Playback(list.length, 900, (i) => select(list[i], true), (s) => { $("#playstate").textContent = s; });
}

function wireBench(): void {
  const all = data.graphs;
  seedOptions($<HTMLSelectElement>("#compare"), all, true);
  document.querySelectorAll<HTMLInputElement>("input[name=condition]").forEach((r) => r.addEventListener("change", () => {
    const row = all.find((g) => g.condition === r.value && g.seed === current.seed)!;
    select(row);
  }));
  $<HTMLSelectElement>("#seed").addEventListener("change", (e) => select(find((e.target as HTMLSelectElement).value)!));
  $<HTMLSelectElement>("#compare").addEventListener("change", (e) => { compared = find((e.target as HTMLSelectElement).value)!; renderEvidence(); });
  const step = (d: number) => {
    const rows = all.filter((g) => g.condition === current.condition);
    const i = rows.findIndex((g) => key(g) === key(current));
    select(rows[(i + d + rows.length) % rows.length]);
  };
  $("#prev").addEventListener("click", () => step(-1));
  $("#next").addEventListener("click", () => step(1));
  $("#play").addEventListener("click", () => playback?.play());
  $("#pause").addEventListener("click", () => playback?.pause());
  $("#reset").addEventListener("click", () => playback?.reset());
  const motion = () => { $("#play").hidden = reducedMotion.matches; };
  compactStrip.addEventListener("change", () => { if (current) renderStrip(); });
  motion();
  reducedMotion.addEventListener("change", motion);
  $("#export").addEventListener("click", () => {
    const pick = (g: GraphRow) => ({ ...g });
    downloadJson(`study-098-${current.condition}-${current.seed}-vs-${compared.condition}-${compared.seed}.json`,
      { progress_sha256: data.progress_sha256, source: "results/extension/progress.jsonl", graphs: [pick(current), pick(compared)] }, data, ["C1", "C2", "C3"]);
  });
}

function render(d: StudyData): void {
  data = d as Site;
  if (!Array.isArray(data.graphs) || !data.walks || !data.summary) throw new Error("unexpected data shape");
  fillClaims();
  fillWalks();
  if (!wired) { wireBench(); wired = true; }
  const prefs = readPrefs<{ graph: string }>(PREFS, { graph: "" });
  const start = (typeof prefs.graph === "string" && find(prefs.graph)) || savedCase();
  select(start);
  fillSaved();
}

const retry = document.querySelector<HTMLButtonElement>("#retry")!;

async function start(retrying = false): Promise<void> {
  if (retrying) retry.setAttribute("aria-disabled", "true");
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  if (!retrying) errorBox.hidden = true;
  try {
    const d = await loadData();
    render(d);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    // A keyboard retry should resume at the study, unless the reader moved focus.
    const focusResults = document.activeElement === retry;
    errorBox.hidden = true;
    if (focusResults) {
      const heading = document.querySelector<HTMLElement>("h1")!;
      heading.tabIndex = -1;
      heading.focus();
    }
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  } finally {
    retry.removeAttribute("aria-disabled");
  }
}

retry.addEventListener("click", () => {
  if (retry.getAttribute("aria-disabled") !== "true") void start(true);
});
void start();
