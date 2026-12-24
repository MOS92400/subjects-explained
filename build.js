// Builds a real HTML page for every subject, plus the sitemap.
// A search engine reads these without running any JavaScript, which is the
// whole point: the site is found by what it says, not by what it draws.
const fs = require("fs");
const path = require("path");

const ALL = require("./more-subjects.js");
const { AREAS } = ALL;
const SITE = "https://mos92400.github.io/subjects-explained";
const OUT = path.join(__dirname, "subject");

const escape = s => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;")
  .replace(/>/g, "&gt;").replace(/"/g, "&quot;");

function page(s) {
  const area = AREAS.find(a => a.groups.includes(s.group));
  const summary = `${s.what} What it is for: ${s.use}`;
  const words = [s.name.toLowerCase(), s.group.toLowerCase(), "explained",
                 "what is it for", "university subject", "simple english",
                 ...s.ideas.map(i => i[0].toLowerCase())];
  const data = {
    "@context": "https://schema.org",
    "@type": "LearningResource",
    name: `${s.name}, explained`,
    description: summary,
    inLanguage: "en",
    educationalLevel: "university",
    learningResourceType: "explanation",
    about: s.name,
    teaches: s.ideas.map(i => i[0]),
    isPartOf: { "@type": "Collection", name: "Subjects explained", url: SITE + "/" },
    url: `${SITE}/subject/${s.id}.html`,
  };
  return `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${escape(s.name)}, explained: what it is and what it is for</title>
<meta name="description" content="${escape(summary.slice(0, 300))}">
<meta name="keywords" content="${escape(words.join(", "))}">
<link rel="canonical" href="${SITE}/subject/${s.id}.html">
<meta property="og:type" content="article">
<meta property="og:title" content="${escape(s.name)}, explained">
<meta property="og:description" content="${escape(summary.slice(0, 200))}">
<meta property="og:url" content="${SITE}/subject/${s.id}.html">
<meta name="twitter:card" content="summary">
<script type="application/ld+json">${JSON.stringify(data)}</script>
<style>
:root{--bg:#f7f5fb;--card:#fff;--ink:#211c33;--soft:#655e7c;--line:#dad4e8;--main:#5a37b8}
@media (prefers-color-scheme:dark){:root{--bg:#15121f;--card:#201b2e;--ink:#efecf8;--soft:#aea6c6;--line:#3c3552;--main:#b9a1ff}}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 system-ui,sans-serif}
main{max-width:760px;margin:auto;padding:24px 16px 60px}
h1{font-size:1.8rem;line-height:1.2;margin:8px 0}h2{font-size:1.15rem;margin:24px 0 8px}
a{color:var(--main)}.soft{color:var(--soft)}dt{font-weight:700}dd{margin:0 0 10px}
.box{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:14px;margin:10px 0}
</style>
</head>
<body>
<main>
<p><a href="../index.html">All 136 subjects</a> &rsaquo; <a href="../index.html#${area.id}">${escape(area.name)}</a> &rsaquo; ${escape(s.group)}</p>
<h1>${escape(s.name)}, explained</h1>
<p>${escape(s.what)}</p>
<h2>What it is for</h2>
<p>${escape(s.use)}</p>
<h2>Main ideas</h2>
<dl>
${s.ideas.map(([t, d]) => `<dt>${escape(t)}</dt><dd>${escape(d)}</dd>`).join("\n")}
</dl>
<h2>Example</h2>
<p class="box">${escape(s.example)}</p>
<h2>Test yourself</h2>
<p class="soft">This page is the plain version. The <a href="../index.html#${s.id}">interactive page</a> has the quiz, and some subjects have a small project you can run.</p>
<p><a href="../index.html">Back to all subjects</a></p>
</main>
</body>
</html>
`;
}

function run() {
  fs.mkdirSync(OUT, { recursive: true });
  for (const file of fs.readdirSync(OUT)) fs.unlinkSync(path.join(OUT, file));
  for (const s of ALL) fs.writeFileSync(path.join(OUT, `${s.id}.html`), page(s));

  const urls = [`${SITE}/`, `${SITE}/tools/labs/`,
                ...["startup-numbers", "sdg-compare", "contract-check", "idea-prompts"]
                  .map(t => `${SITE}/tools/${t}/`),
                ...ALL.map(s => `${SITE}/subject/${s.id}.html`)];
  fs.writeFileSync(path.join(__dirname, "sitemap.xml"),
    `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n` +
    urls.map(u => `  <url><loc>${u}</loc></url>`).join("\n") + "\n</urlset>\n");

  fs.writeFileSync(path.join(__dirname, "robots.txt"),
    `User-agent: *\nAllow: /\nSitemap: ${SITE}/sitemap.xml\n`);

  const byArea = AREAS.map(a => {
    const subjects = ALL.filter(s => a.groups.includes(s.group));
    return `<h2>${escape(a.name)}</h2>\n<ul>\n` + subjects.map(s =>
      `<li><a href="subject/${s.id}.html">${escape(s.name)}</a>: ${escape(s.what)}</li>`)
      .join("\n") + "\n</ul>";
  }).join("\n");
  fs.writeFileSync(path.join(__dirname, "subjects.html"), `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>All ${ALL.length} university subjects, explained in simple English</title>
<meta name="description" content="A plain list of ${ALL.length} university subjects with one line each: marketing, finance, logistics, programming, machine learning, physics, chemistry, biology and more. Each links to a short page saying what the subject is and what it is for.">
<link rel="canonical" href="${SITE}/subjects.html">
<style>body{margin:0;background:#f7f5fb;color:#211c33;font:17px/1.6 system-ui,sans-serif}
@media (prefers-color-scheme:dark){body{background:#15121f;color:#efecf8}}
main{max-width:760px;margin:auto;padding:24px 16px 60px}a{color:#5a37b8}
@media (prefers-color-scheme:dark){a{color:#b9a1ff}}li{margin-bottom:8px}</style>
</head>
<body>
<main>
<h1>All ${ALL.length} subjects</h1>
<p>One page for each, in simple English: what it is, what it is for, the main ideas, an example and a quiz. <a href="index.html">The interactive version is here</a>.</p>
${byArea}
</main>
</body>
</html>
`);
  return ALL.length;
}

if (require.main === module) console.log(`${run()} subject pages, a sitemap and robots.txt`);
module.exports = { run, page };
