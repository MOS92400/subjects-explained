// Indicators come from the World Bank. up = true when a higher value is better.
(function (root) {
  "use strict";
  var INDICATORS = [
    { goal: "1. No poverty", code: "SI.POV.DDAY", name: "People in extreme poverty", unit: "%", up: false },
    { goal: "3. Good health", code: "SH.DYN.MORT", name: "Children who die before age 5", unit: " per 1,000 births", up: false },
    { goal: "4. Education", code: "SE.PRM.CMPT.ZS", name: "Primary school completion rate", unit: "%", up: true },
    { goal: "5. Gender equality", code: "SG.GEN.PARL.ZS", name: "Seats in parliament held by women", unit: "%", up: true },
    { goal: "6. Clean water", code: "SH.H2O.BASW.ZS", name: "People with basic drinking water", unit: "%", up: true },
    { goal: "7. Energy", code: "EG.ELC.ACCS.ZS", name: "People with electricity", unit: "%", up: true },
    { goal: "8. Decent work", code: "SL.UEM.TOTL.ZS", name: "Unemployment", unit: "%", up: false },
    { goal: "9. Infrastructure", code: "IT.NET.USER.ZS", name: "People who use the internet", unit: "%", up: true },
    { goal: "11. Cities", code: "EN.ATM.PM25.MC.M3", name: "Fine particles in the air (PM2.5)", unit: " µg/m³", up: false },
    { goal: "15. Life on land", code: "AG.LND.FRST.ZS", name: "Land covered by forest", unit: "%", up: null }
  ];
  // The API answers [info, rows]. Keep the newest value for one country.
  function latest(answer, iso3) {
    var rows = Array.isArray(answer) && Array.isArray(answer[1]) ? answer[1] : [];
    return rows.filter(function (r) { return r.countryiso3code === iso3 && r.value !== null; })
      .sort(function (a, b) { return Number(b.date) - Number(a.date); })
      .map(function (r) { return { value: r.value, year: Number(r.date) }; })[0] || null;
  }
  // Returns 0 or 1 for the country that does better, or null when we can't say.
  function better(ind, a, b) {
    if (!a || !b || ind.up === null || a.value === b.value) return null;
    return (a.value > b.value) === ind.up ? 0 : 1;
  }
  var api = { INDICATORS: INDICATORS, latest: latest, better: better };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.SDG = api;
})(this);
