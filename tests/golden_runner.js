// Reads {"states": {...}, "cases": [{"state": "NY", "case": {...}}]} on stdin, prints results as JSON.
const OPC = require("../site/engine.js");
let buf = "";
process.stdin.on("data", (d) => (buf += d));
process.stdin.on("end", () => {
  const { states, cases } = JSON.parse(buf);
  const out = cases.map(({ state, case: c }) => {
    const st = states[state];
    const r = {
      perpetual_care: OPC.perpetualCare(st, c.sales || [], c.interments || 0, c.as_of || null, c.interment_fee ?? null),
      preneed: OPC.preneed(st, c.payments || [], c.as_of || null),
    };
    if (c.fiscal_year_end) {
      r.reports = OPC.reportStatus(st, c.fiscal_year_end, c.as_of, c.filed || {});
      r.checklist = OPC.checklist(st, c.fiscal_year_end, c.as_of);
    }
    return r;
  });
  process.stdout.write(JSON.stringify(out));
});
