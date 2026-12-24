const test = require("node:test");
const assert = require("node:assert");
const LABS = require("./labs.js");
test("every lab runs with its first values", () => {
  for (const l of LABS) {
    const r = l.run(Object.fromEntries(l.inputs.map(i => [i[0], i[2]])));
    assert.ok(r.big && !/NaN|undefined|Infinity/.test(JSON.stringify([r.big, r.notes, r.table])), l.id); assert.ok(l.next && l.asks, l.id);
  }
});
test("empty numbers give a message, not a wrong answer", () => {
  for (const l of LABS) { const keys = l.inputs.filter(i => typeof i[2] === "number" && !["seed", "cost", "rate", "c", "d"].includes(i[0])); if (!keys.length) continue;
    const v = Object.fromEntries(l.inputs.map(i => [i[0], typeof i[2] === "number" ? -1 : i[2]])); assert.throws(() => l.run(v), Error, l.id); }
});
