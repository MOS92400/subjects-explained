const test = require("node:test");
const assert = require("node:assert");
const { QUESTIONS, check } = require("./questions.js");
const good = QUESTIONS.map(q => q.bad === "no" ? "yes" : "no");
test("all good answers give no problem", () => assert.deepStrictEqual(check(good), { done: true, problems: [], open: [] }));
test("a gift has no consideration", () => { const a = [...good]; a[4] = "no"; assert.strictEqual(check(a).problems[0].part, "Consideration"); });
test("pressure is a problem when the answer is yes", () => { const a = [...good]; a[7] = "yes"; assert.strictEqual(check(a).problems[0].part, "Real consent"); });
test("unsure stays open", () => assert.strictEqual(check(["unsure"]).open.length, 1));
