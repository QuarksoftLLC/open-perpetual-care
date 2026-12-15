/* Open Perpetual Care rules engine, browser and Node port of src/open_perpetual_care/calc.py.
 * The two must agree exactly: tests/test_golden.py runs every golden case through both.
 * Money is integer micro-dollars (BigInt) so rounding matches Python's Decimal ROUND_HALF_UP.
 * Reference only, not legal advice. MIT license, (c) 2026 Quarksoft, LLC. */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.OPC = factory();
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";
  const M = 1000000n; // micros per dollar
  const DUE_SOON_DAYS = 30;

  // ------------------------------------------------------------ numbers
  function micros(x) {
    if (x === null || x === undefined) return null;
    let s = String(x).trim();
    let neg = false;
    if (s.startsWith("-")) { neg = true; s = s.slice(1); }
    if (/e/i.test(s)) s = Number(s).toFixed(6);
    const [ip, fp = ""] = s.split(".");
    const v = BigInt(ip || "0") * M + BigInt((fp + "000000").slice(0, 6));
    return neg ? -v : v;
  }
  function toCents(m) { // ROUND_HALF_UP on micros
    const neg = m < 0n; const a = neg ? -m : m;
    const c = (a + 5000n) / 10000n;
    return neg ? -c : c;
  }
  function moneyStr(m) {
    const c = toCents(m); const neg = c < 0n; const a = neg ? -c : c;
    const s = (a / 100n).toString() + "." + (a % 100n).toString().padStart(2, "0");
    return (neg ? "-" : "") + s;
  }
  function fmt(m) {
    const [i, f] = moneyStr(m).split(".");
    return "$" + i.replace(/\B(?=(\d{3})+(?!\d))/g, ",") + "." + f;
  }
  function num(x) { return String(x); }
  function pct(price, percent) { return (price * micros(percent)) / M / 100n; }
  function mul(a, b) { return (micros(a) * micros(b)) / M; }
  function maxB(arr) { return arr.reduce((a, b) => (b > a ? b : a)); }

  // ------------------------------------------------------------ dates (UTC, ISO strings)
  const D = (s) => (s ? new Date(s + "T00:00:00Z") : null);
  const iso = (d) => (d ? d.toISOString().slice(0, 10) : null);
  const addDays = (d, n) => new Date(d.getTime() + n * 86400000);
  const endOfMonth = (d) => new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth() + 1, 0));
  const daysBetween = (a, b) => Math.round((b - a) / 86400000);
  function addBusinessDays(d, n) {
    let cur = d;
    while (n > 0) { cur = addDays(cur, 1); const w = cur.getUTCDay(); if (w !== 0 && w !== 6) n--; }
    return cur;
  }
  const onStr = (d) => (d ? iso(d) : "any date");

  // ------------------------------------------------------------ versions
  function inEffect(rule, on) {
    if (!on) return rule.effective_to == null;
    const s = D(rule.effective_from), e = D(rule.effective_to);
    return (!s || s <= on) && (!e || on < e);
  }
  const versionKey = (r) => `${r.id ?? "?"}@${r.effective_from || "base"}`;
  function pickDeadline(dl, on) {
    if (Array.isArray(dl)) return dl.find((d) => inEffect(d, on)) || null;
    return dl && inEffect(dl, on) ? dl : null;
  }
  function trace(rule, state, section, inputs, math, on) {
    return {
      rule: versionKey(rule),
      effective_from: rule.effective_from ?? null,
      effective_to: rule.effective_to ?? null,
      evaluated_on: on ? iso(on) : null,
      inputs, math,
      source: rule.source ?? null,
      retrieved: rule.retrieved || state.last_reviewed || null,
      verified: !!rule.verified,
      statutes: (state[section].statutes || []).map((s) => s.cite),
      change_note: rule.change_note ?? null,
    };
  }

  function depositDue(dl, received, paidInFull) {
    if (!dl || !received || dl.days == null) return null;
    switch (dl.kind) {
      case "days_after_receipt": return addDays(received, dl.days);
      case "business_days_after_receipt": return addBusinessDays(received, dl.days);
      case "days_after_month_end": return addDays(endOfMonth(received), dl.days);
      case "days_after_month_paid_in_full": return addDays(endOfMonth(paidInFull || received), dl.days);
      default: return null;
    }
  }
  function reportDue(report, fye) {
    const due = report.due || {};
    if (due.kind === "days_after_fiscal_year_end" && due.days != null) return addDays(fye, due.days);
    if (due.kind === "fixed_date" && due.date) {
      const [m, d] = due.date.split("-").map(Number);
      for (const y of [fye.getUTCFullYear(), fye.getUTCFullYear() + 1]) {
        const last = new Date(Date.UTC(y, m, 0)).getUTCDate();
        const c = new Date(Date.UTC(y, m - 1, Math.min(d, last)));
        if (c > fye) return c;
      }
    }
    return null;
  }
  function timing(dl, received, paidInFull, deposited, asOf) {
    const due = depositDue(dl, received, paidInFull);
    if (!due) return [null, "n/a"];
    if (deposited) return [due, deposited > due ? "late" : "on_time"];
    if (asOf && asOf > due) return [due, "overdue"];
    return [due, "pending"];
  }

  // ------------------------------------------------------------ results
  function newResult(state) { return { state: state.state, lines: [], warnings: [] }; }
  function finish(res) {
    const totals = {}; let total = 0n;
    for (const ln of res.lines) { totals[ln.fund] = (totals[ln.fund] || 0n) + ln.amount; total += ln.amount; }
    return {
      state: res.state,
      total: moneyStr(total),
      totals: Object.fromEntries(Object.entries(totals).map(([k, v]) => [k, moneyStr(v)])),
      lines: res.lines.map((ln) => ({
        ref: ln.ref, rule_id: ln.rule_id, fund: ln.fund, basis: ln.basis, amount: moneyStr(ln.amount),
        verified: ln.verified, due: iso(ln.due), status: ln.status, note: ln.note, trace: ln.trace,
      })),
      warnings: res.warnings,
    };
  }
  function flagUnverified(res, section, on) {
    if (res.lines.some((l) => !l.verified))
      res.warnings.push("Some amounts use rules not yet checked against the statute (verified: false).");
    const dl = pickDeadline(section.deposit_deadline, on);
    if (dl && !dl.verified) res.warnings.push("The deposit deadline for this state is not verified.");
  }

  // ------------------------------------------------------------ perpetual care
  function ruleAmount(rule, price, sqft, missing = "price") {
    const notes = [];
    const p = micros(price);
    const c = [];
    if (rule.percent != null && p === null) notes.push(`${rule.id}: ${missing} missing, percent part skipped`);
    else if (rule.percent != null) c.push([pct(p, rule.percent), `${num(rule.percent)}% x ${fmt(p)}`]);
    if (rule.min_amount != null) c.push([micros(rule.min_amount), `minimum ${fmt(micros(rule.min_amount))}`]);
    if (rule.per_sqft != null) {
      if (sqft == null) notes.push(`${rule.id}: square footage missing, per-sq-ft floor skipped`);
      else c.push([mul(rule.per_sqft, sqft), `${fmt(micros(rule.per_sqft))}/sq ft x ${num(sqft)} sq ft`]);
    }
    let amount, math;
    if (c.length) {
      amount = maxB(c.map((x) => x[0]));
      math = c.length > 1
        ? "greater of (" + c.map(([v, t]) => `${t} = ${fmt(v)}`).join(", ") + `) = ${fmt(amount)}`
        : `${c[0][1]} = ${fmt(amount)}`;
    } else { amount = 0n; math = ""; }
    if (rule.cap != null && amount > micros(rule.cap)) { amount = micros(rule.cap); math += `, capped at ${fmt(amount)}`; }
    if (rule.flat_amount != null) {
      amount += micros(rule.flat_amount);
      math = (math ? math + " + " : "") + `${fmt(micros(rule.flat_amount))} flat = ${fmt(amount)}`;
    }
    return [amount, notes, math];
  }

  function perpetualCare(state, sales = [], interments = 0, asOfStr = null, intermentFee = null) {
    const asOf = D(asOfStr);
    const pc = state.perpetual_care;
    const res = newResult(state);
    if (pc.status === "none" || pc.status === "unknown") {
      res.warnings.push(`${state.name}: no state perpetual care trust rule in the dataset (status ${pc.status}).`);
      return finish(res);
    }
    const rules = pc.deposits || [];
    const defFund = pc.program_name || "Perpetual care trust";
    sales.forEach((s, i) => {
      const ref = s.ref || `sale ${i + 1}`;
      const received = D(s.received);
      const on = received || asOf;
      const qty = s.quantity ?? 1;
      const sqft = s.sqft ?? null;
      const matched = rules.filter((r) => (r.item === s.item || r.item === "any_sale") && inEffect(r, on));
      if (!matched.length) { res.warnings.push(`${ref}: no ${state.state} deposit rule in effect on ${onStr(on)} for item '${s.item}'.`); return; }
      const dl = pickDeadline(pc.deposit_deadline, on);
      for (const r of matched) {
        let [per, notes, math] = r.basis === "construction_cost"
          ? ruleAmount(r, s.cost ?? null, sqft, "construction cost")
          : ruleAmount(r, s.price, sqft);
        const amt = per * BigInt(qty);
        if (qty !== 1) math += `, x ${qty} units = ${fmt(amt)}`;
        const [due, status] = timing(dl, received, D(s.paid_in_full), D(s.deposited), asOf);
        const inputs = { item: s.item, price: num(s.price), quantity: qty, sqft, cost: s.cost ?? null, received: received ? iso(received) : null };
        res.lines.push({ ref, rule_id: r.id, fund: r.fund || defFund, basis: r.description, amount: amt,
          verified: !!r.verified, due, status, note: notes.join("; "), trace: trace(r, state, "perpetual_care", inputs, math, on) });
        res.warnings.push(...notes);
      }
    });
    if (interments) {
      const ir = rules.filter((r) => r.item === "interment" && inEffect(r, asOf));
      if (!ir.length) res.warnings.push(`${state.state}: no per-interment deposit rule in the dataset.`);
      for (const r of ir) {
        let [per, notes, math] = ruleAmount(r, intermentFee, null, "interment fee");
        const amt = per * BigInt(interments);
        math += `, x ${interments} interments = ${fmt(amt)}`;
        res.warnings.push(...notes);
        res.lines.push({ ref: `${interments} interments`, rule_id: r.id, fund: r.fund || defFund, basis: r.description,
          amount: amt, verified: !!r.verified, due: null, status: "n/a", note: notes.join("; "),
          trace: trace(r, state, "perpetual_care", { interments, interment_fee: intermentFee ?? null }, math, asOf) });
      }
    }
    flagUnverified(res, pc, asOf);
    return finish(res);
  }

  // ------------------------------------------------------------ pre-need
  function preneed(state, payments = [], asOfStr = null) {
    const asOf = D(asOfStr);
    const pn = state.preneed;
    const res = newResult(state);
    if (pn.status === "none" || pn.status === "unknown") {
      res.warnings.push(`${state.name}: no state pre-need trust rule in the dataset (status ${pn.status}).`);
      return finish(res);
    }
    payments.forEach((p, i) => {
      const ref = p.ref || `payment ${i + 1}`;
      const received = D(p.received);
      const on = received || asOf;
      const rules = (pn.trust_rules || []).filter((r) => inEffect(r, on));
      let matched = rules.filter((r) => r.line === p.line);
      if (!matched.length) matched = rules.filter((r) => r.line === "all");
      if (!matched.length) { res.warnings.push(`${ref}: no ${state.state} trust rule in effect on ${onStr(on)} for line '${p.line}'.`); return; }
      const r = Object.assign({}, matched[0]);
      if (r.id == null) r.id = `${state.state.toLowerCase()}-preneed-${r.line.replace(/_/g, "-")}`;
      const amtIn = micros(p.amount);
      const c = [];
      if (r.percent != null) c.push([pct(amtIn, r.percent), `${num(r.percent)}% x ${fmt(amtIn)}`]);
      if (r.wholesale_multiple != null) {
        if (p.wholesale_cost == null) res.warnings.push(`${ref}: wholesale cost missing, ${num(r.wholesale_multiple)}x wholesale floor skipped`);
        else c.push([mul(p.wholesale_cost, r.wholesale_multiple), `${num(r.wholesale_multiple)} x wholesale ${fmt(micros(p.wholesale_cost))}`]);
      }
      const amount = c.length ? maxB(c.map((x) => x[0])) : 0n;
      const math = c.length > 1
        ? "greater of (" + c.map(([v, t]) => `${t} = ${fmt(v)}`).join(", ") + `) = ${fmt(amount)}`
        : (c.length ? `${c[0][1]} = ${fmt(amount)}` : "");
      const dl = pickDeadline(pn.deposit_deadline, on);
      const [due, status] = timing(dl, received, null, D(p.deposited), asOf);
      const inputs = { line: p.line, amount: num(p.amount), wholesale_cost: p.wholesale_cost ?? null, received: received ? iso(received) : null };
      res.lines.push({ ref, rule_id: r.id, fund: "Pre-need trust", basis: r.description, amount, verified: !!r.verified,
        due, status, note: "", trace: trace(r, state, "preneed", inputs, math, on) });
    });
    flagUnverified(res, pn, asOf);
    return finish(res);
  }

  // ------------------------------------------------------------ reports and checklist
  function reportStatus(state, fyeStr, asOfStr, filed = {}) {
    const fye = D(fyeStr), asOf = D(asOfStr);
    const out = [];
    for (const part of ["perpetual_care", "preneed"]) {
      const sec = state[part];
      const pen = (sec.penalties || []).find((p) => p.per_day && inEffect(p, fye));
      const perDay = pen ? pen.per_day : null;
      for (const r of sec.reports || []) {
        if (!inEffect(r, fye)) continue;
        const due = reportDue(r, fye);
        const f = D(filed[r.name]);
        let status;
        if (!due) status = "check";
        else if (f) status = f > due ? "filed_late" : "filed";
        else if (asOf > due) status = "late";
        else if (daysBetween(asOf, due) <= DUE_SOON_DAYS) status = "due_soon";
        else status = "upcoming";
        const daysLate = status === "late" ? daysBetween(due, asOf) : status === "filed_late" ? daysBetween(due, f) : 0;
        out.push({
          program: part, report: r.name, due: iso(due), due_text: r.due.text, status, days_late: daysLate,
          penalty_estimate: perDay && daysLate ? moneyStr(micros(perDay) * BigInt(daysLate)) : null,
          verified: !!r.verified, form_url: r.form_url ?? null, rule: versionKey(r), source: r.source ?? null,
        });
      }
    }
    return out;
  }

  function checklist(state, fyeStr = null, asOfStr = null) {
    const fye = D(fyeStr), on = D(asOfStr);
    const items = [];
    for (const [part, label] of [["perpetual_care", "Perpetual care"], ["preneed", "Pre-need"]]) {
      const sec = state[part];
      if (sec.status === "none" || sec.status === "unknown") {
        items.push(`${label}: no state trust rule in the dataset (${sec.status}). Confirm with the regulator.`);
        continue;
      }
      const reg = (sec.regulator && sec.regulator.name) || "the state regulator";
      items.push(`${label}${sec.verified ? "" : " (some rules unverified)"}: regulator is ${reg}.`);
      if (part === "perpetual_care") {
        if (sec.minimum_fund) items.push(`Keep the minimum fund: ${sec.minimum_fund.text}`);
        for (const r of sec.deposits || []) if (inEffect(r, on)) items.push(`Deposit: ${r.description}`);
      } else {
        for (const r of sec.trust_rules || []) if (inEffect(r, on)) items.push(`Trust: ${r.description}`);
      }
      const dl = pickDeadline(sec.deposit_deadline, on);
      if (dl) items.push(`Deposit timing: ${dl.text}`);
      for (const r of sec.reports || []) {
        if (!inEffect(r, on)) continue;
        let line = `File: ${r.name}, ${r.due.text}`;
        if (fye) { const d = reportDue(r, fye); if (d) line += ` (for FYE ${iso(fye)}: ${iso(d)})`; }
        if (r.cpa_audit) line += ` CPA: ${r.cpa_audit}`;
        items.push(line);
      }
      for (const p of sec.penalties || []) if (inEffect(p, on)) items.push(`Penalty: ${p.text}`);
    }
    items.push("This is a reference, not legal advice. Check the statute and your regulator.");
    return items;
  }

  return { perpetualCare, preneed, reportStatus, checklist, inEffect, versionKey, fmt, moneyStr, micros };
});
