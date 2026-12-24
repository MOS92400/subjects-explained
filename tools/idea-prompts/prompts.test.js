const test = require("node:test");
const assert = require("node:assert");
const { PROMPTS, round } = require("./prompts.js");
test("the first letters spell SCAMPER", () => assert.strictEqual(PROMPTS.map(p => p[0][0]).join(""), "SCAMPER"));
test("every prompt uses the thing", () => PROMPTS.forEach(([n, l]) => l.forEach(t => assert.ok(t.includes("{x}"), n))));
test("the thing is written as typed", () => assert.ok(round(" $& tea ", () => 0)[0].text.includes("$& tea")));
test("an empty box gives a chair", () => assert.ok(round("", () => 1)[0].text.includes("a chair")));
