const test = require("node:test");
const assert = require("node:assert");
const L = require("./logic.js");
const near = (a, b, e = 1e-6) => assert.ok(Math.abs(a - b) < e, `${a} is not ${b}`);
const jobs = [["A", 0, 5], ["B", 1, 3], ["C", 2, 1]].map(([name, arrive, need]) => ({ name, arrive, need }));

test("three ways to share a processor", () => {
  assert.deepStrictEqual(L.schedule(jobs, "first").waits, [0, 4, 6]);
  assert.deepStrictEqual(L.schedule(jobs, "short").waits, [0, 5, 3]);
  const r = L.schedule(jobs, "turns", 2); // A B C A B A
  assert.strictEqual(r.bars.map(b => b.name).join(""), "ABCABA"); assert.deepStrictEqual(r.waits, [4, 4, 2]);
  assert.strictEqual(L.schedule([{ name: "X", arrive: 5, need: 1 }], "first").bars[0].from, 5);
});
test("Huffman codes", () => {
  const h = L.huffman("ABRACADABRA"); assert.strictEqual(h.bits, 23);
  assert.ok(h.bits >= h.entropy * h.total);
  for (const a of h.codes) for (const b of h.codes) if (a !== b) assert.ok(!b.code.startsWith(a.code));
  assert.strictEqual(L.huffman("aaaa").bits, 4); assert.strictEqual(L.huffman("").bits, 0);
});
test("sensor battery", () => { const b = L.battery(1000, 20, 1, 10, 1000); near(b.avg, 0.02999); near(b.days, 800 / 0.02999 / 24); });
test("genetic algorithm improves and keeps every city once", () => {
  const c = Array.from({ length: 12 }, (_, i) => [Math.cos(i * Math.PI / 6), Math.sin(i * Math.PI / 6)]), r = L.evolve(c, 200, 1);
  assert.deepStrictEqual([...r.best.o].sort((a, b) => a - b), c.map((_, i) => i)); assert.ok(r.best.d < r.first.d);
  near(r.best.d, 24 * Math.sin(Math.PI / 12), 1e-9); // the best trip around a circle
  assert.ok(r.history.every((d, i) => !i || d <= r.history[i - 1]));
});
test("linear program", () => {
  const r = L.linear(30, 20, [[3, 1, 60], [1, 1, 30]]); near(r.best.x, 15); near(r.best.y, 15); near(r.best.value, 750);
  assert.strictEqual(L.linear(1, 1, [[1, 0, 5]]).status, "endless");
  assert.strictEqual(L.linear(0, -1, [[1, 0, 5]]).status, "ok");
  assert.strictEqual(L.linear(1, 1, [[1, 1, -5]]).status, "none");
});
test("cooling", () => { const p = L.cooling(90, 20, 0.1, 1, 10); near(p[1].euler, 83); near(p[10].exact, 20 + 70 / Math.E); assert.ok(p[10].euler < p[10].exact); });
test("sample size", () => { assert.strictEqual(L.sample(0.05, 1.96), 385); assert.strictEqual(L.sample(0.05, 1.96, 1000), 278); });
test("wall", () => { const w = L.wall([{ thick: 0.2, k: 0.5 }], 10, 20, 0); near(w.R, 0.57); near(w.heat, 200 / 0.57); near(w.temps[1] - 0, 20 / 0.57 * 0.04); });
test("river", () => {
  const r = L.river(20, 1, 0.3, 0.6), t = Math.log(2 * (1 - 1 * 0.3 / (0.3 * 20))) / 0.3; near(r.low.t, t, 0.06);
  assert.ok(Math.abs(L.river(20, 1, 0.5, 0.5).low.oxygen - L.river(20, 1, 0.5, 0.5001).low.oxygen) < 0.01);
});
test("DNA", () => {
  assert.strictEqual(L.translate("ccATGGCCTTTTAAgg").protein, "MAF"); assert.ok(L.translate("ATGGCCTAA").stop);
  assert.deepStrictEqual(["TGG", "TGA", "AAA", "GGG", "CAT"].map(L.codon), ["W", "*", "K", "G", "H"]); assert.throws(() => L.translate("ATX"));
});
test("cross", () => { const c = L.cross("Aa", "Aa"); assert.deepStrictEqual([c.AA, c.Aa, c.aa], [0.25, 0.5, 0.25]); assert.strictEqual(L.cross("AA", "aa").Aa, 1); });
test("neuron", () => {
  assert.strictEqual(L.neuron(1.4).spikes, 0); // 10 x 1.4 = 14 mV, below the 15 mV needed
  const gap = 10 * Math.log(20 / 5) + 2; near(L.neuron(2, 1000).rate, 1000 / gap, 3);
});
test("project value", () => {
  const p = L.project(1000, [0, 1210], 0.1); near(p.npv, 0); near(p.irr, 0.1); near(L.project(1000, [500, 500, 500], 0).back, 2);
  assert.strictEqual(L.project(1000, [100], 0.1).back, null);
});
test("stock", () => { const s = L.stock(1000, 20, 4, 7, 10); near(s.q, 100); near(s.cost, 400); near(s.reorder, 7000 / 365 + 10); });
test("photo and music", () => {
  near(L.exposure(1 / 100, 4, 100, 8, 400), 1 / 100); near(L.note("A4").hz, 440); near(L.note("C4").hz, 261.626, 0.001);
  assert.strictEqual(L.note("Bb3").midi, L.note("A#3").midi); assert.strictEqual(L.noteName(60), "C4");
});
