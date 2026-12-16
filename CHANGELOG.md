# Changelog

Every change to a rule is listed here. Law changes are new rule versions (see docs/RULES-ENGINE.md).

## Unreleased

- 2026-12-15 Source-match check of research pass 2. An independent checker graded 40 random new or changed rules:
  31 of 37 readable passed (84%). In most failures the numbers were right but the text cited sections the linked
  source doesn't contain. 8 sweep agents then re-read all 267 new or changed rules against their own source: about 70
  were reworded to say only what the source says, no amount or date changed, and 43 whose reprint refused us were set
  back to unverified (9 of those re-verified on official TX and AK sites). A second independent checker graded a fresh
  random 40: 38 of 39 readable passed (97.4%), and the one miss (an NJ cite) is fixed. Reports in docs/checks/.
  Coverage is now 89% filled and checked (1,072 of 1,202), with 44 states core-ready.
- 2026-12-15 Research pass 2. 20 research agents, 2 or 3 states each, read statute and rule text (official
  legislature and regulator sites first, labeled reprints as fallback, stopping at any 403 or login wall). Fields
  filled and checked go from 55% to 93% (1,118 of 1,202), and states with the core numbers from 34 to 47. 35 states are
  at 100%. Rules with a known start date go from 8 to 166 of 593, taken only from dates printed in the source's
  history lines. New `prior_version: unknown` marks a dated rule whose earlier version isn't in the dataset. Both
  engines then use it for earlier dates, with a warning, instead of finding no rule. Money changes in the goldens:
  IL funeral pre-need trust from 85% to 95% plus vaults at 85% (Comptroller guide, unverified). VT pre-need at 100%
  (it was missing). WY columbarium niches at 20% (35-8-404, the $50,000 sales threshold isn't modeled). A 2022 CA sale
  now uses the 2023 rule with a warning. IL cemetery report corrected from 75 to 74 days (March 15). Nine in-place
  corrections are logged below, and the rest of the lock is re-pinned with --rebaseline. Still short: AL, AR, IL, DC
  and WI, where the statute text wouldn't load for us.
- 2026-12-15 Sources we couldn't fetch ourselves, read by a person in a normal browser (one page at a
  time, 32+ s apart, stopped at any login wall). All are unofficial reprints or regulator compilations, noted in
  each change_note. AK pre-need trust (100% within 5 days) checked. AK has no state perpetual care percentage
  (AS 10.30.070 bylaws only). AR late-deposit penalty ($10/day, 20-17-1016(c)) and pre-need late-fee penalty
  (up to $100/day) added, and the March 15 pre-need report checked. WY mausoleum crypts at 20% added (unverified
  until checked on wyoleg.gov). IL deposits rechecked. New open items: GA 10-14 amendments effective 2026-07-01,
  the MI LFC-100 form's July 15 date vs the statute's July 1, AR per-contract quarterly fees, and five Justia pages
  behind a login wall (NJ, NM, OK) to get from official sites.
