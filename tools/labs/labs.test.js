const test = require("node:test");
const assert = require("node:assert");
const LABS = [...require("./labs.js"), ...require("./labs2.js")];
test("every lab runs with its first values", () => {
  for (const l of LABS) {
    const r = l.run(Object.fromEntries(l.inputs.map(i => [i[0], i[2]])));
    assert.ok(r.big && !/NaN|undefined|Infinity/.test(JSON.stringify([r.big, r.notes, r.table])), l.id); assert.ok(l.next && l.asks, l.id);
  }
});
test("every lab has its own name", () => assert.strictEqual(new Set(LABS.map(l => l.id)).size, LABS.length));
test("empty numbers give a message, not a wrong answer", () => {
  for (const l of LABS) { const keys = l.inputs.filter(i => typeof i[2] === "number" && !["seed", "cost", "rate", "c", "d", "r1", "r2", "wind", "out"].includes(i[0])); if (!keys.length) continue;
    const v = Object.fromEntries(l.inputs.map(i => [i[0], typeof i[2] === "number" ? -1 : i[2]])); assert.throws(() => l.run(v), Error, l.id); }
});
test("each lab is linked from a real subject and from the right part", () => {
  const ALL = require("../../more-subjects.js"), { AREAS } = ALL, page = require("node:fs").readFileSync(__dirname + "/../../index.html", "utf8");
  for (const l of require("./labs2.js")) { const s = ALL.find(x => x.id === l.for); assert.ok(s, l.id); assert.ok(AREAS.find(a => a.id === l.part).groups.includes(s.group), l.id); assert.ok(page.includes(`"${l.for}": [${JSON.stringify(l.name)}, "${l.id}"]`), l.id); }
});
