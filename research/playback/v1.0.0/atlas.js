import { Color, Vector3 } from "three";
import { scene, rotation } from "./scene.js";
import {
  createElement,
  Layers,
  BookOpen,
  Download,
  Palette,
  ScanLine,
  Box,
  RotateCcw,
  StepBack,
  StepForward,
  Play,
  Pause,
  Activity,
  ChartSpline,
  Crosshair,
} from "lucide";
const $ = (id) => document.getElementById(id),
  html = (id, val) => ($(id).innerHTML = val);
const icons = {
  layers: Layers,
  book: BookOpen,
  download: Download,
  palette: Palette,
  lines: ScanLine,
  box: Box,
  reset: RotateCcw,
  prev: StepBack,
  next: StepForward,
  play: Play,
  activity: Activity,
  chart: ChartSpline,
};
document
  .querySelectorAll("[data-i]")
  .forEach((el) => el.replaceWith(createElement(icons[el.dataset.i])));
const data = JSON.parse($("archive").textContent),
  read = async (key) => {
    const bytes = Uint8Array.from(atob(data[key]), (c) => c.charCodeAt(0));
    return new Response(
      new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip")),
    ).json();
  };
const colors = [
  "#55d9ef",
  "#ffbb68",
  "#bc9bff",
  "#75ebac",
  "#ff8392",
  "#d7dce1",
];
const fmt = (x, d = 2) =>
    x == null || !Number.isFinite(x) ? "—" : x.toFixed(d),
  pct = (x) => (x == null ? "—" : fmt(100 * x, 1) + "%"),
  sign = (x, d = 3) => (x == null ? "—" : (x > 0 ? "+" : "") + fmt(x, d));
const dot = (j) => '<i class="dot" style="--c:' + colors[j] + '"></i>';
const table = (head, rows) =>
  "<table><thead><tr>" +
  head.map((x) => "<th>" + x + "</th>").join("") +
  "</tr></thead><tbody>" +
  rows
    .map(
      (r) =>
        "<tr>" + r.map((x) => "<td>" + (x ?? "—") + "</td>").join("") + "</tr>",
    )
    .join("") +
  "</tbody></table>";
const opt = (key, label) =>
  '<option value="' + key + '">' + label + "</option>";
const labels = {
  wait: "Passive",
  joint: "Full-state",
  encoder: "Encoder",
  axial: "Sampled axial",
  shift: "Translation",
  spin: "Rotation",
  pivot: "Pivot",
  reverse: "Reverse",
  latch: "Ideal latch",
};
const stages = [
  "Start",
  "Soak",
  "Chemical loss",
  "Instant latch",
  "Return",
  "Recovery",
  "Pull",
  "Rupture",
  "Released",
  "Censored",
  "Tick",
  "Pre-move",
  "Post-move",
  "Held",
  "Enzyme off",
  "",
  "",
  "",
  "",
  "",
  "Ideal offset",
  "Soak",
  "Chemical loss",
  "Fixed strain",
  "Pre-loss",
  "Guided",
  "Guided",
  "FE hold",
  "FE loss",
  "FE advance",
];
const thirds = ["Cervical", "Middle", "Apical"];
const catalog = [];
function entry(group, key, title, kind, ids, sub) {
  catalog.push({ group, key, title, kind, ids, sub });
}
const main = "9E · Feasible motion",
  tie = "9F · Mechanism comparison",
  legacy = "9B / 9C · Ideal axial guide",
  ideal = "9D · Hypothetical comparisons",
  brief = "8 / 9 / 9C · Guided advance",
  assay = "3 / 7 · Assays";
for (const [k, t, sub] of [
  ["ref96100", "Reference motion", "Protective law"],
  ["ref96200", "Reserved comparison", "Protective law"],
  [
    "fast96100",
    "Rapid passive relaxation",
    "Protective law · 0.5 h strain half-life",
  ],
  [
    "soft96100",
    "Stiffness only",
    "Protection · no strength loss or chemical disconnection",
  ],
  ["flat96100", "Strain independence", "Flat law"],
  ["accel96100", "Accelerated cleavage", "Acceleration law"],
  [
    "ref96217",
    "Peak increase",
    "Outcome-selected maximum increase · protection",
  ],
  [
    "ref96113",
    "Peak decrease",
    "Outcome-selected maximum decrease · protection",
  ],
])
  entry(main, k, t, "motion", null, sub);
for (const [k, t, ids] of [
  ["directions", "Translation and rotation", [0, 10, 11]],
  ["pivot", "Rotation centers", [0, 11, 12]],
  ["reverse", "Reversed timing", [0, 1, 13]],
  ["axial", "Sampled recentering", [0, 9]],
])
  entry(main, k, t, "motion", ids, "Protective law");
for (const seed of [96100, 96200]) {
  for (const [i, pol] of ["wait", "joint", "encoder"].entries())
    entry(
      tie,
      "tie" + seed + pol,
      "Protection vs. access · " + pol,
      "tie",
      [i],
      "Equal cuts and forces · compare active hours",
    );
  for (const [i, pol] of ["joint", "encoder"].entries())
    for (const law of ["ref", "access"]) {
      entry(
        main,
        law + seed + "v" + i,
        "Vehicle · " + pol + " · " + law,
        "vehicle",
        [3, 5 + i * 2, 6 + i * 2],
        "A passive · D policy · E replays C",
      );
      if (!i)
        entry(
          main,
          law + seed + "f",
          "Passive controls · " + law,
          "vehicle",
          [3, 0, 4],
          "A vehicle · B enzyme · F vehicle replays B",
        );
    }
}
entry(tie, "laws", "Assumed response curves", "static");
entry(ideal, "start", "Different starting strains", "static");
for (const law of ["protect", "access", "flat", "accelerate"])
  entry(
    ideal,
    "ideal" + law,
    "Ideal relief · " + law,
    "ideal",
    null,
    "Common 2% start · hypothetical offset removal · no motor trajectory",
  );
for (const [s, t] of [
  [93000, "Original 9B controller"],
  [94000, "No action"],
  [94089, "Threshold event"],
  [94002, "Complete early loss"],
])
  entry(
    legacy,
    "guide" + s,
    t,
    "guide",
    null,
    "Protective law · instantaneous 9B guide · " +
      (s === 94002 ? "mixed challenge" : "2% start"),
  );
entry(brief, "signs", "Task 9 · Paired peak differences", "static");
entry(
  brief,
  "spatial",
  "3D finite elements · 92002",
  "fe",
  null,
  "Task 9 · protection · loss of patch 47 at 5.8 s · 6 s call",
);
entry(
  brief,
  "motor",
  "Four guided arms · 31000",
  "region",
  null,
  "Task 8 · protective law · aligned survivor thirds · prescribed losses",
);
for (let j = 0; j < 3; j++)
  entry(
    brief,
    "brief" + (90 + j),
    "Guided case " + (90 + j),
    "trace",
    null,
    "9C · " +
      ["protection", "flat", "acceleration"][j] +
      " · reduced model · 94000",
  );
