// Run with: node --test
const test = require("node:test");
const assert = require("node:assert");
const SUBJECTS = require("./subjects.js");
const { calc, DEMOS } = require("./demos.js");
test("every subject is complete", () => {
  assert.strictEqual(new Set(SUBJECTS.map(s => s.id)).size, SUBJECTS.length);
  for (const s of SUBJECTS) {
    for (const k of ["name", "group", "what", "use", "example"]) assert.ok(s[k], s.id + " " + k);
    assert.ok(s.ideas.length >= 4 && s.quiz.length === 3, s.id);
    for (const [q, a, right, why] of s.quiz) assert.ok(q && why && a[right] && new Set(a).size === a.length, q);
    if (s.demo) assert.ok(DEMOS[s.demo], s.demo);
  }
});
test("numbers used in the examples", () => {
  assert.strictEqual(40 * 20 - 20 ** 2, 400);
  assert.strictEqual(Math.round(90 / (90 + 0.05 * 9900) * 100), 15);
  assert.strictEqual(calc.breakeven(10000, 50, 30), 500);
  assert.strictEqual((9 * Math.SQRT2).toFixed(1), "12.7");
});
test("demo math", () => {
  assert.strictEqual(calc.det([1, 2, 2, 4]), 0);
  assert.deepStrictEqual(calc.apply([0, -1, 1, 0], [1, 0]), [0, 1]);
  assert.strictEqual(calc.breakeven(10, 5, 5), null);
  assert.strictEqual(calc.breakeven(10, 5, 2), 4);
  assert.ok(Math.abs(calc.ripple(0.2, 50, 0.001) - 2) < 1e-9);
});
test("search prefers the rare word", () => {
  const s = calc.search(["the cat", "the dog", "the the"], "the dog");
  assert.strictEqual(s.indexOf(Math.max(...s)), 1);
  assert.strictEqual(s[2], 0);
});
