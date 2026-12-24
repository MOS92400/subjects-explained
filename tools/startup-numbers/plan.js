// A 24-month cash plan for a small business.
(function (root) {
  "use strict";
  // p: price, cost, fixed (per month), sales (first month), growth (0.1 = 10% a month), cash (at the start)
  function plan(p, months) {
    var rows = [], cash = p.cash, units = p.sales;
    for (var m = 1; m <= (months || 24); m++) {
      var profit = units * (p.price - p.cost) - p.fixed;
      cash += profit;
      rows.push({ month: m, units: units, profit: profit, cash: cash });
      units *= 1 + p.growth;
    }
    var lowest = rows.reduce(function (a, b) { return b.cash < a.cash ? b : a; });
    var first = function (f) { var r = rows.find(f); return r ? r.month : null; };
    return {
      rows: rows,
      breakEvenUnits: p.price > p.cost ? Math.ceil(p.fixed / (p.price - p.cost) - 1e-9) : null,
      firstProfit: first(function (r) { return r.profit > 0; }),
      outOfCash: first(function (r) { return r.cash < 0; }),
      extraCash: Math.max(0, -lowest.cash)
    };
  }
  var api = { plan: plan };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.Plan = api;
})(this);
