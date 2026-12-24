// The math behind the labs. No page code here, so it can be tested with Node.
(function (root) {
  "use strict";
  const L = {};
  // Reads lines such as "A 0 5": a name, then numbers.
  L.rows = (text, count, named = true) => text.split("\n").filter(l => l.trim()).map((l, i) => {
    const p = l.trim().split(/[\s,;]+/), name = named ? p.shift() : "", n = p.map(Number);
    if (n.length !== count || n.some(x => !Number.isFinite(x))) throw new Error(`Line ${i + 1} should have ${named ? "a name and " : ""}${count} numbers.`);
    return { name, n };
  });
  L.random = seed => () => { seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };

  // CPU scheduling. jobs: [{name, arrive, need}], how: "first", "short" or "turns".
  L.schedule = (jobs, how, slice = 2) => {
    const left = jobs.map((j, i) => ({ ...j, i, rest: j.need })).sort((a, b) => a.arrive - b.arrive || a.i - b.i), ready = [], bars = [], end = {};
    let t = 0;
    const enter = () => { while (left.length && left[0].arrive <= t) ready.push(left.shift()); };
    while (left.length || ready.length) {
      if (!ready.length && left[0].arrive > t) t = left[0].arrive;
      enter();
      if (how === "short") ready.sort((a, b) => a.need - b.need || a.arrive - b.arrive || a.i - b.i);
      const j = ready.shift(), run = how === "turns" ? Math.min(slice, j.rest) : j.rest;
      bars.push({ name: j.name, from: t, to: t + run }); t += run; j.rest -= run;
      enter(); // newcomers get in line before the job that was just stopped
      if (j.rest > 1e-9) ready.push(j); else end[j.i] = t;
    }
    const waits = jobs.map((j, i) => end[i] - j.arrive - j.need);
    return { bars, waits, average: waits.reduce((a, b) => a + b, 0) / waits.length };
  };

  // Huffman codes.
  L.huffman = text => {
    const count = new Map(); for (const c of text) count.set(c, (count.get(c) || 0) + 1);
    const total = [...text].length; let order = 0;
    let nodes = [...count].map(([c, n]) => ({ n, c, o: order++ }));
    if (!nodes.length) return { codes: [], bits: 0, entropy: 0, total: 0 };
    if (nodes.length === 1) nodes = [{ n: total, o: 0, a: nodes[0] }];
    while (nodes.length > 1) { nodes.sort((x, y) => x.n - y.n || x.o - y.o); const [a, b] = nodes.splice(0, 2); nodes.push({ n: a.n + b.n, o: order++, a, b }); }
    const codes = [], walk = (x, code) => { if (x.c !== undefined) codes.push({ c: x.c, n: x.n, code }); else { walk(x.a, code + "0"); if (x.b) walk(x.b, code + "1"); } };
    walk(nodes[0], ""); codes.sort((x, y) => y.n - x.n || x.code.length - y.code.length);
    return { codes, total, bits: codes.reduce((s, x) => s + x.n * x.code.length, 0), entropy: codes.reduce((s, x) => s - x.n / total * Math.log2(x.n / total), 0) };
  };

  // Battery life of a sensor that sleeps between measures. Returns average current (mA) and days.
  L.battery = (mah, awakeMa, awakeS, sleepUa, everyS) => {
    const avg = (awakeMa * awakeS + sleepUa / 1000 * (everyS - awakeS)) / everyS;
    return { avg, days: mah * 0.8 / avg / 24, awakeShare: awakeMa * awakeS / everyS / avg };
  };

  // Genetic algorithm for the shortest round trip.
  L.tour = (cities, order) => order.reduce((s, c, i) => { const a = cities[c], b = cities[order[(i + 1) % order.length]]; return s + Math.hypot(a[0] - b[0], a[1] - b[1]); }, 0);
  L.evolve = (cities, generations, seed) => {
    const r = L.random(seed), n = cities.length, pick = k => Math.floor(r() * k), len = o => L.tour(cities, o);
    const shuffle = () => { const o = cities.map((_, i) => i); for (let i = n - 1; i > 0; i--) { const j = pick(i + 1); [o[i], o[j]] = [o[j], o[i]]; } return o; };
    let pop = Array.from({ length: 60 }, shuffle).map(o => ({ o, d: len(o) })).sort((a, b) => a.d - b.d);
    const first = pop[0], history = [first.d], parent = () => { const a = pop[pick(60)], b = pop[pick(60)]; return a.d < b.d ? a.o : b.o; };
    for (let g = 0; g < generations; g++) {
      const next = pop.slice(0, 2);
      while (next.length < 60) {
        const a = parent(), b = parent(), i = pick(n), j = i + pick(n - i) + 1, mid = a.slice(i, j), child = b.filter(c => !mid.includes(c)); child.splice(i, 0, ...mid);
        if (r() < 0.4) { const x = pick(n), y = x + pick(n - x) + 1; child.splice(x, y - x, ...child.slice(x, y).reverse()); }
        next.push({ o: child, d: len(child) });
      }
      pop = next.sort((a, b) => a.d - b.d); history.push(pop[0].d);
    }
    return { first, best: pop[0], history };
  };

  // Linear program with two unknowns: maximize cx + dy with ax + by <= limit, x and y >= 0.
  L.linear = (c, d, limits) => {
    const all = limits.concat([[-1, 0, 0], [0, -1, 0]]), ok = (x, y) => all.every(([a, b, m]) => a * x + b * y <= m + 1e-7), corners = [];
    all.forEach(([a, b, m], i) => all.slice(i + 1).forEach(([e, f, k]) => {
      const det = a * f - b * e; if (Math.abs(det) < 1e-12) return;
      const x = (m * f - b * k) / det + 0, y = (a * k - m * e) / det + 0;
      if (ok(x, y) && !corners.some(p => Math.hypot(p.x - x, p.y - y) < 1e-7)) corners.push({ x: Math.abs(x) < 1e-9 ? 0 : x, y: Math.abs(y) < 1e-9 ? 0 : y, value: c * x + d * y });
    }));
    if (!corners.length) return { status: "none", corners };
    const rays = all.flatMap(([a, b]) => [[b, -a], [-b, a]]).filter(([x, y]) => (x || y) && all.every(([a, b]) => a * x + b * y <= 1e-9));
    if (rays.some(([x, y]) => c * x + d * y > 1e-9)) return { status: "endless", corners };
    return { status: "ok", corners, best: corners.reduce((p, q) => q.value > p.value + 1e-9 ? q : p) };
  };

  // Cooling: dT/dt = -k (T - room). Exact answer and Euler's method.
  L.cooling = (start, room, k, step, until) => {
    const pts = []; let T = start;
    for (let i = 0; i * step <= until + 1e-9; i++) { pts.push({ t: i * step, euler: T, exact: room + (start - room) * Math.exp(-k * i * step) }); T += step * -k * (T - room); }
    return pts;
  };

  L.sample = (margin, z, people) => { const n = z * z * 0.25 / (margin * margin); return Math.ceil((people ? n / (1 + (n - 1) / people) : n) - 1e-9); };

  // Heat through a flat wall. layers: [{name, thick (m), k (W/mK)}]. Surfaces: 0.13 inside, 0.04 outside.
  L.wall = (layers, area, inside, outside) => {
    const parts = [0.13, ...layers.map(l => l.thick / l.k), 0.04], R = parts.reduce((a, b) => a + b, 0), flux = (inside - outside) / R; let T = inside;
    return { R, heat: flux * area, temps: parts.slice(0, -1).map(p => T -= flux * p), parts };
  };

  // Oxygen in a river after a discharge (Streeter-Phelps).
  L.river = (waste, missing, kd, ka, full = 9) => {
    const deficit = t => (Math.abs(ka - kd) < 1e-6 ? kd * waste * t * Math.exp(-kd * t) : kd * waste / (ka - kd) * (Math.exp(-kd * t) - Math.exp(-ka * t))) + missing * Math.exp(-ka * t);
    const pts = Array.from({ length: 201 }, (_, i) => ({ t: i / 10, oxygen: Math.max(0, full - deficit(i / 10)) }));
    return { pts, low: pts.reduce((a, b) => b.oxygen < a.oxygen ? b : a) };
  };

  // DNA to protein, from the first ATG to the first stop.
  const AMINO = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG";
  L.codon = c => AMINO[[...c].reduce((s, x) => s * 4 + "TCAG".indexOf(x), 0)];
  L.translate = text => {
    const dna = text.toUpperCase().replace(/\s/g, "").replace(/U/g, "T");
    if (!/^[ACGT]+$/.test(dna)) throw new Error("Use only the letters A, C, G and T.");
    const start = dna.indexOf("ATG"), out = { dna, rna: dna.replace(/T/g, "U"), start, protein: "", stop: false };
    if (start >= 0) for (let i = start; i + 3 <= dna.length; i += 3) { const a = L.codon(dna.slice(i, i + 3)); if (a === "*") { out.stop = true; break; } out.protein += a; }
    return out;
  };

  // One gene, two parents such as "Aa" and "aa".
  L.cross = (p, q) => {
    if (![p, q].every(x => /^(AA|Aa|aA|aa)$/.test(x))) throw new Error("Write each parent as AA, Aa or aa.");
    const kids = [...p].flatMap(a => [...q].map(b => [a, b].sort().join(""))), share = g => kids.filter(k => k === g).length / 4;
    return { kids, AA: share("AA"), Aa: share("Aa"), aa: share("aa") };
  };

  // Leaky integrate-and-fire neuron. current in nA, time in ms, voltage in mV.
  L.neuron = (current, ms = 200) => {
    const rest = -70, limit = -55, tau = 10, R = 10, dt = 0.1, pts = []; let V = rest, pause = 0, spikes = 0;
    for (let i = 0; i <= ms / dt; i++) {
      if (pause > 0) { pause -= dt; V = rest; } else V += dt / tau * (rest - V + R * current);
      if (V >= limit) { spikes++; pts.push({ t: i * dt, v: 30 }); V = rest; pause = 2; } else pts.push({ t: i * dt, v: V });
    }
    return { pts, spikes, rate: spikes / ms * 1000 };
  };

  // Value of a project. flows[0] is year 1.
  L.project = (cost, flows, rate) => {
    const npv = r => flows.reduce((s, f, i) => s + f / (1 + r) ** (i + 1), -cost), n = flows.length, value = npv(rate);
    let lo = -0.99, hi = 10, irr = null;
    if (npv(lo) > 0 && npv(hi) < 0) { for (let i = 0; i < 200; i++) { const m = (lo + hi) / 2; if (npv(m) > 0) lo = m; else hi = m; } irr = lo; }
    let sum = -cost, back = null; flows.forEach((f, i) => { if (back === null && sum + f >= 0 && f > 0) back = i + -sum / f; sum += f; });
    return { npv: value, irr, back, yearly: rate === 0 ? value / n : value * rate / (1 - (1 + rate) ** -n) };
  };

  L.stock = (demand, order, hold, lead, safety) => {
    const q = Math.sqrt(2 * demand * order / hold);
    return { q, orders: demand / q, cost: q / 2 * hold + demand / q * order, reorder: demand / 365 * lead + safety };
  };

  L.exposure = (time, f1, iso1, f2, iso2) => time * (f2 / f1) ** 2 * iso1 / iso2;

  const NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"];
  L.note = name => {
    const m = /^([A-G])([#b]?)(-?\d)$/.exec(name.trim()); if (!m) throw new Error("Write a note as A4, C#5 or Bb3.");
    const midi = NOTES.indexOf(m[1]) + (m[2] === "#" ? 1 : m[2] === "b" ? -1 : 0) + (Number(m[3]) + 1) * 12;
    return { midi, hz: 440 * 2 ** ((midi - 69) / 12) };
  };
  L.noteName = midi => NOTES[midi % 12] + (Math.floor(midi / 12) - 1);

  if (typeof module !== "undefined" && module.exports) module.exports = L; else root.Logic = L;
})(this);
