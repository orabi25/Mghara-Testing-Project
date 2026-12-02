# RoboTest AI outputs — Mghara session 2 (2026-12-02)

All produced on robotestai.com (Gemini gemini-3.5-flash) during the session-2 bug hunt.
The session hit a ~10-minute RoboTest maintenance window and repeated Gemini 503
"high demand" errors; everything below was still delivered.

## 1. Generated test cases — 123 mghara cases
Stored in the RoboTest generator (account total 178 incl. 55 older Guru99 cases).
- Batch A — Regression for findings 1–4: 20 cases (TC_001_1–TC_020_1). Exported to CSV
  (browser_downloads, 14 KB) and imported into the Peer Review pool.
- Batch B — Logged-in customer journey: 39 cases. Notable: SQL injection and XSS payload
  cases for profile fields, password-change set, favorites sync, order-history filters.
  Gap noted by the tool itself: no explicit forgot-password case, no login happy path.
- Batch C — Mobile-only flows: 44 cases (intro splash, hamburger menu, bottom nav, mobile cart).
- Batch D — Checkout validation: 20 fallback cases, Name and Phone fields only
  (empty/short/long/invalid prefix/letters/symbols/spaces/SQLi/XSS/boundary).
  Missing: city/address/payment-method coverage.

## 2. AI Test Plan (Test Architect)
11 sections covering all 11 findings plus the coverage areas: scope, strategy,
environment (mobile 390px, desktop 1440px, ar-EG, RTL), task allocation TSK-01–TSK-09,
schedule 2026-12-03 → 2026-12-10, risks RSK-01–RSK-05 (city-dropdown DOM overload and
unvalidated phone data both HIGH/HIGH; the plan cites the Egyptian mobile regex
^(+201|01)[0125][0-9]{8}$), entry/exit criteria (100% of the 11 defects re-tested;
homepage load < 2000ms; all validation messages in Arabic).

## 3. Peer Review (ran on the 20 Batch-A cases against the 11 findings)
- Quality Score: 52/100 — Status: NEEDS WORK — Coverage: Partial — Critical gaps: 8
- Core criticism: the submitted pool covers bugs 1–4 only; bugs 5–11 (phone validation,
  OTP sync, city dropdown, Genie relevance, registration button state, jobs pre-fill,
  localized tooltips) had zero coverage in the pool. (Batches B–D were generated after
  the pool was loaded and do cover several of these areas.)
- The 8 critical gaps: phone validation & propagation; OTP state sync; city dropdown
  virtualization/DOM cap; Genie intent matching; registration submit state sync;
  jobs pre-fill mapping; localized HTML5 tooltips; COD phone-field XSS/injection.
- 12 reinforcement cases proposed (phone "abc" rejection, OTP purge, dropdown
  virtualization, Genie relevance filter, Arabic localization, XSS in phone inputs, …).

## 4. Bug Reporter — formatted reports
- Finding 7 (city dropdown): verdict "Fix now", severity High, category Functional.
  Title: "Address Form City Dropdown Renders 236,799 DOM Options Causing Unusable UI
  and DOM Bloat".
- Finding 5 (profile phone "abc"): verdict "Fix now", severity Critical, priority High.
  Title: "Profile Form Accepts Non-Numeric Phone Number and Propagates Invalid Value
  to OTP and Checkout Forms".
- The tool flags both with "No evidence quoted" — the evidence lives in Jira (MG2-6/MG2-7
  screenshots), not inside RoboTest.