for (let j = 0; j < 2; j++)
  entry(
    brief,
    "rivals" + j,
    "Short rivals · " + ["advance", "retreat"][j],
    "trace",
    null,
    "9C · 94000 · separate short reference · whole-cut fractions",
  );
entry(
  assay,
  "hold",
  "3D fixed hold",
  "fe",
  null,
  "Task 7 · protective law · displacement held at 0.024 mm · deterministic",
);
entry(
  assay,
  "fixed",
  "Fixed-strain assay",
  "trace",
  null,
  "Task 7 · deterministic · 4% strain · matched exposure",
);
for (const key of ["camp4_9p4", "adhi2b_15"])
  entry(
    assay,
    key,
    key === "camp4_9p4" ? "Camp · 9.4 pN" : "Adhikari · 15 pN",
    "static",
  );
html(
  "cases",
  [main, tie, ideal, legacy, brief, assay]
    .map(
      (g) =>
        '<optgroup label="' +
        g +
        '">' +
        catalog
          .filter((c) => c.group === g)
          .map((c) =>
            opt(
              c.key,
              c.title +
                (c.key.match(/96\d{3}/)?.[0]
                  ? "  ·  " + c.key.match(/96\d{3}/)[0]
                  : ""),
            ),
          )
          .join("") +
        "</optgroup>",
    )
    .join(""),
);
let an,
  surface,
  view,
  laws,
  arms,
  cfg,
  is3,
  fe,
  guide,
  move,
  period,
  frames,
  site,
  states,
  events,
  playing = false,
  timer,
  clock,
  at = 0,
  revision = 0,
  raw;
