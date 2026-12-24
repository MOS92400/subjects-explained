const test = require("node:test");
const assert = require("node:assert");
const { plan } = require("./plan.js");
const p = { price: 50, cost: 30, fixed: 1000, sales: 25, growth: 1, cash: 400 };
test("sales double each month", () => {
  const r = plan(p, 3); // units 25, 50, 100 -> profit -500, 0, 1000
  assert.deepStrictEqual(r.rows.map(x => x.cash), [-100, -100, 900]);
  assert.deepStrictEqual([r.breakEvenUnits, r.firstProfit, r.outOfCash, r.extraCash], [50, 3, 1, 100]);
});
test("price below cost never breaks even", () => {
  const r = plan({ ...p, price: 20 });
  assert.strictEqual(r.breakEvenUnits, null); assert.strictEqual(r.firstProfit, null);
});
test("enough cash", () => assert.strictEqual(plan({ ...p, cash: 5000 }).outOfCash, null));
