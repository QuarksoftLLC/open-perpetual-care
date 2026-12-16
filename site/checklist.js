/* Open Perpetual Care: the "my state" checklist. Turns one state record into a short list of
 * what an operator owes and when, for one role. Presentation only: amounts and dates come from
 * engine.js (reportDue, depositDue), which the goldens hold to the Python engine.
 * Reference only, not legal advice. MIT license, (c) 2026 Quarksoft, LLC. */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory(require("./engine.js"));
  else root.OPCList = factory(root.OPC);
})(typeof self !== "undefined" ? self : this, function (OPC) {
  "use strict";

  const ROLES = {
    cemetery: { label: "Cemetery", programs: ["perpetual_care", "preneed"] },
    funeral: { label: "Funeral home", programs: ["preneed"] },
    cpa: { label: "CPA or auditor", programs: ["perpetual_care", "preneed"] },
  };
  const ITEM_LABEL = {
    ground: "Each lot or grave sale", crypt: "Each crypt sale", niche: "Each niche sale",
    interment: "Each interment", scattering: "Each scattering", other: "Other sales",
  };
  const LINE_LABEL = {
    all: "Every pre-need payment", services: "Funeral services", merchandise: "Funeral merchandise",
    cash_advance: "Cash advance items", outer_burial_container: "Outer burial containers",
    cemetery_merchandise: "Cemetery merchandise", cemetery_services: "Cemetery services",
  };
  const CEMETERY_LINES = ["cemetery_merchandise", "cemetery_services", "outer_burial_container"];

  const D = (s) => (s ? new Date(s + "T00:00:00Z") : null);
  const iso = (d) => (d ? d.toISOString().slice(0, 10) : null);
  const days = (a, b) => Math.round((b - a) / 86400000);

  function money(n) {
    const v = Number(n);
    return Number.isInteger(v) ? `$${v.toLocaleString("en-US")}` : `$${v.toFixed(2)}`;
  }

  function bigOf(r) {
    if (r.percent != null) return `${r.percent}%`;
    if (r.flat_amount != null) return money(r.flat_amount);
    if (r.per_sqft != null) return `${money(r.per_sqft)}/sq ft`;
    if (r.wholesale_multiple != null) return `${r.wholesale_multiple}x wholesale`;
    return null;
  }

  // The fiscal year end on or before asOf, for a fiscal year ending on month-day md ("12-31").
  function lastFye(asOf, md) {
    const [m, d] = md.split("-").map(Number);
    for (const y of [asOf.getUTCFullYear(), asOf.getUTCFullYear() - 1]) {
      const last = new Date(Date.UTC(y, m, 0)).getUTCDate();
      const c = new Date(Date.UTC(y, m - 1, Math.min(d, last)));
      if (c <= asOf) return c;
    }
    return null;
  }

  // Some reports are due only in odd or even years ("January 31 of each odd-numbered year").
  function yearParity(report) {
    const t = ((report.due && report.due.text) || "").toLowerCase();
    if (/odd[- ]numbered year/.test(t)) return 1;
    if (/even[- ]numbered year/.test(t)) return 0;
    return null;
  }

  // Next date a report is due on or after asOf, or null when the rule has no computable date.
  function nextReportDue(report, asOf, fyeMd = "12-31") {
    const fye = lastFye(asOf, fyeMd);
    let due = OPC.reportDue(report, fye);
    if (due && due < asOf) {
      const nextFye = new Date(Date.UTC(fye.getUTCFullYear() + 1, fye.getUTCMonth(), fye.getUTCDate()));
      due = OPC.reportDue(report, lastFye(nextFye, fyeMd));
    }
    const par = yearParity(report);
    if (due && par !== null && due.getUTCFullYear() % 2 !== par)
      due = new Date(Date.UTC(due.getUTCFullYear() + 1, due.getUTCMonth(), due.getUTCDate()));
    return due;
  }

  function src(r) {
    return { verified: !!(r && r.verified), source: (r && r.source) || null,
      start_unknown: !!(r && r.effective_from === "unknown"), as_of: (r && r.verified_as_of) || null };
  }

  function deadlineItem(sec, label, asOf) {
    const dl = OPC.pickDeadline(sec.deposit_deadline, asOf);
    if (!dl) return null;
    const due = OPC.depositDue(dl, asOf, asOf);
    return {
      kind: "deadline", label, text: dl.text, ...src(dl),
      example: due ? `Money received ${iso(asOf)}: deposit by ${iso(due)}` : null,
    };
  }

  function reportItems(sec, asOf, fyeMd, withAudit) {
    const none = sec.confirmed_none && sec.confirmed_none.reports;
    if (!(sec.reports || []).length && none)
      return [{ kind: "text", label: "No annual report found in the law", text: none.text, verified: !!none.verified, source: none.source || null }];
    return (sec.reports || []).filter((r) => OPC.inEffect(r, asOf)).map((r) => {
      const due = nextReportDue(r, asOf, fyeMd);
      return {
        kind: "report", label: r.name, text: (r.due && r.due.text) || "", ...src(r),
        due: iso(due), days: due ? days(asOf, due) : null, form_url: r.form_url || null,
        audit: withAudit ? r.cpa_audit || null : null,
      };
    });
  }

  function penaltyItems(sec, asOf) {
    return (sec.penalties || []).filter((p) => OPC.inEffect(p, asOf)).map((p) => ({
      kind: "penalty", label: p.per_day ? `${money(p.per_day)} a day` : "Penalty", text: p.text, ...src(p),
    }));
  }

  function whoItems(sec) {
    const out = [];
    if (sec.regulator && sec.regulator.name)
      out.push({ kind: "regulator", label: "Regulator", text: sec.regulator.name, url: sec.regulator.url || null,
        verified: (sec.statutes || []).some((s) => s.verified), source: null });
    for (const s of sec.statutes || [])
      out.push({ kind: "statute", label: "Law", text: s.cite, url: s.url || null, verified: !!s.verified, source: null });
    return out;
  }

  function noRule(sec, what) {
    const words = sec.status === "none" ? `No state ${what} trust rule found.` : `We haven't found the ${what} rule yet.`;
    return { kind: "none", label: words, text: sec.notes || "", verified: !!sec.verified, source: null };
  }

  /**
   * card(state, role, {asOf: "YYYY-MM-DD", fye: "MM-DD", coverage: {fields}, labels})
   * -> {state, name, role, groups: [{title, items}], gaps: [{label, status}]}
   */
  function card(state, role, opts = {}) {
    if (!ROLES[role]) role = "cemetery";
    const asOf = D(opts.asOf) || new Date(Date.UTC(new Date().getFullYear(), new Date().getMonth(), new Date().getDate()));
    const fyeMd = opts.fye || "12-31";
    const pc = state.perpetual_care, pn = state.preneed;
    const live = (s) => s.status === "required" || s.status === "partial";
    const groups = [];
    const add = (title, items) => { items = items.filter(Boolean); if (items.length) groups.push({ title, items }); };

    if (role === "cemetery") {
      if (live(pc)) {
        add("What goes into the perpetual care trust",
          (pc.deposits || []).filter((r) => OPC.inEffect(r, asOf)).map((r) => ({
            kind: "rate", label: ITEM_LABEL[r.item] || r.item, fund: r.fund || null, big: bigOf(r), text: r.description, ...src(r) })));
      } else add("Perpetual care", [noRule(pc, "perpetual care")]);
      const cemLines = (pn.trust_rules || []).filter((r) => CEMETERY_LINES.includes(r.line) && OPC.inEffect(r, asOf));
      add("Pre-need cemetery sales", cemLines.map((r) => ({
        kind: "rate", label: LINE_LABEL[r.line] || r.line, big: bigOf(r), text: r.description, ...src(r) })));
      add("Deadlines", [live(pc) && deadlineItem(pc, "Deposit into the trust", asOf),
        cemLines.length && deadlineItem(pn, "Deposit pre-need money", asOf), ...reportItems(pc, asOf, fyeMd, false)]);
      add("If you miss it", penaltyItems(pc, asOf));
      add("Who regulates you", whoItems(pc));
    } else if (role === "funeral") {
      if (live(pn)) {
        add("What goes into the pre-need trust",
          (pn.trust_rules || []).filter((r) => OPC.inEffect(r, asOf)).map((r) => ({
            kind: "rate", label: LINE_LABEL[r.line] || r.line, big: bigOf(r), text: r.description, ...src(r) })));
        add("Deadlines", [deadlineItem(pn, "Deposit into the trust", asOf), ...reportItems(pn, asOf, fyeMd, false)]);
        add("What you can keep, and refunds", [
          pn.seller_retention && { kind: "text", label: "What the seller keeps", text: pn.seller_retention, verified: !!pn.verified, source: null },
          pn.cancellation && { kind: "text", label: "Cancellation", text: pn.cancellation, verified: !!pn.verified, source: null },
          pn.holders && { kind: "text", label: "Who can hold the money", text: pn.holders, verified: !!pn.verified, source: null }]);
        add("If you miss it", penaltyItems(pn, asOf));
        add("Who regulates you", whoItems(pn));
      } else add("Pre-need", [noRule(pn, "pre-need")]);
    } else {
      add("Reports and audits", [
        ...(live(pc) ? reportItems(pc, asOf, fyeMd, true) : []),
        ...(live(pn) ? reportItems(pn, asOf, fyeMd, true) : []),
        live(pc) && pc.audit_thresholds && { kind: "text", label: "Perpetual care audit threshold", text: pc.audit_thresholds, verified: !!pc.verified, source: null },
        live(pn) && pn.audit_thresholds && { kind: "text", label: "Pre-need audit threshold", text: pn.audit_thresholds, verified: !!pn.verified, source: null }]);
      add("Deposit deadlines", [live(pc) && deadlineItem(pc, "Perpetual care", asOf), live(pn) && deadlineItem(pn, "Pre-need", asOf)]);
      add("Citations", [...whoItems(pc), ...whoItems(pn)].filter((x) => x.kind === "statute"));
    }

    const fields = (opts.coverage && opts.coverage.fields) || {};
    const labels = opts.labels || {};
    const gaps = Object.entries(fields)
      .filter(([k, v]) => v !== "filled" && ROLES[role].programs.includes(k.split(".")[0]))
      .map(([k, v]) => ({ field: k, label: labels[k] || k, status: v }));
    return { state: state.state, name: state.name, role, as_of: iso(asOf), fye: fyeMd, groups, gaps };
  }

  const MONTHLY = ["days_after_month_end", "days_after_following_month_end", "days_after_quarter_end", "days_after_month_paid_in_full"];

  /**
   * timeline(state, role, opts) -> {as_of, events: [{date, days, label, kind, verified, source}], every_sale: [items]}
   * The next 12 months: report due dates, plus each monthly or quarterly deposit date.
   * Deadlines that run from each sale (days after receipt) can't be dated ahead, so they list separately.
   */
  function timeline(state, role, opts = {}) {
    const c = card(state, role, opts);
    const asOf = D(c.as_of);
    const end = new Date(Date.UTC(asOf.getUTCFullYear() + 1, asOf.getUTCMonth(), asOf.getUTCDate()));
    const events = [], everySale = [];
    for (const g of c.groups) for (const i of g.items) {
      if (i.kind === "report" && i.due && D(i.due) <= end)
        events.push({ date: i.due, days: i.days, label: i.label, kind: "report", verified: i.verified, source: i.source });
      if (i.kind === "report" && !i.due) everySale.push({ ...i, label: `${i.label} (no fixed date)` });
    }
    const progs = role === "funeral" ? ["preneed"] : role === "cemetery" ? ["perpetual_care"] : ["perpetual_care", "preneed"];
    if (role === "cemetery" && (state.preneed.trust_rules || []).some((r) => CEMETERY_LINES.includes(r.line))) progs.push("preneed");
    for (const p of progs) {
      const sec = state[p];
      if (sec.status !== "required" && sec.status !== "partial") continue;
      const dl = OPC.pickDeadline(sec.deposit_deadline, asOf);
      if (!dl) continue;
      const what = p === "preneed" ? "pre-need" : "perpetual care";
      if (MONTHLY.includes(dl.kind)) {
        const quarterly = dl.kind === "days_after_quarter_end";
        for (let k = 0; k < 13; k++) {
          const first = new Date(Date.UTC(asOf.getUTCFullYear(), asOf.getUTCMonth() - 1 + k, 1));
          if (quarterly && first.getUTCMonth() % 3 !== 0) continue;
          const due = OPC.depositDue(dl, first, first);
          if (!due || due < asOf || due > end) continue;
          const period = quarterly ? `Q${Math.floor(first.getUTCMonth() / 3) + 1} ${first.getUTCFullYear()}`
            : first.toLocaleString("en-US", { month: "long", year: "numeric", timeZone: "UTC" });
          const label = dl.kind === "days_after_month_paid_in_full"
            ? `Deposit ${what} money for contracts paid in full in ${period}` : `Deposit ${what} money from ${period}`;
          events.push({ date: iso(due), days: days(asOf, due), label,
            kind: "deposit", verified: !!dl.verified, source: dl.source || null });
        }
      } else {
        everySale.push({ kind: "deadline", label: `Deposit ${what} money`, text: dl.text, verified: !!dl.verified, source: dl.source || null,
          example: (OPC.depositDue(dl, asOf, asOf) && `Money received ${c.as_of}: deposit by ${iso(OPC.depositDue(dl, asOf, asOf))}`) || null });
      }
    }
    events.sort((a, b) => (a.date < b.date ? -1 : a.date > b.date ? 1 : a.label < b.label ? -1 : 1));
    return { as_of: c.as_of, events, every_sale: everySale };
  }

  return { card, timeline, nextReportDue, lastFye, ROLES };
});
