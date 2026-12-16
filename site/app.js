/* Open Perpetual Care site. Reads data.json (built by scripts/build_site.py) and runs engine.js in the browser. */
"use strict";
const $ = (s, el = document) => el.querySelector(s);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const srcLabel = (u) => (/^https?:\/\/[a-z]+\.public\.law\//i.test(u) ? "source (unofficial reprint)" : /raw\.githubusercontent\.com\/DCCouncil\//i.test(u) ? "source (DC Council open data)" : "source");
const link = (u, t) => (u && /^https?:\/\//i.test(u) ? `<a href="${esc(u)}" target="_blank" rel="noopener">${esc(t || srcLabel(u))}</a>` : "");
const vpill = (v) => (v ? '<span class="pill ok">✓ verified</span>' : '<span class="pill warn">unverified</span>');
const STATUS = { required: "Required", partial: "Partial", none: "No state rule", unknown: "Not found yet" };
const ITEMS = ["ground", "crypt", "niche", "scattering"];
const LINES = ["services", "merchandise", "cash_advance", "outer_burial_container", "cemetery_merchandise", "cemetery_services"];
let DATA = null;
let current = "NY";

function level(st) {
  const a = st.perpetual_care, b = st.preneed;
  const relevant = [a, b].filter((x) => x.status === "required" || x.status === "partial");
  if (relevant.length && relevant.every((x) => x.verified)) return "v";
  if (relevant.some((x) => x.verified)) return "p";
  return "n";
}

function countRules(st) {
  let n = 0, v = 0;
  for (const sec of ["perpetual_care", "preneed"]) {
    const s = st[sec];
    for (const r of [...(s.deposits || []), ...(s.trust_rules || []), ...(s.reports || []), ...(s.penalties || [])]) { n++; if (r.verified) v++; }
  }
  return [n, v];
}

function renderTiles() {
  const sts = Object.values(DATA.states);
  let rules = 0, ver = 0;
  sts.forEach((s) => { const [n, v] = countRules(s); rules += n; ver += v; });
  const pc = sts.filter((s) => ["required", "partial"].includes(s.perpetual_care.status)).length;
  const pn = sts.filter((s) => ["required", "partial"].includes(s.preneed.status)).length;
  $("#tiles").innerHTML = [
    [sts.length, "states and DC covered"], [pc, "with a perpetual care trust rule"], [pn, "with a pre-need trust rule"],
    [rules, "rules on file"], [`${Math.round((100 * ver) / Math.max(rules, 1))}%`, "of those rules checked against the statute (see each state for open points)"],
  ].map(([n, l]) => `<div class="tile"><div class="n">${n}</div><div class="l">${l}</div></div>`).join("");
}

function renderBeta() {
  const c = DATA.coverage;
  if (!c) return;
  const t = c.totals;
  $("#beta-text").innerHTML = `${c.percent_filled}% of the rule fields we track are filled and checked against the statute (${t.filled} of ${c.fields}). `
    + `${c.states_ready.length} of 51 have the core numbers checked: deposit rates and deadlines for perpetual care and pre-need. `
    + `${t["not researched"]} fields aren't researched yet. `
    + (c.start_dates ? `Start dates: ${c.start_dates.percent_known}% of rules have a confirmed date the law took effect (${c.start_dates.known} of ${c.start_dates.rules}). `
      + `The rest show the date we last read them in force.` : "");
}

function renderGrid() {
  $("#grid").innerHTML = Object.keys(DATA.states).sort().map((c) => {
    const s = DATA.states[c];
    return `<button class="st${c === current ? " on" : ""}" data-c="${c}"><b><span class="dot ${level(s)}"></span>${c}</b><small>${esc(s.name)}</small></button>`;
  }).join("");
  $("#grid").onclick = (e) => { const b = e.target.closest(".st"); if (b) select(b.dataset.c, true); };
}

function deadlineText(dl) {
  if (!dl) return "Not captured";
  const list = Array.isArray(dl) ? dl : [dl];
  return list.map((d) => `${esc(d.text)} ${vpill(d.verified)} ${link(d.source)}`).join("<br>");
}

function section(st, key, title) {
  const s = st[key];
  if (s.status === "none" || s.status === "unknown")
    return `<div class="card"><h3>${title}</h3><p><span class="pill mut">${STATUS[s.status]}</span></p><p class="muted">${esc(s.notes || "")}</p></div>`;
  const rules = key === "perpetual_care" ? s.deposits || [] : s.trust_rules || [];
  const rows = rules.map((r) => {
    const when = r.effective_from || r.effective_to ? `<br><small class="muted">${esc(r.effective_from || "…")} to ${esc(r.effective_to || "now")}</small>` : "";
    return `<tr><td>${esc(r.item || r.line)}</td><td>${esc(r.description)}${when}</td><td>${vpill(r.verified)}<br>${link(r.source)}</td></tr>`;
  }).join("");
  const reports = (s.reports || []).map((r) => `<li>${esc(r.name)}: ${esc(r.due.text)}${r.cpa_audit ? ` <span class="muted">CPA: ${esc(r.cpa_audit)}</span>` : ""} ${vpill(r.verified)} ${link(r.form_url, "form")} ${link(r.source)}</li>`).join("");
  const pens = (s.penalties || []).map((p) => `<li>${esc(p.text)} ${vpill(p.verified)} ${link(p.source)}</li>`).join("");
  const stat = (s.statutes || []).map((x) => `${link(x.url, x.cite) || esc(x.cite)} ${x.verified ? "✓" : ""}`).join("<br>");
  return `<div class="card"><h3>${title} <span class="pill ${s.status === "required" ? "ok" : "warn"}">${STATUS[s.status]}</span> ${vpill(s.verified)}</h3>
    <dl class="kv">
      <dt>Regulator</dt><dd>${s.regulator ? link(s.regulator.url, s.regulator.name) || esc(s.regulator.name) : "None named"}</dd>
      <dt>Law</dt><dd>${stat || "Not captured"}</dd>
      ${s.applies_to ? `<dt>Applies to</dt><dd>${esc(s.applies_to)}</dd>` : ""}
      ${s.exemptions && s.exemptions.length ? `<dt>Exempt</dt><dd>${s.exemptions.map(esc).join("; ")}</dd>` : ""}
      ${s.minimum_fund ? `<dt>Minimum fund</dt><dd>${esc(s.minimum_fund.text)}</dd>` : ""}
      <dt>Deposit timing</dt><dd>${deadlineText(s.deposit_deadline)}</dd>
      ${s.trustee || s.holders ? `<dt>Who holds it</dt><dd>${esc(s.trustee || s.holders)}</dd>` : ""}
      ${s.principal ? `<dt>Principal</dt><dd>${esc(s.principal)}</dd>` : ""}
      ${s.income ? `<dt>Income</dt><dd>${esc(s.income)}</dd>` : ""}
      ${s.seller_retention ? `<dt>Seller keeps</dt><dd>${esc(s.seller_retention)}</dd>` : ""}
      ${s.cancellation ? `<dt>Cancellation</dt><dd>${esc(s.cancellation)}</dd>` : ""}
    </dl>
    ${rows ? `<table><thead><tr><th>${key === "perpetual_care" ? "Item" : "Line"}</th><th>Rule</th><th>Check</th></tr></thead><tbody>${rows}</tbody></table>` : ""}
    ${reports ? `<b>Reports</b><ul>${reports}</ul>` : ""}${pens ? `<b>Penalties</b><ul>${pens}</ul>` : ""}
    ${s.notes ? `<p class="muted">${esc(s.notes)}</p>` : ""}</div>`;
}

function renderDetail() {
  const st = DATA.states[current];
  const open = (st.unverified_items || []).map((x) => `<li>${esc(x)}</li>`).join("");
  $("#detail").innerHTML = `<h3 style="font-size:24px">${esc(st.name)}</h3><p>${esc(st.summary)}</p>
    <div class="cols">${section(st, "perpetual_care", "Perpetual care")}${section(st, "preneed", "Pre-need")}</div>
    ${open ? `<details><summary>Still to confirm (${st.unverified_items.length})</summary><ul>${open}</ul></details>` : ""}
    <p class="muted">Last reviewed ${esc(st.last_reviewed)}.</p>`;
}

function select(c, scroll) {
  current = c;
  renderGrid(); renderDetail(); renderMine();
  $("#c-state").value = c; $("#h-state").value = c; renderHistory();
  if (scroll) $("#detail").scrollIntoView({ behavior: "smooth", block: "start" });
}

// ------------------------------------------------------------ your state (the checklist)
const ROLE_KEY = "opc-role-v1";
const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
let role = "cemetery";
let view = "list";
const VIEW_KEY = "opc-view-v1";
const todayIso = () => { const x = new Date(); return `${x.getFullYear()}-${String(x.getMonth() + 1).padStart(2, "0")}-${String(x.getDate()).padStart(2, "0")}`; };
const longDate = (s) => { const [y, m, d] = s.split("-").map(Number); return `${MONTHS[m - 1].slice(0, 3)} ${d}, ${y}`; };
const STATUS_WORDS = { pending: "on file, not checked yet", "not available": "source refused us or had no text", "not researched": "not researched yet" };

function itemHtml(i) {
  const right = i.big ? `<span class="big">${esc(i.big)}</span>`
    : i.due ? `<span class="due"><b>${esc(longDate(i.due))}</b><span class="soon${i.days <= 30 ? " hot" : ""}">${i.days === 0 ? "today" : `in ${i.days} days`}</span></span>` : "";
  const url = i.url ? link(i.url, i.kind === "regulator" ? "website" : "read it") : link(i.source);
  const showText = i.kind !== "regulator" && i.kind !== "statute" ? i.text : "";
  const head = i.kind === "regulator" || i.kind === "statute" ? `${esc(i.label)}: ${esc(i.text)}` : esc(i.label);
  return `<div class="mi${i.kind === "none" ? " none" : ""}"><div class="top"><span class="lab">${head}${i.fund ? `<span class="fund">to ${esc(i.fund)}</span>` : ""}</span>${right}</div>
    ${showText ? `<p>${esc(showText)}</p>` : ""}${i.example ? `<p class="ex">${esc(i.example)}</p>` : ""}${i.audit ? `<p>CPA audit: ${esc(i.audit)}</p>` : ""}
    <div class="meta">${vpill(i.verified)} ${url}${i.form_url ? ` ${link(i.form_url, "form")}` : ""}${i.start_unknown && i.as_of ? ` <span class="asof" title="We haven't confirmed when this rule took effect">in force as of ${esc(i.as_of)}</span>` : ""}</div></div>`;
}

// Statute citations collapse into one card so the list stays short.
function groupHtml(items) {
  const laws = items.filter((i) => i.kind === "statute");
  const rest = items.filter((i) => i.kind !== "statute").map(itemHtml).join("");
  if (!laws.length) return rest;
  return rest + `<div class="mi"><div class="top"><span class="lab">${laws.length > 1 ? "Laws" : "Law"}</span></div><ul class="laws">${laws.map((l) =>
    `<li>${l.url ? link(l.url, l.text) : esc(l.text)} ${vpill(l.verified)}</li>`).join("")}</ul></div>`;
}

function timelineHtml(st) {
  const tl = OPCList.timeline(st, role, { asOf: todayIso(), fye: $("#m-fye").value });
  let month = "";
  const rows = tl.events.map((e) => {
    const [yy, mm] = e.date.split("-").map(Number);
    const m = `${MONTHS[mm - 1]} ${yy}`;
    const head = m !== month ? `<h4 class="tm">${esc(m)}</h4>` : "";
    month = m;
    return `${head}<div class="te ${e.kind}"><span class="td"><b>${esc(longDate(e.date).split(",")[0])}</b><span class="soon${e.days <= 30 ? " hot" : ""}">${e.days === 0 ? "today" : `in ${e.days} days`}</span></span>
      <span class="tl">${esc(e.label)} <span class="kindtag">${e.kind === "report" ? "report" : "deposit"}</span> ${vpill(e.verified)} ${link(e.source)}</span></div>`;
  }).join("");
  const every = tl.every_sale.map((i) => `<div class="mi"><div class="top"><span class="lab">${esc(i.label)}</span></div>${i.text ? `<p>${esc(i.text)}</p>` : ""}${i.example ? `<p class="ex">${esc(i.example)}</p>` : ""}<div class="meta">${vpill(i.verified)} ${link(i.source)}</div></div>`).join("");
  return `<p class="print-only"><b>${esc(st.name)}: ${esc(OPCList.ROLES[role].label)} timeline</b>, next 12 months from ${esc(longDate(tl.as_of))}. From perpetualcare.quarksoft.com. Reference only, not legal advice.</p>
    <div class="tgrid"><div><h3>Next 12 months</h3>${rows || '<p class="muted">No dated deadlines on file for this role. See the checklist and what\'s still open.</p>'}</div>
    ${every ? `<div><h3>Not on a calendar</h3><p class="muted">These run from each payment or contract, or have no set date, so they can't be dated ahead of time.</p>${every}</div>` : ""}</div>`;
}

function renderMine() {
  const st = DATA.states[current];
  const cov = DATA.coverage && DATA.coverage.states[current];
  const c = OPCList.card(st, role, { asOf: todayIso(), fye: $("#m-fye").value, coverage: cov, labels: DATA.coverage && DATA.coverage.labels });
  $("#m-card").innerHTML = view === "timeline" ? timelineHtml(st) : `<p class="print-only"><b>${esc(st.name)}: ${esc(OPCList.ROLES[role].label)} checklist</b>, ${esc(longDate(c.as_of))}. From perpetualcare.quarksoft.com. Reference only, not legal advice.</p>
    <div class="mgroups">${c.groups.map((g) => `<div class="mg"><h3>${esc(g.title)}</h3>${groupHtml(g.items)}</div>`).join("")}</div>`;
  const n = cov ? cov.counts : null;
  const total = n ? Object.values(n).reduce((a, b) => a + b, 0) : 0;
  const gl = c.gaps.map((g) => `<li>${esc(g.label)}: ${esc(STATUS_WORDS[g.status] || g.status)}</li>`).join("");
  $("#m-cov").innerHTML = n ? `<p class="covline">${esc(st.name)}: ${n.filled} of ${total} fields filled and checked.
    ${c.gaps.length ? `${c.gaps.length} still open for this role. Don't rely on the list below being complete.` : "Nothing open for this role."}
    ${cov.rules ? ` Start dates confirmed for ${cov.start_known} of ${cov.rules} rules, so the dates shown are when we last read each rule in force.` : ""}</p>
    ${gl ? `<details><summary>What's still open for ${esc(st.name)}</summary><ul>${gl}</ul></details>` : ""}` : "";
  document.querySelectorAll("#mine .seg button[data-role]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.role === role)));
  document.querySelectorAll("#mine .seg button[data-view]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.view === view)));
  $("#m-print").textContent = view === "timeline" ? "Print or save this timeline" : "Print or save this checklist";
  $("#m-state").value = current;
}

function setupMine(opts) {
  $("#m-state").innerHTML = opts;
  $("#m-fye").innerHTML = MONTHS.map((m, i) => {
    const md = `${String(i + 1).padStart(2, "0")}-${String(new Date(Date.UTC(2023, i + 1, 0)).getUTCDate()).padStart(2, "0")}`;
    return `<option value="${md}"${i === 11 ? " selected" : ""}>${m}</option>`;
  }).join("");
  try { const r = localStorage.getItem(ROLE_KEY); if (r && OPCList.ROLES[r]) role = r; } catch (e) { /* no storage */ }
  try { const v = localStorage.getItem(VIEW_KEY); if (v === "list" || v === "timeline") view = v; } catch (e) { /* no storage */ }
  $("#m-state").onchange = (e) => { select(e.target.value); history.replaceState(null, "", `#${e.target.value}`); };
  $("#m-fye").onchange = renderMine;
  $("#mine .pick").onclick = (e) => {
    const b = e.target.closest("button[data-role],button[data-view]"); if (!b) return;
    if (b.dataset.role) { role = b.dataset.role; try { localStorage.setItem(ROLE_KEY, role); } catch (err) { /* no storage */ } }
    if (b.dataset.view) { view = b.dataset.view; try { localStorage.setItem(VIEW_KEY, view); } catch (err) { /* no storage */ } }
    renderMine();
  };
  $("#m-math").onclick = () => {
    $("#c-state").value = current; refreshVariants();
    $("#calc").scrollIntoView({ behavior: "smooth", block: "start" });
  };
  $("#m-print").onclick = () => {
    if (!hasAccess()) {
      $("#m-msg").textContent = "Printing is part of free access. Fill in the short form below and it opens right away.";
      $("#gate").scrollIntoView({ behavior: "smooth", block: "start" });
      return;
    }
    document.body.classList.add("print-mine");
    const done = () => { document.body.classList.remove("print-mine"); window.removeEventListener("afterprint", done); };
    window.addEventListener("afterprint", done);
    window.print();
    setTimeout(done, 1000);
  };
}

// ------------------------------------------------------------ calculator
function variantsFor(kind) {
  const st = DATA.states[$("#c-state").value];
  const rules = kind === "pc" ? st.perpetual_care.deposits || [] : st.preneed.trust_rules || [];
  return [...new Set(rules.map((r) => r.variant).filter(Boolean))].sort();
}
function refreshVariants() {
  $("#v-pc").innerHTML = variantsFor("pc").map((v) => `<option value="${esc(v)}">`).join("");
  $("#v-pn").innerHTML = variantsFor("pn").map((v) => `<option value="${esc(v)}">`).join("");
}
function rowSale(v = {}) {
  const tr = document.createElement("tr");
  tr.innerHTML = `<td><select>${ITEMS.map((i) => `<option${i === v.item ? " selected" : ""}>${i}</option>`).join("")}</select></td>
    <td><input list="v-pc" placeholder="default" value="${esc(v.variant ?? "")}"></td>
    <td><input type="number" step="0.01" value="${v.price ?? ""}"></td><td><input type="number" min="1" step="1" value="${v.quantity ?? 1}"></td>
    <td><input type="number" step="0.01" value="${v.sqft ?? ""}"></td><td><input type="number" step="0.01" value="${v.cost ?? ""}"></td>
    <td><input type="date" value="${v.received ?? ""}"></td><td><input type="date" value="${v.paid_in_full ?? ""}"></td><td><input type="date" value="${v.deposited ?? ""}"></td>
    <td><button class="btn ghost" title="Remove">✗</button></td>`;
  tr.querySelector("button").onclick = () => tr.remove();
  $("#sales tbody").appendChild(tr);
}
function rowPay(v = {}) {
  const tr = document.createElement("tr");
  tr.innerHTML = `<td><select>${LINES.map((i) => `<option${i === v.line ? " selected" : ""}>${i}</option>`).join("")}</select></td>
    <td><input list="v-pn" placeholder="default" value="${esc(v.variant ?? "")}"></td>
    <td><input type="number" step="0.01" value="${v.amount ?? ""}"></td><td><input type="number" step="0.01" value="${v.wholesale_cost ?? ""}"></td>
    <td><input type="number" step="0.01" value="${v.contract_price ?? ""}"></td><td><input type="number" step="0.01" value="${v.paid_before ?? ""}"></td>
    <td><input type="date" value="${v.received ?? ""}"></td><td><input type="date" value="${v.paid_in_full ?? ""}"></td><td><input type="date" value="${v.deposited ?? ""}"></td>
    <td><button class="btn ghost" title="Remove">✗</button></td>`;
  tr.querySelector("button").onclick = () => tr.remove();
  $("#pays tbody").appendChild(tr);
}
const val = (el) => (el.value === "" ? null : el.value);

function resultTable(title, r) {
  if (!r.lines.length && !r.warnings.length) return "";
  const pill = { on_time: "ok", late: "bad", overdue: "bad", pending: "warn", "n/a": "mut" };
  const rows = r.lines.map((l) => `<tr><td>${esc(l.ref)}</td><td>${esc(l.fund)}</td><td class="num">$${Number(l.amount).toLocaleString("en-US", { minimumFractionDigits: 2 })}</td>
    <td>${l.due || ""}</td><td><span class="pill ${pill[l.status]}">${esc(l.status.replace("_", " "))}</span></td>
    <td><details><summary>${esc(l.trace.math)}</summary><pre>${esc(JSON.stringify(l.trace, null, 2))}</pre></details></td></tr>`).join("");
  const totals = Object.entries(r.totals).map(([k, v]) => `<tr><td colspan="2"><b>${esc(k)}</b></td><td class="num"><b>$${Number(v).toLocaleString("en-US", { minimumFractionDigits: 2 })}</b></td><td colspan="3"></td></tr>`).join("");
  const warns = r.warnings.length ? `<div class="callout warn"><ul>${[...new Set(r.warnings)].map((w) => `<li>${esc(w)}</li>`).join("")}</ul></div>` : "";
  return `<h3>${title}</h3><table><thead><tr><th>Ref</th><th>Fund</th><th>Required deposit</th><th>Due</th><th>Status</th><th>How it was worked out (click for full trace)</th></tr></thead><tbody>${rows}${totals}</tbody></table>${warns}`;
}

function run() {
  const st = DATA.states[$("#c-state").value];
  const asOf = $("#c-asof").value || null, fye = $("#c-fye").value || null;
  const sales = [...$("#sales tbody").rows].map((tr, i) => {
    const [item, variant, price, qty, sqft, cost, rec, pif, dep] = tr.querySelectorAll("select,input");
    return { ref: `Sale ${i + 1}`, item: item.value, variant: val(variant), price: val(price), quantity: qty.value || 1,
      sqft: val(sqft), cost: val(cost), received: val(rec), paid_in_full: val(pif), deposited: val(dep) };
  });
  const pays = [...$("#pays tbody").rows].map((tr, i) => {
    const [line, variant, amt, wc, cp, pb, rec, pif, dep] = tr.querySelectorAll("select,input");
    return { ref: `Payment ${i + 1}`, line: line.value, variant: val(variant), amount: val(amt) ?? "0", wholesale_cost: val(wc),
      contract_price: val(cp), paid_before: val(pb), received: val(rec), paid_in_full: val(pif), deposited: val(dep) };
  });
  let pc, pn;
  try {
    pc = OPC.perpetualCare(st, sales, Number($("#c-int").value || 0), asOf, val($("#c-ifee")));
    pn = OPC.preneed(st, pays, asOf);
  } catch (e) {
    $("#out").innerHTML = `<div class="callout warn">${esc(e.message)}</div>`;
    return;
  }
  let html = resultTable("Perpetual care deposits", pc) + resultTable("Pre-need trust deposits", pn);
  if (fye) {
    const rs = OPC.reportStatus(st, fye, asOf || new Date().toISOString().slice(0, 10), {});
    const cls = { late: "bad", filed_late: "bad", due_soon: "warn", upcoming: "mut", filed: "ok", check: "mut" };
    html += rs.length ? `<h3>Reports for fiscal year ending ${esc(fye)}</h3><table><thead><tr><th>Report</th><th>Due</th><th>Status</th><th>Est. penalty</th><th>Check</th></tr></thead><tbody>${rs.map((r) =>
      `<tr><td>${esc(r.report)}<br><small class="muted">${esc(r.due_text)}</small></td><td>${r.due || "see text"}</td><td><span class="pill ${cls[r.status]}">${esc(r.status.replace("_", " "))}${r.days_late ? `, ${r.days_late} days` : ""}</span></td><td class="num">${r.penalty_estimate ? "$" + r.penalty_estimate : ""}</td><td>${vpill(r.verified)}</td></tr>`).join("")}</tbody></table>`
      : `<h3>Reports for fiscal year ending ${esc(fye)}</h3><p class="muted">No state report with a set due date is on file for ${esc(st.name)}. See the checklist and the state's page.</p>`;
  }
  html += `<h3>Checklist</h3><ul class="check">${OPC.checklist(st, fye, asOf).map((c) => `<li>${esc(c)}</li>`).join("")}</ul>`;
  $("#out").innerHTML = html;
}

// ------------------------------------------------------------ history
function renderHistory() {
  const c = $("#h-state").value;
  const tl = DATA.timeline[c] || [], hist = DATA.history[c] || [];
  const versioned = tl.filter((r) => r.effective_from || r.effective_to);
  const rows = tl.map((r) => `<tr><td><code>${esc(r.key.split("/").slice(1).join(" / "))}</code></td><td>${esc(r.effective_from || "start not researched")}</td><td>${esc(r.effective_to || "in force")}</td><td>${esc(r.text)}${r.change_note ? `<br><small class="muted">${esc(r.change_note)}</small>` : ""}</td><td>${esc(r.retrieved || "")}</td><td>${vpill(r.verified)}</td></tr>`).join("");
  const commits = hist.map((h) => `<details><summary>${esc(h.date)} ${esc(h.subject)} <span class="muted">(+${h.added} / -${h.removed}, ${esc(h.sha)})</span></summary><pre class="diff">${h.diff.map((l) => `<span class="${l[0] === "+" ? "a" : "r"}">${esc(l)}</span>`).join("\n")}</pre></details>`).join("");
  $("#hist").innerHTML = `<p>${tl.length} rule versions on file, ${versioned.length} with dated effective periods.</p>
    <table><thead><tr><th>Rule version</th><th>From</th><th>To</th><th>Rule</th><th>Retrieved</th><th>Check</th></tr></thead><tbody>${rows}</tbody></table>
    <h3>Changes to this state's data</h3>${commits || '<p class="muted">No published changes yet.</p>'}`;
}

// ------------------------------------------------------------ boot
fetch("data.json").then((r) => r.json()).then((d) => {
  DATA = d;
  const opts = Object.keys(d.states).sort().map((c) => `<option value="${c}">${c}, ${esc(d.states[c].name)}</option>`).join("");
  $("#c-state").innerHTML = opts; $("#h-state").innerHTML = opts;
  setupMine(opts);
  $("#c-state").onchange = (e) => { select(e.target.value); refreshVariants(); };
  $("#h-state").onchange = () => renderHistory();
  renderTiles();
  renderBeta();
  refreshVariants();
  const hash = location.hash.replace("#", "").toUpperCase();
  select(d.states[hash] ? hash : "NY");
  const iso = (t) => { const x = new Date(t); return `${x.getFullYear()}-${String(x.getMonth() + 1).padStart(2, "0")}-${String(x.getDate()).padStart(2, "0")}`; };
  $("#c-asof").value = iso(Date.now());
  const ago = (n) => iso(Date.now() - n * 86400000);
  rowSale({ item: "ground", price: 5000, sqft: 200, received: ago(75), deposited: ago(20) });
  rowSale({ item: "niche", price: 3000, received: ago(10) });
  rowPay({ line: "services", amount: 6000, received: ago(40) });
  rowPay({ line: "merchandise", amount: 4000, wholesale_cost: 1500, received: ago(5) });
  $("#c-fye").value = `${new Date().getUTCFullYear() - 1}-12-31`;
  $("#add-sale").onclick = () => rowSale(); $("#add-pay").onclick = () => rowPay(); $("#run").onclick = run;
  run();
  setupGate();
});

const ACCESS_KEY = "opc-access-v1";
function hasAccess() { try { return !!localStorage.getItem(ACCESS_KEY); } catch (e) { return false; } }
function unlock() {
  $("#gate").hidden = true;
  if ($("#m-msg")) $("#m-msg").textContent = "";
  $("#calc-body").hidden = false;
}
function setupGate() {
  let ok = false;
  try { ok = !!localStorage.getItem(ACCESS_KEY); } catch (e) { ok = false; }
  if (ok) return unlock();
  const st = $("#c-state").value;
  if (st && !$("#a-states").value) $("#a-states").value = st;
  $("#gate").addEventListener("submit", async (e) => {
    e.preventDefault();
    const msg = $("#a-msg");
    const body = {
      name: $("#a-name").value.trim(), email: $("#a-email").value.trim(), organization: $("#a-org").value.trim(),
      role: $("#a-role").value, states: $("#a-states").value.trim(),
      interests: [...document.querySelectorAll("#gate fieldset input:checked")].map((x) => x.value).join(", "),
      website: $("#a-website").value,
    };
    if (!body.name || !body.organization) { msg.textContent = "Please add your name and organization."; return; }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(body.email)) { msg.textContent = "That email address looks incomplete."; return; }
    $("#a-send").disabled = true; msg.textContent = "Sending...";
    try {
      const r = await fetch("api/access", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
      const j = await r.json().catch(() => ({}));
      if (!r.ok || !j.ok) throw new Error(j.error || "We couldn't save that. Please try again.");
      try { localStorage.setItem(ACCESS_KEY, new Date().toISOString()); } catch (err) { /* private mode: still open it */ }
      unlock();
    } catch (err) {
      msg.textContent = err.message && !/fetch|network|JSON/i.test(err.message) ? err.message : "We couldn't reach our server. Please try again in a minute.";
      $("#a-send").disabled = false;
    }
  });
}
