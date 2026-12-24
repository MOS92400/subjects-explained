// Run with: node --test
const test = require("node:test");
const assert = require("node:assert");
const SUBJECTS = require("./more-subjects.js");
const { calc, DEMOS } = require("./demos.js");
test("every subject is complete", () => {
  assert.strictEqual(new Set(SUBJECTS.map(s => s.id)).size, SUBJECTS.length);
  for (const s of SUBJECTS) {
    for (const k of ["name", "group", "what", "use", "example"]) assert.ok(s[k], s.id + " " + k);
    assert.ok(s.ideas.length >= 3 && s.quiz.length >= 2, s.id);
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
test("every subject belongs to one area", () => {
  for (const s of SUBJECTS) assert.strictEqual(SUBJECTS.AREAS.filter(a => a.groups.includes(s.group)).length, 1, s.id);
  assert.ok(!SUBJECTS.some(s => SUBJECTS.AREAS.some(a => a.id === s.id)));
});
test("numbers used in the short pages", () => {
  assert.strictEqual((0.6 * 12 + 0.4 * 5).toFixed(1), "9.2");
  assert.strictEqual(Math.round(1000 * 1.1 * 0.9), 990);
  assert.strictEqual((1 - 0.99 ** 100).toFixed(2), "0.63");
  assert.strictEqual(20 / 0.8, 25);
  assert.strictEqual(10000 / 200, 50); // 2 cm² is 200 mm²
  assert.strictEqual(Math.sqrt(2 * 1000 * 20 / 4), 100);
  assert.strictEqual(26 ** 2 * 10 ** 2, 67600);
  assert.strictEqual((Math.log(2) / 0.05).toFixed(1), "13.9");
  assert.strictEqual(Math.sqrt(2 * 9.8 * 5).toFixed(1), "9.9");
  assert.strictEqual(2 ** 12, 4096);
  assert.ok(2 ** 30 > 1e9);
  const step = x => (x + 2 / x) / 2;
  assert.strictEqual(step(1.5).toFixed(4), "1.4167");
  assert.strictEqual(step(step(1.5)).toFixed(5), "1.41422");
  let best = 0; // the workshop: 60 hours, 30 pieces
  for (let t = 0; t <= 30; t++) for (let c = 0; t + c <= 30; c++) if (3 * t + c <= 60) best = Math.max(best, 30 * t + 20 * c);
  assert.strictEqual(best, 750);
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
test("script addresses change when the files change", () => {
  // Without this, a browser can mix a new page with old files. If it fails, put the value shown in index.html.
  const fs = require("node:fs"), files = ["subjects.js", "more-subjects.js", "demos.js"];
  const v = require("node:crypto").createHash("sha1").update(files.map(f => fs.readFileSync(__dirname + "/" + f, "utf8")).join("")).digest("hex").slice(0, 8);
  const page = fs.readFileSync(__dirname + "/index.html", "utf8");
  for (const f of files) assert.ok(page.includes(`src="${f}?v=${v}"`), `use ${f}?v=${v}`);
});

test("every linked project points at a real subject", () => {
  const page = require("node:fs").readFileSync(__dirname + "/index.html", "utf8");
  const ids = [...page.matchAll(/^  "([a-z-]+)": \["Project: /gm)].map(m => m[1]);
  assert.strictEqual(ids.length, 15);
  assert.strictEqual(new Set(ids).size, ids.length, "a subject is linked twice");
  for (const id of ids) assert.ok(SUBJECTS.some(s => s.id === id), id);
  // A project is code on GitHub, not a page on the site.
  assert.ok(!/\["Project: [^"]*", site \+/.test(page));
});

test("the built pages are up to date with the subjects", () => {
  const fs = require("node:fs"), path = require("node:path");
  const { page } = require("./build.js");
  const dir = path.join(__dirname, "subject");
  const files = fs.readdirSync(dir);
  assert.strictEqual(files.length, SUBJECTS.length, "run node build.js");
  for (const s of SUBJECTS) {
    const file = path.join(dir, `${s.id}.html`);
    assert.ok(fs.existsSync(file), `${s.id}.html is missing: run node build.js`);
    assert.strictEqual(fs.readFileSync(file, "utf8"), page(s),
      `${s.id}.html is out of date: run node build.js`);
  }
});

test("every subject page can be found by a search engine", () => {
  const fs = require("node:fs");
  const sitemap = fs.readFileSync(__dirname + "/sitemap.xml", "utf8");
  for (const s of SUBJECTS) assert.ok(sitemap.includes(`/subject/${s.id}.html`), s.id);
  const list = fs.readFileSync(__dirname + "/subjects.html", "utf8");
  for (const s of SUBJECTS) assert.ok(list.includes(`subject/${s.id}.html`), s.id);
  const home = fs.readFileSync(__dirname + "/index.html", "utf8");
  for (const tag of ['name="description"', 'rel="canonical"', 'og:title', 'ld+json'])
    assert.ok(home.includes(tag), tag);
});