const degree = (id) => $(id).getAttribute("aria-pressed") === "true";
function pick(i) {
  site = Math.max(0, Math.min(an.sites.length - 1, i));
  show(at);
}
function getSite() {
  return an.sites.findIndex((s) => s[8] === 18 && s[1] < -1);
}
async function load() {
  stop();
  document.body.dataset.case = "";
  const token = ++revision;
  const choice = catalog.find((c) => c.key === $("cases").value),
    { kind, ids, key } = choice;
  const seed = key.match(/96\d{3}/)?.[0] || "96100";
  const from =
    kind === "tie"
      ? "ref" + seed
      : kind === "vehicle"
        ? key.slice(0, key.indexOf(seed) + 5)
        : data[key]
          ? key
          : "ref96100";
  const src = await read(from);
  let active = ids
    ? ids.map((i) => src.arms[i])
    : kind === "motion"
      ? src.arms.slice(0, 3)
      : src.arms;
  if (kind === "tie") active.push((await read("access" + seed)).arms[ids[0]]);
  if (token !== revision) return;
  cfg = choice;
  raw = src;
  arms = active;
  fe = kind === "fe";
  guide = kind === "guide";
  move = ["motion", "vehicle", "tie"].includes(kind);
  is3 = move || fe || guide;
  site = getSite();
  view?.reset();
  $("section").value = -3.6;
  $("volume").className = is3 ? "" : "sheet";
  $("tools").hidden = !is3;
  $("transport").hidden = $("details").hidden = kind === "static";
  $("fibers").hidden = fe;
  html("title", cfg.title);
  html(
    "subtitle",
    cfg.group +
      (move
        ? " &nbsp; / &nbsp; " +
          from.replace(seed, "/base/" + seed) +
          " · 2% starting offset"
        : "") +
      (cfg.sub ? " &nbsp; / &nbsp; " + cfg.sub : ""),
  );
  html(
    "note",
    "<b>9F evidence limit</b> &nbsp; The native PDL strain law remains unresolved. Simulated relief alone cannot establish a lower pull peak. " +
      (kind === "tie"
        ? "The same effective hazard can come from intrinsic protection or lower local enzyme activity."
        : "See Evidence &amp; keys for transfer assumptions and sampling limits."),
  );
  if (kind === "static") {
    sheet();
    document.body.dataset.case = key;
    return;
  }
  for (const [j, a] of arms.entries()) {
    a.name =
      kind === "tie"
        ? ["Protection", "Access only"][j]
        : kind === "vehicle"
          ? [
              "Passive vehicle",
              a.letter === "B" ? "Passive enzyme" : "Policy vehicle",
              "Replay vehicle",
            ][j]
          : labels[a.pol] || a.pol;
    let lastTime = -1,
      side = -1;
    for (const f of a.frames) {
      side = f[0] === lastTime ? side + 1 : 0;
      lastTime = f[0];
      f.occ = side;
    }
    a.short = a.letter ? a.letter + " · " + a.name : a.name;
    a.end = a.frames.findLast((f) => !pull(f));
    let lost = [];
    for (const f of a.frames) {
      if (f[3] === 7) lost = lost.concat(f[4]);
      f.lost = lost;
    }
  }
  if (is3) {
    html(
      "panes",
      arms
        .map(
          (a, j) =>
            '<div class="pane" style="--c:' +
            colors[j] +
            '"><div class="name">' +
            dot(j) +
            a.name +
            (a.letter ? '<span class="tag">Arm ' + a.letter + "</span>" : "") +
            '</div><div class="stats" id="s' +
            j +
            '"></div><div class="foot" id="foot' +
            j +
            '"></div><canvas class="axes" width="120" height="120"></canvas></div>',
        )
        .join(""),
    );
    $("grid").style.backgroundImage =
      arms
        .map(
          (_, i) =>
            "radial-gradient(ellipse " +
            50 / arms.length +
            "% 78% at " +
            ((i + 0.58) * 100) / arms.length +
            "% 51%, #203346 0%, transparent 86%)",
        )
        .join(",") + ",radial-gradient(#89b6e41a .9px,transparent 1px)";
    $("grid").style.backgroundSize =
      arms.map(() => "100% 100%").join(",") + ",20px 20px";
  }
  setup(false);
  document.body.dataset.case = key;
}
function pull(f) {
  return f[3] >= 4 && f[3] <= 9;
}
function setup(isPull) {
  stop();
  const can = arms.some((a) => a.frames.some(pull));
  period = can && isPull;
  html(
    "stage",
    can
      ? ["Conditioning", "Final pull"]
          .map(
            (s, i) =>
              '<button class="' +
              (!!i === period ? "active" : "") +
              '">' +
              s +
              "</button>",
          )
          .join("")
      : "",
  );
  [...$("stage").children].forEach((b, i) => (b.onclick = () => setup(!!i)));
  const union = new Map();
  for (const a of arms) {
    a.samples = a.frames.filter((f) => pull(f) === period);
    let t = -1,
      k = 0;
    for (const f of a.samples) {
      k = t === f[0] ? k + 1 : 0;
      t = f[0];
      f.occ = k;
      union.set(t + "_" + k, [t, k]);
    }
  }
  frames = [...union.values()].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  events = [];
  function mark(idx, label, color = "#f6b26c") {
    if (idx >= 0) events.push({ idx, label, color });
  }
  for (const [j, a] of arms.entries()) {
    let k = -1;
    a.index = frames.map(([t, i], index) => {
      let f = a.samples[k + 1];
      if (f && f[0] === t && f.occ === i) {
        k++;
        const stage = f[3],
          prev = a.samples[k - 1],
          name = a.name + " · ";
        if (stage === 7) mark(index, name + "rupture " + f[4]);
        if ([8, 9].includes(stage)) mark(index, name + stages[stage]);
        if (stage === 2 || stage === 22 || stage === 28)
          mark(index, name + stages[stage]);
        if (stage === 3) mark(index, name + "latch");
        if (
          period &&
          stage !== prev?.[3] &&
          [4, 5, 6].includes(stage) &&
          !j &&
          prev?.[3] !== 7
        )
          mark(index, stages[stage], colors[0]);
        if (period && Math.abs(f[2] - a.peak) < 1e-8 && stage === 6)
          mark(index, name + "peak", colors[j]);
        if (
          !period &&
          [10, 14].includes(stage) &&
          prev &&
          a.fields[f[5]].some((r, p) => r[3] < a.fields[prev[5]][p][3])
        )
          mark(index, name + "disconnect");
        if (!period && stage === 10 && t % 14400 === 0 && j === 0) {
          mark(index, "Tick · " + t / 3600 + " h", colors[0]);
          mark(index + 1, "Before correction");
          mark(index + 2, "After correction");
          mark(index + 3, "Held pose");
        }
        if (fe && f[5] >= 0 && !j)
          mark(
            index,
            "FE snapshot" +
              (cfg.key === "spatial" && t === 5.8
                ? i
                  ? " after"
                  : " before"
                : ""),
            colors[0],
          );
        if (
          !period &&
          stage === 10 &&
          a.sensors?.some((r) => r[0] === t) &&
          a.pol === "encoder"
        )
          mark(index, name + "readout", colors[j]);
        if (!period && !i) {
          if (
            a.call === t ||
            a.sensors?.some((r) => guide && r[0] === t && r[4])
          )
            mark(
              index +
                Number(
                  guide &&
                    a.samples[k + 1]?.[0] === t &&
                    a.samples[k + 1][3] === 2,
                ),
              name + "sensor call",
              colors[j],
            );
          if (t === a.action && !guide) mark(index, name + "action", colors[j]);
          if (a.loss?.some((r) => r[0] === t))
            mark(
              index + Number(stage === 24 || cfg.key === "spatial"),
              name + "loss " + a.loss.find((r) => r[0] === t)[1],
            );
        }
      }
      return k;
    });
  }
  if (!period && can)
    mark(
      frames.length - 1,
      cfg.kind === "ideal"
        ? "Offset restored after soak"
        : cfg.kind === "vehicle"
          ? "Soak ends"
          : "Enzyme off",
      colors[0],
    );
  if (!period && ["region", "trace", "fe"].includes(cfg.kind))
    mark(frames.length - 1, "End exposure", colors[0]);
  if (arms[0].early) mark(frames.length - 1, "All support lost");
  events.sort((a, b) => a.idx - b.idx);
  html(
    "jump",
    opt("", "Go to event") +
      events
        .map((e) =>
          opt(e.idx, e.label + "  ·  " + fmt(frames[e.idx][0], 3) + " s"),
        )
        .join(""),
  );
  $("scrub").max = frames.length - 1;
  html(
    "marks",
    events
      .map(
        (e) =>
          '<i style="left:' +
          (100 * e.idx) / (frames.length - 1) +
          "%;background:" +
          e.color +
          '"></i>',
      )
      .join(""),
  );
  html(
    "speed",
    [0.1, 0.25, 1, 2, 5, 10, 60, 300, 900, 3600, 7200]
      .map((n) => opt(n, n + "×"))
      .join(""),
  );
  $("speed").value = period ? 0.25 : frames.at(-1)[0] > 1000 ? 3600 : 1;
  $("fibers").hidden = fe || period || guide;
  html(
    "field",
    opt(
      "strain",
      move && !period ? "Site strain" : fe ? "Cell strain" : "Patch strain",
    ) +
      opt("cut", "Cleaved fraction") +
      opt("mask", "Surviving mask") +
      (fe
        ? ""
        : opt("dose", "Active exposure") +
          opt("t", "Patch tension") +
          (period
            ? opt("broken", "Mechanical loss")
            : move
              ? opt("delta", "Correction ΔT")
              : "")),
  );
  $("field").value = cfg.kind === "tie" ? "dose" : period ? "mask" : "strain";
  const initial = period
    ? events.find((e) => e.label.includes("peak"))?.idx
    : cfg.key === "spatial"
      ? frames.findLastIndex((f) => f[0] === 5.8)
      : cfg.key === "motor"
        ? frames.findLastIndex((f) => f[0] === 6.8)
        : cfg.key === "guide94089"
          ? frames.findLastIndex((f) => f[0] === 51300)
          : move
            ? frames.findIndex((f) => f[0] === 28802)
            : fe
              ? frames.length - 1
              : Math.floor(frames.length * 0.6);
  show(initial ?? 0);
}
const stops = [
  "#4235b5",
  "#1876ef",
  "#09c9e6",
  "#39e6b2",
  "#ffe463",
  "#ff8038",
  "#ef345c",
];
const scales = () => ({
  strain: [fe ? -8 : period ? -10 : -0.5, fe ? 10 : period ? 65 : 3.5, "%"],
  cut: [0, 1, "%"],
  dose: [0, 10, " h"],
  mask: [0, 1, ""],
  broken: [0, 1, ""],
  delta: [-5, 5, " mN"],
  t: [0, 8, " mN"],
});
function palette() {
  const key = $("field").value;
  const [lo, high, unit] = scales()[key],
    hi = key === "cut" ? (fe ? 2 : 100) : key === "t" && period ? 800 : high;
  const cs =
    key === "delta"
      ? ["#2e97ff", "#182639", "#ff7047"]
      : key === "mask"
        ? ["#394451", "#48dec2"]
        : key === "broken"
          ? ["#394451", "#ff705c"]
          : stops;
  html(
    "scale",
    (key === "mask" ? "Lost" : lo + unit) +
      '<div style="background:linear-gradient(90deg,' +
      cs.join(",") +
      ')"></div>' +
      (key === "mask" ? "Live" : hi + unit),
  );
  const list = Array.from({ length: 256 }, (_, i) => {
    const u = (i / 255) * (cs.length - 1),
      j = Math.min(cs.length - 2, Math.floor(u));
    return new Color(cs[j]).lerp(new Color(cs[j + 1]), u - j);
  });
  return { palette: list, lo, hi };
}
function state(a, f, probeOnly = false) {
  const reduced = pull(f) || guide;
  const q = f[6] || [0, 0, fe ? 0 : f[1], 0, 0, 0],
    rot = rotation(q);
  const livePull = pull(f) && is3;
  let fields = a.fields[f[5]],
    stamp = f[0];
  if (livePull) {
    const [E, H, J] = an.material;
    stamp = a.end[0];
    fields = a.fields[a.end[5]].map((row, j) => {
      const [area, L, v, p] = an.patch[j],
        z = f[1] / L;
      const y =
        Math.sqrt(1 + z * (z - 2 * v)) -
        1 +
        p * (cfg.key === "fast96100" ? 2 ** -32 : 1);
      const live = row[3] && !f.lost.includes(j) ? 1 : 0;
      const T =
        area *
        total *
        a.b *
        (1 - row[2]) *
        live *
        (E * Math.max(y, 0) + H * Math.max(y - J, 0));
      return [y, T, row[2], live, row[4]];
    });
  } else if (move && f[3] !== 14) stamp = 300 * Math.floor(f[5] / 2);
  const v = { q, rot, fields, fe, reduced, f, a, stamp };
  if (!fields || !is3) return v;
  const key = $("field").value;
  const pos = new Vector3(),
    world = new Vector3(...q),
    dir = new Vector3();
  const strainAt = (s, i) => {
    const j = s[8];
    if (fe) return fields[0][i];
    if (reduced) return fields[j][0];
    pos
      .fromArray(s)
      .applyQuaternion(rot)
      .add(world)
      .sub(dir.fromArray(s))
      .addScaledVector(dir.fromArray(s, 3), -s[6]);
    return (
      pos.length() / s[6] -
      1 +
      s[9] * (cfg.key === "fast96100" ? 2 ** (-stamp / 1800) : 1)
    );
  };
  if (probeOnly) {
    v.strain = { [site]: strainAt(an.sites[site], site) };
    return v;
  }
  v.strain = an.sites.map(strainAt);
  v.values = an.sites.map((s, i) => {
    const j = s[8],
      r = fields[j],
      live = fe ? fields[2][i] : r[3];
    if (key === "cut") return 100 * (fe ? fields[1][i] : r[2]);
    if (key === "dose") return r[4];
    if (key === "mask") return live;
    if (key === "broken") return +f.lost.includes(j);
    if (!live) return null;
    if (key === "strain") return v.strain[i] * 100;
    return key === "delta" && f[3] === 14
      ? null
      : 1000 * r[key === "delta" ? 5 : 1];
  });
  if (!fe) {
    v.area = fields.reduce((u, r, j) => u + r[3] * an.patch[j][0], 0);
    v.cut = fields.reduce((u, r, j) => u + r[2] * an.patch[j][0], 0);
  }
  return v;
}
let total;
function show(i) {
  at = Math.max(0, Math.min(frames.length - 1, i));
  $("scrub").value = at;
  const [t, k] = frames[at];
  html("time", fmt(t, 3) + " s");
  $("time").title = fmt(t / 3600, 6) + " h · " + fmt(t, 7) + " s";
  states = arms.map((a) => state(a, a.samples[a.index[at]]));
  const active = events.filter((e) => e.idx === at).map((e) => e.label);
  if (period && states.some((v) => v.f[3] === 4) && !active.length)
    active.push("Return");
  if (!period && cfg.key === "spatial" && t > 6 && t <= 8 && !active.length)
    active.push("Retreat window · 6–8 s");
  const stamp = period
    ? "Reduced axial pull · 48 patches"
    : move
      ? "3D attachment model · 5,128 sites / 48 patches"
      : guide
        ? "Reduced guide · 48 patches"
        : fe
          ? "3D finite elements · reference coordinates"
          : cfg.kind === "ideal"
            ? "Ideal target only · no actuator"
            : cfg.kind === "region"
              ? "Reduced guide · regional survivor summaries"
              : "Reduced / summary records";
  html(
    "stamp",
    "<strong>" +
      stamp +
      "</strong><span>" +
      (active.length
        ? active.join(" · ")
        : states
            .map((v) => stages[v.f[3]])
            .filter((s, j, a) => a.indexOf(s) === j)
            .join(" / ")) +
      "</span><span>" +
      (is3 ? "Linked camera &nbsp; · &nbsp; 1× scale &nbsp; · &nbsp; " : "") +
      "Record " +
      (at + 1) +
      " / " +
      frames.length +
      (k ? " · same time +" + k : "") +
      "</span>",
  );
  if (is3) {
    for (const [j, v] of states.entries()) {
      const { a, f } = v;
      const stat = (k, val, unit = "", cl = "") =>
        "<div>" +
        k +
        '<strong class="' +
        cl +
        '">' +
        val +
        " <small>" +
        unit +
        "</small></strong></div>";
      html(
        "s" + j,
        (move
          ? stat(
              "Soak relief",
              a.relief != null
                ? fmt(a.relief)
                : a.letter === "B"
                  ? "0.00"
                  : "—",
              a.relief != null || a.letter === "B" ? "%" : "",
              "rel",
            )
          : stat("Force", fmt(f[2], 3), "N", "rel")) +
          (fe
            ? stat("FE field", v.fields ? "Stored" : "Missing")
            : stat("Connected", fmt(v.area * 100, 1), "%")) +
          stat("Later peak", fmt(a.peak, 3), a.peak != null ? "N" : ""),
      );
      html(
        "foot" + j,
        fe
          ? "FE · " + fmt(f[0], 1) + " s"
          : period
            ? stages[f[3]]
            : a.gap
              ? "Gap ≥ " + Math.floor(a.gap * 10000) / 10 + " µm"
              : a.action < 0
                ? "No latch"
                : "Latch " + a.action + " s",
      );
    }
    view?.render(states, {
      ...palette(),
      field: $("field").value,
      site,
      fiber: degree("fibers"),
      open: degree("bone"),
      clip: +$("section").value,
    });
  } else regional();
  inspect();
  plots();
}
function regional() {
  const ideal = cfg.kind === "ideal",
    reg = ideal || cfg.kind === "region";
  html(
    "panes",
    states
      .map(
        ({ a, f, fields }, j) =>
          '<div class="box"><div class="name">' +
          dot(j) +
          a.name +
          "</div>" +
          table(
            ["Time s", "Force N", "Root mm", "Later peak N"],
            [[fmt(f[0], 4), fmt(f[2], 6), fmt(f[1], 7), fmt(a.peak, 4)]],
          ) +
          (fields
            ? table(
                [
                  reg ? "Third" : "Scale",
                  "Strain",
                  "Cuts",
                  ideal ? "Connected" : reg ? "Failed" : "Dose s",
                  ...(ideal ? ["Active h"] : []),
                ],
                fields.map((r, i) => [
                  reg ? thirds[i] : "Whole",
                  pct(r[0]),
                  fmt(r[2] * 100, 4) + "%",
                  ideal ? pct(r[3]) : reg ? pct(r[6]) : fmt(r[4]),
                  ...(ideal ? [fmt(r[4], 4)] : []),
                ]),
              )
            : "No regional field during this reduced pull.") +
          (ideal
            ? "<p>Fixed-weight integrated relief <b>" +
              fmt(a.relief) +
              "%</b> · hypothetical</p><p>Batch peak gain " +
              fmt(a.gain[0]) +
              "% [95% interval " +
              fmt(a.gain[1]) +
              ", " +
              fmt(a.gain[2]) +
              "]</p>"
            : "") +
          "</div>",
      )
      .join(""),
  );
}
function probe(v, index = site) {
  if (!is3 || !v.fields) return [];
  const s = an.sites[index],
    j = s[8];
  const r = fe
    ? [v.strain[index], null, v.fields[1][index], v.fields[2][index]]
    : v.fields[j];
  return [
    r[3] ? v.strain[index] : null,
    r[3],
    r[2],
    r[4],
    r[1],
    v.f[3] === 14 ? null : r[5],
    v.f.lost.includes(j),
  ];
}
function inspect() {
  const j = an.sites[site][8],
    s = an.sites[site];
  let probeHead = is3
    ? (fe ? "Face " : "Site ") +
      (site + 1) +
      " · " +
      thirds[fe ? surface.regions[site] - 1 : Math.floor(j / 16)]
    : "Record details";
  const rows = states.map((v, i) => {
    const [y, m, c, d] = probe(v);
    return [
      dot(i) + v.a.name,
      ...(is3
        ? [
            y == null ? "—" : fmt(y * 100, 3) + "%",
            m == null ? "—" : m ? "Live" : "Lost",
            c == null ? "—" : fmt(c * 100, 2) + "%",
            fmt(d, 4),
          ]
        : [fmt(v.f[0], 4), stages[v.f[3]], fmt(v.f[8], 4)]),
    ];
  });
  html(
    "probe",
    "<h3>" +
      createElement(Crosshair).outerHTML +
      probeHead +
      (is3
        ? '<input id="site" type="number" aria-label="Face or site number" min="1" max="5128" value="' +
          (site + 1) +
          '">'
        : "") +
      "</h3>" +
      table(
        is3
          ? ["Arm", "Strain", "Mask", "Cuts", "Active h"]
          : ["Arm", "Time s", "Stage", "Motor mm"],
        rows,
      ) +
      "<small>" +
      (is3
        ? fe
          ? "Adjacent tetrahedron " +
            surface.cells[site] +
            " · no local exposure field"
          : (period || guide
              ? "Patch " + j + " · all values reduced"
              : "Site strain · patch " + j + " mask, cuts and activity") +
            " · active hours read at " +
            states[0].stamp +
            " s"
        : "Only archived summaries are shown. No spatial interpolation.") +
      "</small>",
  );
  if ($("site"))
    $("site").onchange = (e) => pick(Math.round(+e.target.value) - 1);
  const status = states.map((v, i) => {
    const { a, f } = v;
    let desc = stages[f[3]];
    if (f[0] < frames[at][0])
      desc = (a.samples.at(-1) === f ? "Ended" : "Held sample") + " · " + desc;
    const reading =
      a.sensors?.find(
        (r) =>
          r[0] === (move ? v.stamp : f[0]) &&
          (!guide ||
            a.samples[a.index[at] + 1]?.[3] !== 2 ||
            a.samples[a.index[at] + 1]?.[0] !== f[0]),
      ) || a.readouts?.find((r) => r[0] === f[0]);
    return [
      dot(i) + a.id,
      fmt(f[0], 6),
      desc + (f[4] >= 0 ? " #" + f[4] : ""),
      fmt(f[1], 8),
      fmt(f[2], 8),
      fmt(f[7], 7),
      fmt(a.peak, 6),
      sign(a.delta, 6),
      a.band
        ? sign(a.band[0]) +
          " [" +
          sign(a.band[1]) +
          ", " +
          sign(a.band[2]) +
          "] · " +
          a.band[3]
        : "—",
      reading ? reading.join(" / ") : "—",
    ];
  });
  let text =
    "<h3>Source records &nbsp; <small>Signed axial force · plot lines interpolate visually · samples held between records</small></h3>" +
    table(
      [
        "Playback ID",
        "Record s",
        "Stage",
        "Root mm",
        "Force N",
        "Work mJ",
        "Later peak N",
        "C − B N",
        "Batch mean [95%] N · n",
        "Sensor",
      ],
      status,
    );
  if (is3) {
    text +=
      "<p>" +
      (fe
        ? "Reference cell axis " +
          surface.axis[site].map((x) => fmt(x, 3)).join(", ")
        : "Task 5 origin (0, 0, 0) mm · site XYZ (" +
          s
            .slice(0, 3)
            .map((x) => fmt(x, 3))
            .join(", ") +
          ") mm · reference direction (" +
          s
            .slice(3, 6)
            .map((x) => fmt(x, 3))
            .join(", ") +
          ") · length " +
          fmt(s[6], 4) +
          " mm") +
      ". Colors clamp to the displayed range. Gray marks missing or disconnected strain.</p>";
    if (move || guide)
      text += table(
        [
          "Arm",
          "XYZ µm",
          "Rotation mrad",
          "Exposure read s",
          "Patch T mN",
          "Move ΔT mN",
          "Tighter thirds¹",
          "Cuts",
          "Area at shutoff",
        ],
        states.map((v, i) => {
          const { a, f, q, fields } = v,
            delta = probe(v)[5];
          const regions =
            move && !period && f[3] !== 14
              ? thirds
                  .map(
                    (name, k) =>
                      name +
                      " " +
                      fields
                        .slice(k * 16, k * 16 + 16)
                        .filter((r) => r[3] && r[5] > 1e-12).length,
                  )
                  .join(" · ")
              : "—";
          return [
            dot(i) + a.name,
            (move && !period ? q.slice(0, 3) : [null, null, f[1]])
              .map((x) => (x == null ? "—" : fmt(1000 * x, 4)))
              .join(" / "),
            move && !period
              ? q
                  .slice(3)
                  .map((x) => fmt(1000 * x, 4))
                  .join(" / ")
              : "—",
            v.stamp,
            fmt(fields[j][1] * 1000, 5),
            delta == null ? "—" : sign(delta * 1000, 6),
            regions,
            pct(v.cut),
            pct(a.area),
          ];
        }),
      );
    if (move && !period)
      text +=
        "<p>¹ Count of surviving patches that tighten across this tick’s correction. Positive ΔT means tightening at frozen survival. Relief uses common survivors with passive weights over 16 h. Rotation center (0, 0, " +
        (cfg.key === "pivot" ? "−5 for pivot only" : "0") +
        ") mm. Sensor rows give tick s, XYZ µm and rotation mrad. Delay 1 s, ramp 1 s. Gap bound covers conditioning and return.</p>";
    if (period)
      text +=
        "<p>After shutoff only axial displacement is available. Activity and cleavage stay fixed at shutoff. The gray mask includes prior chemical losses. Mechanical loss isolates subsequent ruptures. Time axis shows seconds from shutoff.</p>";
    if (guide && !period)
      text +=
        "<p>Sensor columns give time s, true and read displacement µm, threshold truth and call. Latch has zero delay. " +
        (arms[0].early
          ? "Release confirmed at " +
            arms[0].early +
            " s. No final peak exists."
          : "") +
        "</p>";
    if (fe)
      text +=
        "<p>Finite element colors exist at saved solves only. " +
        (cfg.key === "hold"
          ? "Clock starts at the end of a 6 s ramp."
          : "The listed hybrid peak uses a separate reduced pull with 2 s recovery and stiffness-only loss. No fracture fields are recorded.") +
        "</p>";
  }
  if (cfg.kind === "tie") {
    const eq = laws.checks.filter(
      (r) =>
        r[0] === "9E" && r[1] === (cfg.key.includes("962") ? "check" : "main"),
    );
    text +=
      "<p><b>9F equality check</b> &nbsp; " +
      eq.map((r) => r[2] + " " + r[3] + " rows").join(" · ") +
      ". Maximum archived difference in matched force, cuts and support = 0. Patch activity differs by up to " +
      fmt(eq.find((r) => r[2] === "patches")[6], 4) +
      " h across this batch. Activity readouts here come from offline replay.</p>";
  }
  if (cfg.key === "spatial")
    text +=
      "<p>Actual cell fields at 0.1, 5.8 (both sides), 6, 7 and 10 s. Use Go to event to select a snapshot.</p>";
  if (cfg.kind === "region")
    text +=
      "<p>Detector rows list hold end s, five readings in N and hit. Survivor thirds exclude first losses. Replay uses the partner’s motion time. Final peaks are independent stage summaries.</p>";
  if (cfg.kind === "ideal")
    text +=
      '<h3>Later peak vs. imposed offset removal · N</h3><canvas id="targetplot" style="width:100%;height:160px"></canvas><p>Offset restored before the reduced return. The 50% and 75% targets are imposed on the strain offset. The guide displacement is a response, never a commanded trajectory.</p>';
  html("records", text);
  if (cfg.kind === "ideal")
    chart(
      $("targetplot"),
      [arms.map((a, i) => [[0, 50, 75, 100][i], a.peak])],
      "% offset",
      null,
      [],
      true,
    );
}
function chart(canvas, series, xUnit, cursor, markers = [], obs = false) {
  const box = canvas.getBoundingClientRect(),
    w = box.width,
    h = box.height;
  const ctx = canvas.getContext("2d");
  canvas.width = w * 2;
  canvas.height = h * 2;
  ctx.scale(2, 2);
  const all = series.flat(),
    xs = all.map((p) => p[0]),
    ys = all.map((p) => p[1]);
  const xmin = Math.min(...xs),
    xmax = Math.max(...xs),
    ymin = Math.min(0, ...ys),
    ymax = Math.max(...ys);
  const dx = xmax - xmin || 1,
    dy = ymax - ymin || 1;
  const axis = (v, r) =>
    Math.abs(v) < 1e-13
      ? "0"
      : Math.abs(v) < 0.001
        ? v.toExponential(1)
        : fmt(v, r < 0.1 ? 4 : r < 5 ? 2 : 1);
  const l = 54,
    r = w - 17,
    b = h - 26;
  const x = (u) => l + ((u - xmin) / dx) * (r - l),
    y = (u) => b - ((u - ymin) / dy) * (b - 10);
  ctx.font = "10px Inter";
  ctx.fillStyle = "#9cabbc";
  ctx.lineWidth = 1;
  for (let i = 0; i <= 4; i++) {
    const q = i / 4,
      a = ymin + dy * q;
    ctx.textAlign = "right";
    ctx.fillText(axis(a, dy), l - 8, y(a) + 3);
    ctx.strokeStyle = "#293440";
    ctx.beginPath();
    ctx.moveTo(l, y(a));
    ctx.lineTo(r, y(a));
    ctx.stroke();
    ctx.textAlign = i === 0 ? "left" : i === 4 ? "right" : "center";
    ctx.fillText(
      axis(xmin + q * (xmax - xmin), dx) + (i === 4 ? " " + xUnit : ""),
      x(xmin + dx * q),
      h - 6,
    );
  }
  for (const m of markers) {
    ctx.strokeStyle = m[1] + "50";
    ctx.beginPath();
    ctx.moveTo(x(m[0]), 8);
    ctx.lineTo(x(m[0]), b);
    ctx.stroke();
  }
  series.forEach((s, j) => {
    ctx.strokeStyle = ctx.fillStyle = colors[j];
    ctx.lineWidth = 1.75;
    ctx.setLineDash(j === 1 ? [6, 3] : j === 2 ? [2, 3] : []);
    ctx.beginPath();
    for (const p of s) {
      if (obs && !j) {
        ctx.fillRect(x(p[0]) - 2, y(p[1]) - 2, 4, 4);
        if (!p[2]) continue;
        ctx.moveTo(x(p[0]), y(p[1] + p[2]));
        ctx.lineTo(x(p[0]), y(p[1] - p[2]));
      } else ctx.lineTo(x(p[0]), y(p[1]));
    }
    ctx.stroke();
  });
  ctx.setLineDash([]);
  if (cursor) {
    ctx.strokeStyle = "#dce5f680";
    ctx.beginPath();
    ctx.moveTo(x(cursor[0][0]), 7);
    ctx.lineTo(x(cursor[0][0]), b);
    ctx.stroke();
    cursor.forEach(([u, v], i) => {
      ctx.fillStyle = colors[i];
      ctx.beginPath();
      ctx.arc(x(u), y(v), 3.8, 0, 7);
      ctx.fill();
      ctx.stroke();
    });
    canvas.onclick = (e) => {
      const value = xmin + (dx * (e.offsetX - l)) / (r - l);
      let idx = 0,
        best = Infinity;
      series.forEach((s, j) =>
        s.forEach(([u, v], k) => {
          const dist = Math.hypot(
            ((value - u) * (r - l)) / dx,
            e.offsetY - y(v),
          );
          if (dist < best) {
            best = dist;
            idx = arms[j].index.indexOf(k);
          }
        }),
      );
      stop();
      show(idx);
    };
  }
}
function plots() {
  for (const d of [0, 1]) {
    const hours = !d && !period && frames.at(-1)[0] > 1000,
      offset = !d && period ? 57600 : 0;
    const mult = hours
      ? 1 / 3600
      : d && !period && (move || guide || cfg.kind === "ideal")
        ? 1000
        : 1;
    const pt = (f) => [(f[d] - offset) * mult, f[2]];
    chart(
      $(d ? "zplot" : "timeplot"),
      arms.map((a) => a.samples.map(pt)),
      d ? (mult === 1000 ? "µm" : "mm") : hours ? "h" : period ? "s off" : "s",
      states.map((v) => pt(v.f)),
      d ? [] : events.map((e) => [(frames[e.idx][0] - offset) * mult, e.color]),
    );
  }
}
function sheet() {
  const { key } = cfg;
  html("stage", "");
  html("stamp", "Plots only · no motion or fracture frames");
  let plots = [],
    heads = [],
    rows = raw.rows,
    description = "";
  if (key === "signs") {
    heads = [
      "Case",
      "Law",
      "Recovery s",
      "Pairs",
      "Mean mN",
      "Low 95%",
      "High 95%",
      "± band mN",
      "Direction",
    ];
    description =
      "9 · Retreat minus advance peak in mN · confirmed pairs · 95% Monte Carlo interval and numerical band. Cases 74 and 79 are exploratory extremes. Cases 20 and 30 vary recovery, while 90–92 vary chemistry.";
    const pixel = (x) => 50 + x * 9;
    html(
      "panes",
      '<div class="box"><h3>Paired peak difference · mN</h3>' +
        rows
          .map(
            (r) =>
              '<div class="forest"><span>' +
              r[0] +
              " · " +
              r[1] +
              '</span><div><i style="left:' +
              pixel(-r[7]) +
              "%;width:" +
              18 * r[7] +
              '%"></i><b style="left:' +
              pixel(r[5]) +
              "%;width:" +
              9 * (r[6] - r[5]) +
              '%"></b><em style="left:' +
              pixel(r[4]) +
              '%"></em></div>' +
              sign(r[4], 2) +
              "</div>",
          )
          .join("") +
        '<p class="muted">Left of zero means a lower peak. Gray marks the numerical band. Mint marks the paired mean and 95% interval.</p></div>',
    );
    html(
      "records",
      description +
        table(
          heads,
          rows.map((r) =>
            r.map((v) =>
              typeof v === "number" && !Number.isInteger(v) ? fmt(v, 5) : v,
            ),
          ),
        ),
    );
    raw.heads = heads;
    return;
  } else if (key === "laws") {
    const names = [...new Set(rows.map((r) => r[0]))];
    heads = ["Model", "Strain", "Normalized", "Activity", "Raw"];
    plots = ["Normalized cleavage", "Active enzyme", "Raw cleavage"].map(
      (name, j) => [
        name + " · relative to slack",
        names,
        names.map((k) =>
          rows.filter((r) => r[0] === k).map((r) => [r[1] * 100, r[2 + j]]),
        ),
        "% strain",
      ],
    );
    description =
      "A · Assumed early responses. The minimum curve has no matched pull. Protection and access coincide on the raw scale.";
  } else if (key === "start") {
    heads = [
      "Starting offset (fraction)",
      "Initial N",
      "Cuts",
      "Connected",
      "Peak N",
    ];
    plots = [
      "Starting tension · N",
      "Cleavage · %",
      "Connected area · %",
      "Later peak · N",
    ].map((n, j) => [
      n,
      ["Passive B"],
      [
        rows.map((r) => [
          100 * r[0],
          r[j + 1] * ([1, 2].includes(j) ? 100 : 1),
        ]),
      ],
      "% offset",
    ]);
    description =
      "9D · 93000 · separate assumed starting states · passive enzyme B · 16 h. These are different runs, without a motor intervention.";
  } else {
    heads = [
      "Time s",
      "D survival",
      "Reading ±",
      "Bell",
      "Constant",
      "Sat 0.25",
      "Sat 1",
      "Sat 4",
    ];
    plots = [
      [
        "Bead survival · fraction",
        ["D observed", "Bell", "Constant", "Sat 0.25", "Sat 1", "Sat 4"],
        [1, 3, 4, 5, 6, 7].map((j) => rows.map((r) => [r[0], r[j], r[2]])),
        "s",
        true,
      ],
    ];
    description =
      '<a href="' +
      raw.url +
      '">Digitized primary figure</a> · ' +
      key +
      " · held-out curve · single phase. Bars reflect graph reading allowance only. A · nearest sham exponential background " +
      raw.bg.toPrecision(5) +
      " s⁻¹. Saturation scales in pN. No paired dental outcome.";
  }
  html(
    "panes",
    plots
      .map(
        ([title, names], j) =>
          '<div class="box"><h3>' +
          title +
          '</h3><canvas id="chart' +
          j +
          '"></canvas>' +
          names.map((n, i) => dot(i) + n).join(" &nbsp; ") +
          "</div>",
      )
      .join(""),
  );
  plots.forEach((p, i) => chart($("chart" + i), p[2], p[3], null, [], p[4]));
  html(
    "records",
    description +
      table(
        heads,
        rows.map((r) => r.map((v) => (typeof v === "number" ? fmt(v, 5) : v))),
      ),
  );
  raw.heads = heads;
}
function csv() {
  let rows;
  if (cfg.kind === "static")
    rows = [
      ["case", ...raw.heads],
      ...raw.rows.map((r) => [
        cfg.key === "start" ? "starts/93000/B" : cfg.key,
        ...r,
      ]),
    ];
  else {
    rows = [
      [
        "case",
        "id",
        "s",
        "stage",
        "side_index",
        "z_mm",
        "axial_N",
        "net_mJ",
        "motor_mm",
        "loss_id",
        "later_peak_N",
        "delta_N",
        "relief_pct",
        "gap_bound_mm",
        "site_or_face",
        "patch_or_cell",
        "strain",
        "live",
        "cut",
        "active_h",
        "patch_T_N",
        "correction_N",
        "mechanical_loss",
        "activity_s",
        "tx_mm",
        "ty_mm",
        "tz_mm",
        "rx_rad",
        "ry_rad",
        "rz_rad",
        "region",
        "relative_dose_s",
        "failed",
        "sensor",
        "action_s",
        "release_early_s",
        "call_s",
        "guided_loss_ids",
        "area_shutoff",
        "cut_shutoff",
      ],
    ];
    for (const a of arms)
      for (const f of a.frames) {
        const fs = a.fields[f[5]],
          j = an.sites[site][8];
        const p = is3 ? probeFast(a, f, j) : [];
        const sensor = (a.sensors || a.readouts)
          ?.find((r) => r[0] === f[0])
          ?.join(" ");
        for (const [idx, r] of (!is3 && fs ? fs : [[]]).entries()) {
          const row = [
            cfg.key,
            a.id,
            f[0],
            stages[f[3]],
            f.occ,
            f[1],
            f[2],
            f[7],
            f[8],
            f[4] >= 0 ? f[4] : null,
            a.peak,
            a.delta,
            a.relief,
            a.gap,
            is3 ? site + 1 : null,
            is3 ? (fe ? surface.cells[site] : j) : null,
            ...(p.length
              ? p
              : [
                  r[0],
                  r[3],
                  r[2],
                  cfg.kind === "ideal" ? r[4] : null,
                  r[1],
                  null,
                  null,
                  cfg.kind === "ideal" && fs ? f[0] : null,
                ]),
            ...(f[6] || Array(6).fill(null)),
            !is3 && fs ? (fs.length === 3 ? thirds[idx] : "whole") : null,
            cfg.key === "fixed" ? r[4] : null,
            r[6],
            sensor,
            a.action,
            a.early,
            a.call,
            a.loss
              ?.filter((r) => r[0] === f[0] && ![24, 29].includes(f[3]))
              .map((r) => r[1])
              .join(" "),
            a.area,
            a.cut,
          ];
          rows.push(row);
        }
      }
  }
  const out = rows
    .map((r) =>
      r.map((x) => '"' + String(x ?? "").replaceAll('"', '""') + '"').join(","),
    )
    .join("\r\n");
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([out], { type: "text/csv" }));
  a.download = "atlas-" + cfg.key + ".csv";
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
function probeFast(a, f, j) {
  if (fe)
    return f[5] < 0
      ? []
      : [
          ...probe({ fields: a.fields[f[5]], f, strain: a.fields[f[5]][0] }),
          null,
        ];
  if (pull(f) || guide) {
    const v = state(a, f, true);
    return [...probe(v), v.stamp];
  }
  const s = an.sites[site],
    r = a.fields[f[5]][j],
    q = f[6],
    stamp = f[3] === 14 ? 57600 : 300 * Math.floor(f[5] / 2);
  const y =
    new Vector3()
      .fromArray(s)
      .applyQuaternion(rotation(q))
      .add(new Vector3(...q))
      .sub(new Vector3(...s))
      .addScaledVector(new Vector3().fromArray(s, 3), -s[6])
      .length() /
      s[6] -
    1 +
    s[9] * (cfg.key === "fast96100" ? 2 ** (-stamp / 1800) : 1);
  return [
    r[3] ? y : null,
    r[3],
    r[2],
    r[4],
    r[1],
    f[3] === 14 ? null : r[5],
    false,
    stamp,
  ];
}
function stop() {
  playing = false;
  cancelAnimationFrame(timer);
  $("play").replaceChildren(createElement(Play));
}
function play() {
  if (playing) return stop();
  if (at === frames.length - 1) show(0);
  playing = true;
  $("play").replaceChildren(createElement(Pause));
  let last = performance.now();
  clock = frames[at][0];
  function tick(now) {
    clock += (now - last) * 0.001 * +$("speed").value;
    last = now;
    let i = at;
    while (i + 1 < frames.length && frames[i + 1][0] <= clock) i++;
    if (i !== at) show(i);
    if (at === frames.length - 1) return stop();
    timer = requestAnimationFrame(tick);
  }
  timer = requestAnimationFrame(tick);
}
function go(i) {
  stop();
  show(i);
}
$("play").onclick = play;
$("next").onclick = () => go(at + 1);
$("prev").onclick = () => go(at - 1);
$("scrub").oninput = (e) => go(+e.target.value);
$("jump").onchange = (e) => {
  if (e.target.value !== "") go(+e.target.value);
  e.target.value = "";
};
$("cases").onchange = load;
$("help").onclick = () => $("info").showModal();
$("close").onclick = () => $("info").close();
$("export").onclick = csv;
for (const id of ["fibers", "bone"])
  $(id).onclick = () => {
    $(id).setAttribute("aria-pressed", !degree(id));
    show(at);
  };