- 2026-12-15 Start-date migration. No rule is undated now. Every rule that had no effective_from (465 of them)
  carries effective_from: unknown plus verified_as_of, the date we last read it in force (its retrieved date or
  the state's last_reviewed, null if never checked). Logic is unchanged and no golden amount, date or status moved.
  Lock re-pinned with --rebaseline (keys @base to @unknown). Both engines warn only when an answer is for a date
  before verified_as_of. Coverage scores "start date known" as its own number (8 of 499 rules, 2%), separate from
  "filled and checked", and adds a start-dates row per state to the research gaps. The site banner shows both.
- 2026-12-15 Coverage pass 1, from official legislature and regulator sources where they let us read them, and
  labeled unofficial reprints (FindLaw, Cornell LII) where not. Each new rule's change_note says which. These fill
  gaps in existing law. Their start date isn't confirmed yet, so each carries effective_from: unknown and
  verified_as_of: 2026-12-15. The engines warn when an answer uses one, and coverage counts them as partial. Report due dates added: AR, CA, FL,
  HI, IN, MA, NE, NH, NM, OR, WA. Late-filing penalties: AR, CA, NM. IL Cemetery Care Act deposit amounts and
  deadline. MA perpetual care deposit timing. Pre-need trust share and deadline: OK (official), WY (unofficial,
  unverified, may be outdated after 2025 HB0181). Pre-need deadline: AR (20 business days), IL (partly checked).
  New `confirmed_none` field records where we read the law and it sets nothing: DE reports, NH deposits and
  deadline (verified), plus AZ, ME, RI, VT, WV reports and NM pre-need deadline (still pending a full read).
  Not-researched fields drop from 354 to 323. Filled-and-checked stays at 53% (640 of 1,202) because the new
  rules count as partial until their start dates are confirmed. States with the core numbers go from 30 to 31.
  Goldens rebased for the 14 states whose answers changed.
- 2026-12-15 State-first page (redesign option A): the page now opens on "What does your state require?". Pick a
  state, say whether you run a cemetery or a funeral home or you're a CPA, and see what goes into the trust, the
  deposit deadline with a worked example, the next report date, penalties and the regulator. A Timeline switch shows
  the next 12 months of report and deposit dates. Each state says how many of its fields are still open. The full
  rule detail moves to "All rules and sources". Printing the checklist uses the existing free access form. No rule
  data changed.
- 2026-12-15 Coverage report: `scripts/coverage.py` scores 24 operator-facing fields per state as filled, pending,
  not available or not researched, and ranks the gaps (docs/COVERAGE.md, data/coverage.json). The site shows a
  "Beta, coverage in progress" banner with those numbers. The "% verified" tile now says what it counts. Fixed
  the page laying out wider than a phone screen (the rule history table). No rule data changed.
- 2026-12-15 Restored citations: re-fetched each of the 41 citations pulled earlier today once, with an honest
  user-agent, 10 seconds apart. 19 loaded and are the cited sections. They're restored (AR, IL, NM, WA, plus
  sources_checked in GA, IN, NJ, PA, DC), and their "not available" notes are dropped. Where re-sourcing had
  already found an official source (DC, NJ, PA, WY), that source is kept. 22 were refused (Justia, Michigan,
  Alaska, and the AZ, GA, NY and VT agencies), so they stay "pending re-verification". robots.txt is no longer
  treated as a hard block (owner's decision). Traces only. No amounts or dates changed.
- 2026-12-15 Re-sourcing pass under the sourcing policy (tool user-agent, robots.txt checked, Crawl-delay honored):
  re-sourced and verified DC 43-106, 43-113, 3-420 (DC Council law-xml), MI 328.218, NJ 45:27-12, -13, -15 and
  the NJ deposit rules (P.L.2003 c.261, P.L.2006 c.26), PA 63 P.S. 479.13 and 480.2 (palegis.us), WY 35-8-103.
  Marked "source not available": all AR and NM items, AK statutes, IL pre-need, N.J.A.C. 13:44J-5.3, and the
  AZ, GA, MI, NY, VT and WA regulator links. NJ transfer stays unverified (P.L.2015 c.61 not readable).
- 2026-12-15 Sourcing: removed citations fetched from sites that don't permit automated agents (16 states:
  AK AR AZ DC GA IL IN MI NJ NM NY OK PA VT WA WY). Those rules are unverified, pending re-verification from
  official sources fetched under the README sourcing policy. Amounts and deadlines are unchanged.
- 2026-12-14 Independent review fixes (pre-publication):
  - Rules that are alternatives no longer add up on one sale. They now carry a `variant`: KY underground crypt,
    KS/MO garden crypts and niches, MO lawn crypt, ND/SD child spaces, ND above-ground, NV/TN/NJ special items.
  - NY: PMF and current-fund deposits apply to lot sales only (were every sale). Annual report due March 15.
  - TX: inner crypts use the $60 minimum. Pre-need seller retention is half of each payment until 10% of the
    contract, not a flat 90%.
  - OH: funeral pre-need defaults to 100%, 90% only for guaranteed-price contracts. Cemetery lines get the
    1721.211 month-of-final-payment clock.
  - IA: 100% non-guaranteed is the default, 80% guaranteed is a variant.
  - FL: the $25 floor applies per burial right, not per installment.
  - MS: private mausolea compute 5% of the mausoleum price (were $0).
  - KY: quarterly perpetual care clock. Six-month clock for cemetery merchandise.
  - NJ: deposits due by the end of the following month. Transfer rule caveat added.
  - AR, AZ, HI, IA, ID, IN, OK, SC: deposit deadlines now computable.
  - CA: minimum fund added (unverified). PA: crypt and niche minimum reading flagged.
