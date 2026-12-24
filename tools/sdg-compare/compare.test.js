const test = require("node:test");
const assert = require("node:assert");
const { INDICATORS, latest, better } = require("./compare.js");
const row = (c, date, value) => ({ countryiso3code: c, date, value });
test("keeps the newest value that exists", () => {
  const a = [{}, [row("EGY", "2023", null), row("DEU", "2023", 9), row("EGY", "2019", 4), row("EGY", "2021", 5)]];
  assert.deepStrictEqual(latest(a, "EGY"), { value: 5, year: 2021 });
  assert.strictEqual(latest(a, "FRA"), null);
  assert.strictEqual(latest([{ message: "error" }], "EGY"), null);
});
test("knows which direction is good", () => {
  const v = x => ({ value: x, year: 2020 });
  assert.strictEqual(better({ up: true }, v(2), v(1)), 0);
  assert.strictEqual(better({ up: false }, v(2), v(1)), 1);
  assert.strictEqual(better({ up: null }, v(2), v(1)), null);
  assert.strictEqual(better({ up: true }, v(2), null), null);
});
test("each indicator is listed once", () => assert.strictEqual(new Set(INDICATORS.map(i => i.code)).size, INDICATORS.length));
