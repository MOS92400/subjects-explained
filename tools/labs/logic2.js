// More math for the labs. Adds to the functions of logic.js.
(function (L) {
  "use strict";
  // Chance that a normal value is below z (Abramowitz and Stegun 26.2.17).
  L.normal = z => { const t = 1 / (1 + 0.2316419 * Math.abs(z)), p = Math.exp(-z * z / 2) / Math.sqrt(2 * Math.PI) * t * (0.319381530 + t * (-0.356563782 + t * (1.781477937 + t * (-1.821255978 + t * 1.330274429)))); return z > 0 ? 1 - p : p; };
  L.abtest = (n1, x1, n2, x2) => { const p1 = x1 / n1, p2 = x2 / n2, p = (x1 + x2) / (n1 + n2), se = Math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2)), z = se ? (p2 - p1) / se : 0; return { p1, p2, chance: 2 * L.normal(-Math.abs(z)) }; };
  L.bond = (face, coupon, market, years) => { let v = 0; for (let y = 1; y <= years; y++) v += face * coupon / (1 + market) ** y; return v + face / (1 + market) ** years; };
  L.loan = (amount, yearly, months) => { const r = yearly / 12, pay = r ? amount * r / (1 - (1 + r) ** -months) : amount / months; let left = amount; const pts = [[0, amount]]; for (let m = 1; m <= months; m++) { left = Math.max(0, left * (1 + r) - pay); pts.push([m, left]); } return { pay, interest: pay * months - amount, pts }; };
  L.mix = (w, r1, s1, r2, s2, corr) => ({ gain: w * r1 + (1 - w) * r2, risk: Math.sqrt(Math.max(0, (w * s1) ** 2 + ((1 - w) * s2) ** 2 + 2 * w * (1 - w) * s1 * s2 * corr)) });
  // Buyers want a - bP. Sellers offer c + dP and pay the tax t on each unit.
  L.market = (a, b, c, d, t) => { const buyer = (a - c + d * t) / (b + d), q = a - b * buyer; return { buyer, seller: buyer - t, q, share: d / (b + d) }; };
  L.center = places => { const w = places.reduce((s, p) => s + p[2], 0); return { x: places.reduce((s, p) => s + p[0] * p[2], 0) / w, y: places.reduce((s, p) => s + p[1] * p[2], 0) / w }; };
  L.plans = (demand, hold, change) => {
    const mean = demand.reduce((a, b) => a + b, 0) / demand.length; let stock = 0, low = 0; const run = demand.map(d => { stock += mean - d; low = Math.min(low, stock); return stock; });
    const stocks = run.map(s => s - low), level = stocks.reduce((a, b) => a + b, 0) * hold, chase = demand.slice(1).reduce((s, d, i) => s + Math.abs(d - demand[i]), 0) * change;
    return { mean, start: 0 - low, stocks, level, chase };
  };
  // Random arrivals and service, one desk. Rates are per hour, waits in minutes.
  L.queue = (arrive, serve, people, seed) => { const r = L.random(seed), gap = rate => -Math.log(1 - r()) / rate * 60; let t = 0, free = 0, sum = 0, most = 0; const pts = []; for (let i = 0; i < people; i++) { t += gap(arrive); const start = Math.max(t, free), w = start - t; free = start + gap(serve); sum += w; most = Math.max(most, w); pts.push([i + 1, w]); } return { average: sum / people, most, pts }; };
  L.reading = text => {
    const words = text.match(/[A-Za-z']+/g) || [], sentences = Math.max(1, (text.match(/[.!?]+(\s|$)/g) || []).length);
    const syl = w => { w = w.toLowerCase().replace(/[^a-z]/g, "").replace(/(?:[^laeiouy]es|[^aeiouytd]ed|[^laeiouy]e)$/, m => m[0]); return Math.max(1, (w.match(/[aeiouy]+/g) || []).length); };
    const n = words.length, s = words.reduce((a, w) => a + syl(w), 0); return { words: n, sentences, ease: n ? 206.835 - 1.015 * n / sentences - 84.6 * s / n : 0, long: [...new Set(words.filter(w => syl(w) >= 4).map(w => w.toLowerCase()))] };
  };
  // Truth table. Words: not, and, or, if (written ->). Letters are statements.
  L.truth = text => {
    const tokens = text.replace(/->/g, " > ").match(/[A-Za-z]+|[()>]|\S/g) || [], names = []; let i = 0;
    const fail = () => { throw new Error("Write something like (P and not Q) -> R."); }, is = w => (tokens[i] || "").toLowerCase() === w && ++i > 0;
    const then = () => { const a = or(); if (is(">")) { const b = then(); return v => !a(v) || b(v); } return a; };
    const or = () => { let a = and(); while (is("or")) { const x = a, b = and(); a = v => x(v) || b(v); } return a; };
    const and = () => { let a = not(); while (is("and")) { const x = a, b = not(); a = v => x(v) && b(v); } return a; };
    const not = () => { if (is("not")) { const a = not(); return v => !a(v); } if (is("(")) { const a = then(); if (!is(")")) fail(); return a; } const w = tokens[i++]; if (!w || !/^[A-Za-z]$/.test(w)) fail(); const n = w.toUpperCase(); if (!names.includes(n)) names.push(n); return v => v[n]; };
    const f = then(); if (i < tokens.length) fail(); if (names.length > 4) throw new Error("Use four letters at most."); names.sort();
    const rows = Array.from({ length: 2 ** names.length }, (_, k) => { const v = Object.fromEntries(names.map((n, j) => [n, !(k >> names.length - 1 - j & 1)])); return [...names.map(n => v[n]), f(v)]; });
    return { names, rows, always: rows.every(r => r[r.length - 1]), never: rows.every(r => !r[r.length - 1]) };
  };
  L.transfer = (mb, mbps, latency, trips) => ({ data: mb * 8 / mbps, wait: latency / 1000 * trips });
  L.guesses = (letters, length, perSecond) => { const all = letters ** length; return { bits: length * Math.log2(letters), seconds: all / 2 / perSecond }; };
  L.confusion = (tp, fp, fn, tn) => { const d = (a, b) => b ? a / b : null, precision = d(tp, tp + fp), recall = d(tp, tp + fn); return { accuracy: d(tp + tn, tp + fp + fn + tn), precision, recall, f1: precision + recall ? 2 * precision * recall / (precision + recall) : null }; };
  L.air = (v, area, cd, wind = 0) => { const rel = v + wind, force = 0.5 * 1.225 * cd * area * rel * Math.abs(rel); return { force, power: force * v }; };
  L.throwBall = (v, angle, h, g) => { const a = angle * Math.PI / 180, vx = v * Math.cos(a), vy = v * Math.sin(a), t = (vy + Math.sqrt(vy * vy + 2 * g * h)) / g; return { time: t, far: vx * t, high: h + Math.max(0, vy) ** 2 / (2 * g), pts: Array.from({ length: 41 }, (_, i) => { const s = t * i / 40; return [vx * s, Math.max(0, h + vy * s - g * s * s / 2)]; }) }; };
  // Simple beam, load in the middle. Sizes in m, load in N, stiffness E in Pa.
  L.beam = (load, span, wide, high, E) => { const I = wide * high ** 3 / 12; return { sag: load * span ** 3 / (48 * E * I), stress: load * span / 4 * (high / 2) / I }; };
  L.growth = (start, every, hours, limit) => Array.from({ length: 61 }, (_, i) => { const t = hours * i / 60, free = start * 2 ** (t * 60 / every); return [t, limit ? limit * free / (limit + free - start) : free]; });
  L.check = (sick, finds, clears) => { const tp = sick * finds, fp = (1 - sick) * (1 - clears), fn = sick * (1 - finds), tn = (1 - sick) * clears; return { positive: tp + fp ? tp / (tp + fp) : null, negative: tn + fn ? tn / (tn + fn) : null, tp, fp, fn, tn }; };
  L.alias = (f, rate) => Math.abs(f - rate * Math.round(f / rate));
  // Heater that corrects the room. P: strength now, I: strength of the memory.
  L.heater = (goal, out, P, I) => { let T = out, sum = 0; const pts = [], dt = 0.1; for (let i = 0; i <= 1200; i++) { const e = goal - T, want = P * e + I * sum, u = Math.min(100, Math.max(0, want)); if (want === u || e * (want - u) < 0) sum += e * dt; if (i % 6 === 0) pts.push([i * dt, T]); T += dt * (0.05 * u - 0.1 * (T - out)); } return pts; };
  L.base = (text, from) => { const s = text.trim().toLowerCase(); if (!s || [...s].some(c => { const d = parseInt(c, 36); return !(d < from); })) throw new Error(`This is not a whole number in base ${from}.`); const n = [...s].reduce((a, c) => a * BigInt(from) + BigInt(parseInt(c, 36)), 0n); return { ten: n.toString(), two: n.toString(2), sixteen: n.toString(16).toUpperCase() }; };
  if (typeof module !== "undefined" && module.exports) module.exports = L;
})(typeof require !== "undefined" ? require("./logic.js") : Logic);