- 2026-12-14 CA: added the 2023 endowment care deposit versions (6%, $200/$100 minimums, $6,000 cap),
  H&S 8738 as added by AB 651, in force 2023-01-01 to 2023-12-31. Sales in 2023 now use them. Pre-2023 rules not yet added.
- 2026-12-14 First dataset: 50 states and DC, researched from statutes and regulator pages. See each file's
  `unverified_items` for what's still open.

## Corrections
- 2026-12-15 CORRECTION WV/preneed/reports/wv-pn-report-biennial@unknown: Source-match sweep 2026-12-15: report name or due text reworded to say only what the cited source says. Due date unchanged.
- 2026-12-15 CORRECTION SD/preneed/reports/sd-pn-report-annual-registration@unknown: Source-match sweep 2026-12-15: report name or due text reworded to say only what the cited source says. Due date unchanged.
- 2026-12-15 CORRECTION OK/preneed/reports/ok-pn-report-prepaid-funeral-annual-report@2025-11-01: Source-match sweep 2026-12-15: report name or due text reworded to say only what the cited source says. Due date unchanged.
- 2026-12-15 CORRECTION OK/perpetual_care/reports/ok-pc-report-perpetual-care-annual-report@2023-11-01: Source-match sweep 2026-12-15: report name or due text reworded to say only what the cited source says. Due date unchanged.
- 2026-12-15 CORRECTION NH/perpetual_care/reports/nh-pc-report-copy-of-annual-financial-report-to-the-a@1994-08-07: Source-match sweep 2026-12-15: report name or due text reworded to say only what the cited source says. Due date unchanged.
- 2026-12-15 CORRECTION MI/preneed/reports/mi-pn-report-annual-cpa-report-on-escrowed-funds@2005-01-01: Source-match sweep 2026-12-15: report name or due text reworded to say only what the cited source says. Due date unchanged.
- 2026-12-15 CORRECTION MI/perpetual_care/reports/mi-pc-report-annual-endowment-and-perpetual-care-trus@2010-12-21: Source-match sweep 2026-12-15: report name or due text reworded to say only what the cited source says. Due date unchanged.
- 2026-12-15 CORRECTION IL/perpetual_care/reports/il-pc-report-illinois-cemetery-care-act-annual-report@2002-01-01: Source-match sweep 2026-12-15: report name or due text reworded to say only what the cited source says. Due date unchanged.
- 2026-12-15 CORRECTION HI/preneed/reports/hi-pn-report-audited-financial-statement@unknown: Source-match sweep 2026-12-15: report name or due text reworded to say only what the cited source says. Due date unchanged.
- 2026-12-15 CORRECTION HI/preneed/reports/hi-pn-report-actuarial-study@unknown: Source-match sweep 2026-12-15: report name or due text reworded to say only what the cited source says. Due date unchanged.
- 2026-12-15 CORRECTION HI/perpetual_care/reports/hi-pc-report-actuarial-study@unknown: Source-match sweep 2026-12-15: report name or due text reworded to say only what the cited source says. Due date unchanged.
- 2026-12-15 CORRECTION GA/perpetual_care/reports/ga-pc-report-trustee-annual-financial-report-to-the-s@2005-06-08: Source-match sweep 2026-12-15: report name or due text reworded to say only what the cited source says. Due date unchanged.
- 2026-12-15 CORRECTION AL/preneed/reports/al-pn-report-annual-activity@unknown: Source-match sweep 2026-12-15: report name or due text reworded to say only what the cited source says. Due date unchanged.
- 2026-12-15 LOCK REBASELINE (695 versions): Research pass 2 (20 agents, 2026-12-15): 134 rule versions moved from @unknown to the effective date printed in the source's history line, 93 new rules from statute text, ND and SD perpetual care deadlines replaced by confirmed_none (the law sets no day count). Nine in-place corrections are logged separately above.
- 2026-12-15 CORRECTION NV/perpetual_care/reports/nv-pc-report-annual-financial-statement-to-the-admini@unknown: Due text corrected: NRS 452.160(3) sets no due date.
- 2026-12-15 CORRECTION IN/perpetual_care/deposit_deadline/in-pc-deposit-deadline@unknown: Deadline set to 30 days after the end of the month payment was received (IC 23-14-48-3(b), 2020 State Board compilation).
- 2026-12-15 CORRECTION IL/preneed/trust_rules/il-pn-services@unknown: Funeral pre-need trust share 85% to 95% per the IL Comptroller's consumer guide. The old 85% came from a 2011 GAO survey. Still unverified until 225 ILCS 45 is read.
- 2026-12-15 CORRECTION GA/preneed/trust_rules/ga-pn-cemetery-services@unknown: Transcription gap: wholesale_multiple null to 1.2. O.C.G.A. 10-14-7(a)(5) sets at least 120% of wholesale (FindLaw).
- 2026-12-15 CORRECTION GA/preneed/reports/ga-pn-report-trustee-annual-financial-report-to-the-s@unknown: Research pass 2: report rule re-read against O.C.G.A. 10-14 (FindLaw) and GA rules (Cornell LII).
- 2026-12-15 CORRECTION CA/perpetual_care/deposits/ca-scattering@2023-01-01: Marked prior_version: unknown. The 2023 version is the earliest we have, so earlier sales now use it with a warning instead of finding no rule.
- 2026-12-15 CORRECTION CA/perpetual_care/deposits/ca-niche@2023-01-01: Marked prior_version: unknown. The 2023 version is the earliest we have, so earlier sales now use it with a warning instead of finding no rule.
- 2026-12-15 CORRECTION CA/perpetual_care/deposits/ca-grave@2023-01-01: Marked prior_version: unknown. The 2023 version is the earliest we have, so earlier sales now use it with a warning instead of finding no rule.
- 2026-12-15 CORRECTION CA/perpetual_care/deposits/ca-crypt@2023-01-01: Marked prior_version: unknown. The 2023 version is the earliest we have, so earlier sales now use it with a warning instead of finding no rule.
- 2026-12-15 CORRECTION AR/preneed/reports/ar-pn-report-prepaid-funeral-annual-report@unknown: Wording only: the due text now names the Insurance Commissioner and the fee tiers (23-40-119). The date is still March 15.
- 2026-12-15 LOCK REBASELINE (601 versions): Start-date migration: every rule that had no effective_from now carries effective_from: unknown plus verified_as_of (the date we last read it in force, or null if never checked). Keys move from @base to @unknown. Rule logic is unchanged.
- 2026-12-15 CORRECTION IL/perpetual_care/deposit_deadline/il-pc-deposit-deadline@base: Filled a gap: the record said 'Not captured'. Replaced by il-pc-deposit-deadline@unknown (760 ILCS 100/4: 30 days after the close of the month of final payment), start date not yet confirmed.
- 2026-12-14 LOCK REBASELINE (576 versions): Pre-publication. Fingerprint now also covers variant, months, retention, per-rule deposit deadlines, penalty report_id and section status. Same commit applies the independent review fixes listed under Unreleased.

