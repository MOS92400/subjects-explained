// Small interactive demos. calc holds the math so it can be tested with Node.
const calc = {
  slope: x => ({ y: x * x, slope: 2 * x }),
  apply: (m, [x, y]) => [m[0] * x + m[1] * y, m[2] * x + m[3] * y],
  det: m => m[0] * m[3] - m[1] * m[2],
  breakeven: (fixed, price, cost) => price > cost && fixed >= 0 ? Math.ceil(fixed / (price - cost) - 1e-9) : null,
  // Ripple estimate for a full bridge: V = I / (2 f C), current in A and capacitor in F.
  ripple: (i, f, c) => i / (2 * f * c),
  words: t => t.toLowerCase().match(/[a-z]+/g) || [],
  // TF-IDF score of each document for a query.
  search(docs, query) {
    const all = docs.map(calc.words);
    return docs.map((_, i) => [...new Set(calc.words(query))].reduce((sum, w) => {
      const tf = all[i].filter(x => x === w).length / all[i].length, df = all.filter(d => d.includes(w)).length;
      return sum + (df ? tf * Math.log(docs.length / df) : 0);
    }, 0));
  }
};
const field = (label, value, on, attrs = {}) => {
  const l = document.createElement("label"), i = document.createElement("input");
  Object.assign(i, { type: "number", step: "any", value }, attrs); i.oninput = on; l.append(label, i); l.input = i; return l;
};
const text = (tag = "p") => { const n = document.createElement(tag); n.setAttribute("aria-live", "polite"); return n; };
const DOCS = ["Cats sleep most of the day and hunt at night", "Dogs need a walk every day", "The solar system has eight planets", "Solar panels turn light into power during the day"];
const DEMOS = {
  slope(box) {
    const out = text(), pic = document.createElement("div"), x = field("Move the point: x", 1, draw, { type: "range", min: -3, max: 3, step: 0.1 });
    function draw() {
      const v = Number(x.input.value), { y, slope } = calc.slope(v), px = a => 150 + a * 45, py = b => 190 - b * 18;
      const pts = Array.from({ length: 61 }, (_, i) => -3 + i / 10).map(a => px(a) + "," + py(a * a)).join(" ");
      pic.innerHTML = `<svg viewBox="0 0 300 210" role="img" aria-label="The curve y = x squared and its tangent"><line x1="0" x2="300" y1="190" y2="190" stroke="var(--line)"/><polyline points="${pts}" fill="none" stroke="var(--soft)" stroke-width="2"/><line x1="${px(v - 1)}" y1="${py(y - slope)}" x2="${px(v + 1)}" y2="${py(y + slope)}" stroke="var(--main)" stroke-width="3"/><circle cx="${px(v)}" cy="${py(y)}" r="5" fill="var(--main)"/></svg>`;
      out.textContent = `At x = ${v.toFixed(1)}, y = ${y.toFixed(2)} and the slope is ${slope.toFixed(1)}.`;
    }
    box.append(x, pic, out); draw();
  },
  coins(box) {
    const out = text(); let n = 0, heads = 0; out.textContent = "Flip coins and watch the share of heads move toward 50%.";
    const bar = document.createElement("div"); bar.className = "bar";
    for (const k of [1, 10, 1000]) { const b = document.createElement("button"); b.type = "button"; b.textContent = `Flip ${k}`; b.onclick = () => { for (let i = 0; i < k; i++) { n++; heads += Math.random() < 0.5; } out.textContent = `${heads} heads out of ${n} flips: ${(heads / n * 100).toFixed(1)}%`; }; bar.append(b); }
    box.append(bar, out);
  },
  matrix(box) {
    const out = text(), pic = document.createElement("div"), f = [1, 0.5, 0, 1].map((v, i) => field(["Row 1, a", "Row 1, b", "Row 2, c", "Row 2, d"][i], v, draw, { step: 0.5 }));
    function draw() {
      const m = f.map(l => Math.max(-3, Math.min(3, Number(l.input.value) || 0))), p = ([x, y]) => (150 + x * 40) + "," + (130 - y * 40), sq = [[0, 0], [1, 0], [1, 1], [0, 1]];
      pic.innerHTML = `<svg viewBox="0 0 300 260" role="img" aria-label="A square before and after the matrix"><path d="M0 130H300M150 0V260" stroke="var(--line)"/><polygon points="${sq.map(p).join(" ")}" fill="none" stroke="var(--soft)" stroke-width="2" stroke-dasharray="5"/><polygon points="${sq.map(v => p(calc.apply(m, v))).join(" ")}" fill="var(--main)" fill-opacity=".3" stroke="var(--main)" stroke-width="2"/></svg>`;
      out.textContent = `Determinant: ${+calc.det(m).toFixed(2)}. The area of the square is multiplied by ${+Math.abs(calc.det(m)).toFixed(2)}. Values stay between -3 and 3.`;
    }
    const g = document.createElement("div"); g.className = "fields"; g.append(...f); box.append(g, pic, out); draw();
  },
  search(box) {
    const list = text("ol"), q = field("Search four small documents", "solar day", draw, { type: "text" });
    function draw() { const s = calc.search(DOCS, q.input.value); list.replaceChildren(...DOCS.map((d, i) => [s[i], d]).sort((a, b) => b[0] - a[0]).map(([v, d]) => { const li = document.createElement("li"); li.textContent = `${d} (score ${v.toFixed(3)})`; return li; })); }
    box.append(q, list); draw();
  },
  game(box) {
    const out = text(), bar = document.createElement("div"); bar.className = "bar"; let last = true, me = 0, you = 0, n = 0;
    out.textContent = "Two players choose at the same time. Both cooperate: 3 points each. Both betray: 1 each. One betrays: 5 for the traitor, 0 for the other. Your opponent starts nice, then copies your last move.";
    [["Cooperate", true], ["Betray", false]].forEach(([t, c]) => { const b = document.createElement("button"); b.type = "button"; b.textContent = t; b.onclick = () => { const o = last; you += c ? (o ? 3 : 0) : (o ? 5 : 1); me += o ? (c ? 3 : 0) : (c ? 5 : 1); last = c; n++; out.textContent = `Round ${n}: your opponent ${o ? "cooperated" : "betrayed"}. You have ${you}, your opponent has ${me}. Always cooperating would give you ${3 * n}.`; }; bar.append(b); });
    box.append(bar, out);
  },
  breakeven(box) {
    const out = text(), f = [["Fixed costs per month", 10000], ["Price", 50], ["Cost of one unit", 30]].map(([l, v]) => field(l, v, draw, { min: 0 })), g = document.createElement("div");
    function draw() { const u = calc.breakeven(...f.map(l => Number(l.input.value))); out.textContent = u === null ? "The price must be higher than the cost of one unit." : `You need ${u.toLocaleString("en")} sales a month to break even.`; }
    g.className = "fields"; g.append(...f); box.append(g, out); draw();
  },
  ripple(box) {
    const out = text(), f = [["Load current (mA)", 200], ["Mains frequency (Hz)", 50], ["Capacitor (µF)", 1000]].map(([l, v]) => field(l, v, draw, { min: 0 })), g = document.createElement("div");
    function draw() { const [i, h, c] = f.map(l => Number(l.input.value)); out.textContent = i > 0 && h > 0 && c > 0 ? `Ripple of about ${calc.ripple(i / 1000, h, c / 1e6).toFixed(2)} V with a full bridge. This estimate, I / (2 f C), is good when the ripple is small.` : "Enter values above 0."; }
    g.className = "fields"; g.append(...f); box.append(g, out); draw();
  }
};
if (typeof module !== "undefined") module.exports = { calc, DEMOS };
