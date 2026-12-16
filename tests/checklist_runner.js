// Reads {"states": {...}, "coverage": {...}, "cases": [{state, role, as_of, fye}]} on stdin, prints cards as JSON.
const L = require("../site/checklist.js");
let buf = "";
process.stdin.on("data", (d) => (buf += d));
process.stdin.on("end", () => {
  const { states, coverage, cases } = JSON.parse(buf);
  const out = cases.map((c) => L[c.fn || "card"](states[c.state], c.role, {
    asOf: c.as_of, fye: c.fye, coverage: coverage.states[c.state], labels: coverage.labels }));
  process.stdout.write(JSON.stringify(out));
});