$("section").oninput = $("field").onchange = () => show(at);
$("reset").onclick = () => {
  view?.reset();
  $("section").value = -3.6;
  show(at);
};
window.onresize = () => cfg && (cfg.kind === "static" ? sheet() : show(at));
window.onkeydown = (e) => {
  if (
    !cfg ||
    cfg.kind === "static" ||
    $("info").open ||
    e.ctrlKey ||
    e.metaKey ||
    e.target.id === "site"
  )
    return;
  if (
    e.target.tagName === "SELECT" &&
    ["ArrowLeft", "ArrowRight", "Home", "End"].includes(e.key)
  )
    return;
  const cmd = {
    " ": play,
    ArrowLeft: () => go(at - 1),
    ArrowRight: () => go(at + 1),
    Home: () => go(0),
    End: () => go(frames.length - 1),
    p: () => setup(!period),
    r: () => $("reset").click(),
    "[": () => pick(site - 1),
    "]": () => pick(site + 1),
  }[e.key];
  if (cmd) {
    e.preventDefault();
    cmd();
  }
};
async function start() {
  [an, surface, laws] = await Promise.all(
    ["anatomy", "surface", "laws"].map(read),
  );
  total = an.sites.reduce((a, s) => a + s[7], 0);
  try {
    view = scene($("canvas"), an, surface, pick);
  } catch (error) {
    console.error(error);
    $("canvas").replaceWith(
      Object.assign(document.createElement("p"), {
        textContent: "3D needs WebGL 2. Tables and plots remain available.",
      }),
    );
  }
  await load();
  document.body.dataset.ready = "yes";
}
start().catch((e) => {
  html("subtitle", String(e));
  console.error(e);
});