## Golden rebases
- 2026-12-15 AR: Wording only: source notes reworded.
- 2026-12-15 AK: Wording only: source notes reworded.
- 2026-12-15 NJ: Source-match sweep 2026-12-15: wording only.
- 2026-12-15 IL: Source-match sweep 2026-12-15: wording only.
- 2026-12-15 WY: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 WV: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 WI: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 WA: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 VT: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 VA: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 UT: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 TX: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 TN: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 SD: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 SC: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 RI: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 PA: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 OR: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 OK: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 OH: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 NY: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 NV: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 NM: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 NJ: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 NH: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 NE: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 ND: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 NC: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 MT: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 MS: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 MO: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 MN: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 MI: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 ME: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 MD: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 MA: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 LA: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 KY: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 KS: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 IN: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 IL: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 ID: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 IA: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 HI: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 GA: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 FL: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 DE: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 DC: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 CT: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 CO: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 CA: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 AZ: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 AR: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 AL: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 AK: Source-match sweep 2026-12-15: wording and verified flags. No amounts changed.
- 2026-12-15 WY: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 WV: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 WI: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 WA: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 VT: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 VA: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 UT: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 TX: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 TN: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 SD: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 SC: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 RI: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 PA: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 OR: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 OK: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 OH: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 NY: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 NV: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 NM: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 NJ: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 NH: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 NE: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 ND: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 NC: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 MT: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 MS: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 MO: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 MN: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 MI: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 ME: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 MD: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 MA: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 LA: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 KY: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 KS: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 IN: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 IL: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 ID: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 IA: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 HI: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 GA: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 FL: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 DE: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 DC: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 CT: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 CO: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 CA: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 AZ: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 AR: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 AL: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 AK: Research pass 2 (2026-12-15): rules filled, corrected or dated from statute text. See CHANGELOG.
- 2026-12-15 WY: Browser reads (2026-12-15): rules checked or added. See CHANGELOG.
- 2026-12-15 IL: Browser reads (2026-12-15): rules checked or added. See CHANGELOG.
- 2026-12-15 AR: Browser reads (2026-12-15): rules checked or added. See CHANGELOG.
- 2026-12-15 AK: Browser reads (2026-12-15): rules checked or added. See CHANGELOG.
- 2026-12-15 WY: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 WV: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 WI: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 WA: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 VT: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 VA: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 UT: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 TX: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 TN: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 SD: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 SC: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 RI: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 PA: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 OR: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 OK: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 OH: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 NY: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 NV: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 NM: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 NJ: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 NH: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 NE: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 ND: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 NC: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 MT: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 MS: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 MO: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 MN: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 MI: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 ME: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 MD: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 MA: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 LA: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 KY: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 KS: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 IN: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 IL: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 ID: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 IA: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 HI: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 GA: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 FL: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 DE: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 DC: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 CT: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 CO: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 CA: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 AZ: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 AR: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 AL: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 AK: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of in traces, warning for dates before a rule's check date. No amounts changed.
- 2026-12-15 WY: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 WV: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 WI: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 WA: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 VT: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 VA: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 UT: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 TX: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 TN: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 SD: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 SC: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 RI: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 PA: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 OR: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 OK: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 OH: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 NY: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 NV: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 NM: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 NJ: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 NH: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 NE: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 ND: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 NC: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 MT: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 MS: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 MO: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 MN: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 MI: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 ME: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 MD: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 MA: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 LA: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 KY: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 KS: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 IN: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 IL: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 ID: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 IA: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 HI: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 GA: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 FL: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 DE: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 DC: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 CT: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 CO: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 CA: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 AZ: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 AR: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 AL: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 AK: Start-date migration (2026-12-15): rule keys @base to @unknown, verified_as_of added to traces. No amounts changed.
- 2026-12-15 WY: Coverage pass 1 (2026-12-15): filled gaps from the statute; new rules carry effective_from unknown. See CHANGELOG.
- 2026-12-15 WA: Coverage pass 1 (2026-12-15): filled gaps from the statute; new rules carry effective_from unknown. See CHANGELOG.
- 2026-12-15 OR: Coverage pass 1 (2026-12-15): filled gaps from the statute; new rules carry effective_from unknown. See CHANGELOG.
- 2026-12-15 OK: Coverage pass 1 (2026-12-15): filled gaps from the statute; new rules carry effective_from unknown. See CHANGELOG.
- 2026-12-15 NM: Coverage pass 1 (2026-12-15): filled gaps from the statute; new rules carry effective_from unknown. See CHANGELOG.
- 2026-12-15 NH: Coverage pass 1 (2026-12-15): filled gaps from the statute; new rules carry effective_from unknown. See CHANGELOG.
- 2026-12-15 NE: Coverage pass 1 (2026-12-15): filled gaps from the statute; new rules carry effective_from unknown. See CHANGELOG.
- 2026-12-15 MA: Coverage pass 1 (2026-12-15): filled gaps from the statute; new rules carry effective_from unknown. See CHANGELOG.
- 2026-12-15 IN: Coverage pass 1 (2026-12-15): filled gaps from the statute; new rules carry effective_from unknown. See CHANGELOG.
- 2026-12-15 IL: Coverage pass 1 (2026-12-15): filled gaps from the statute; new rules carry effective_from unknown. See CHANGELOG.
- 2026-12-15 HI: Coverage pass 1 (2026-12-15): filled gaps from the statute; new rules carry effective_from unknown. See CHANGELOG.
- 2026-12-15 FL: Coverage pass 1 (2026-12-15): filled gaps from the statute; new rules carry effective_from unknown. See CHANGELOG.
- 2026-12-15 CA: Coverage pass 1 (2026-12-15): filled gaps from the statute; new rules carry effective_from unknown. See CHANGELOG.
- 2026-12-15 AR: Coverage pass 1 (2026-12-15): filled gaps from the statute; new rules carry effective_from unknown. See CHANGELOG.
- 2026-12-15 WY: Coverage pass 1 (2026-12-15): filled gaps from the statute (reports, deposits or pre-need rules). See CHANGELOG.
- 2026-12-15 WA: Coverage pass 1 (2026-12-15): filled gaps from the statute (reports, deposits or pre-need rules). See CHANGELOG.
- 2026-12-15 OR: Coverage pass 1 (2026-12-15): filled gaps from the statute (reports, deposits or pre-need rules). See CHANGELOG.
- 2026-12-15 OK: Coverage pass 1 (2026-12-15): filled gaps from the statute (reports, deposits or pre-need rules). See CHANGELOG.
- 2026-12-15 NM: Coverage pass 1 (2026-12-15): filled gaps from the statute (reports, deposits or pre-need rules). See CHANGELOG.
- 2026-12-15 NH: Coverage pass 1 (2026-12-15): filled gaps from the statute (reports, deposits or pre-need rules). See CHANGELOG.
- 2026-12-15 NE: Coverage pass 1 (2026-12-15): filled gaps from the statute (reports, deposits or pre-need rules). See CHANGELOG.
- 2026-12-15 MA: Coverage pass 1 (2026-12-15): filled gaps from the statute (reports, deposits or pre-need rules). See CHANGELOG.
- 2026-12-15 IN: Coverage pass 1 (2026-12-15): filled gaps from the statute (reports, deposits or pre-need rules). See CHANGELOG.
- 2026-12-15 IL: Coverage pass 1 (2026-12-15): filled gaps from the statute (reports, deposits or pre-need rules). See CHANGELOG.
- 2026-12-15 HI: Coverage pass 1 (2026-12-15): filled gaps from the statute (reports, deposits or pre-need rules). See CHANGELOG.
- 2026-12-15 FL: Coverage pass 1 (2026-12-15): filled gaps from the statute (reports, deposits or pre-need rules). See CHANGELOG.
- 2026-12-15 CA: Coverage pass 1 (2026-12-15): filled gaps from the statute (reports, deposits or pre-need rules). See CHANGELOG.
- 2026-12-15 AR: Coverage pass 1 (2026-12-15): filled gaps from the statute (reports, deposits or pre-need rules). See CHANGELOG.
- 2026-12-15 PA: Restored citations re-fetched 2026-12-15 (traces only: source, verified)
- 2026-12-15 NM: Restored citations re-fetched 2026-12-15 (traces only: source, verified)
- 2026-12-15 IL: Restored citations re-fetched 2026-12-15 (traces only: source, verified)
- 2026-12-15 AR: Restored citations re-fetched 2026-12-15 (traces only: source, verified)
- 2026-12-15 WY: Traces only: re-sourced from official sites that permit automated agents (source, verified). No amounts or dates changed.
- 2026-12-15 PA: Traces only: re-sourced from official sites that permit automated agents (source, verified). No amounts or dates changed.
- 2026-12-15 NJ: Traces only: re-sourced from official sites that permit automated agents (source, verified). No amounts or dates changed.
- 2026-12-15 MI: Traces only: re-sourced from official sites that permit automated agents (source, verified). No amounts or dates changed.
- 2026-12-15 WY: Traces only: source removed and verified=false for citations fetched from sites that don't permit automated agents. No amounts or dates changed.
- 2026-12-15 PA: Traces only: source removed and verified=false for citations fetched from sites that don't permit automated agents. No amounts or dates changed.
- 2026-12-15 NY: Traces only: source removed and verified=false for citations fetched from sites that don't permit automated agents. No amounts or dates changed.
- 2026-12-15 NM: Traces only: source removed and verified=false for citations fetched from sites that don't permit automated agents. No amounts or dates changed.
- 2026-12-15 NJ: Traces only: source removed and verified=false for citations fetched from sites that don't permit automated agents. No amounts or dates changed.
- 2026-12-15 MI: Traces only: source removed and verified=false for citations fetched from sites that don't permit automated agents. No amounts or dates changed.
- 2026-12-15 IL: Traces only: source removed and verified=false for citations fetched from sites that don't permit automated agents. No amounts or dates changed.
- 2026-12-15 AR: Traces only: source removed and verified=false for citations fetched from sites that don't permit automated agents. No amounts or dates changed.
- 2026-12-15 AK: Traces only: source removed and verified=false for citations fetched from sites that don't permit automated agents. No amounts or dates changed.
- 2026-12-14 All states: re-pinned before publication after the independent review fixes (see Unreleased). Added cases for each finding.
- 2026-12-14 All states: pins rewritten before first publication after correcting retrieved and last_reviewed dates from 2026-12-15 to 2026-12-14 (research was done 2026-12-14 ET). No rule logic changed (lock ok).
