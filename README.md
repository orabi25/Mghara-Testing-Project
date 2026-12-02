# Mghara.com — Exploratory Testing Project

Exploratory testing of **[mghara.com](https://mghara.com)** — an Egyptian online marketplace/directory (stores, restaurants, services, real estate, cars and technicians) — performed as a real client-style engagement: one focused session with full bug reporting on Jira and screenshot evidence for every bug.

## Results at a glance

| | |
|---|---|
| **Bugs found** | **35** |
| Critical | 3 |
| High | 6 |
| Medium | 15 |
| Low | 11 |
| Screenshot evidence | 34 of 35 bugs (the remaining one is intermittent — documented with a retest note) |
| Test session | 2 Dec 2026, 01:49–02:11 EET, Chrome (desktop) |

## The 3 critical bugs

1. **Checkout creates a real order with an invalid phone number** — no phone validation, no order-review step, and no way to cancel the order afterwards. A test order (823 EGP, cash on delivery) was created by simply entering the phone `123`.
2. **The default listings page renders completely blank** — it claims "Showing 1 to 16 of 279 results" over 18 pages but shows zero cards, and every homepage search lands on this broken view.
3. **The "Genie of Mghara" AI assistant failed every query** with a connection error while its header claimed it was "connected to live data" (later retests showed it is intermittent).

## What I did

- Ran a charter-driven **exploratory testing session** covering: homepage and global search, listings (places + products views), product/cart/checkout flows, registration and login, merchant ("sell") flow, claim-your-business, advertise and RFQ forms, the AI assistant, legal/about pages, and the 404 page.
- Filed all 35 defects on **Jira** (project `MG`), each with clear reproduction steps, expected vs actual results, and a severity rating.
- Captured a **real screenshot for every reproducible bug** and attached it to its Jira issue.

## Repository contents

- `findings.md` — the full session findings: all 35 bugs, the areas covered with no issues, and what could not be tested (and why).
- `screenshots/` — the screenshot evidence, one file per Jira issue (`MG-01-…` → issue `MG-1`, and so on). MG-3 has no screenshot: the Genie error is intermittent and did not reproduce on retest, which is documented on the issue itself.
- `docs/` — supporting documents from the engagement.

## Jira project

All 35 bugs are tracked here, each with its screenshot attached:
**[Mghara project board](https://aorabi110.atlassian.net/jira/software/projects/MG/boards/5)** (issues `MG-1` – `MG-35`)

## Notes

- Testing side effects were kept minimal and transparent: one test account and one test order (`ORD-S636-261201-000001`, cash on delivery, no payment made) — the order exists because of critical bug #1 itself, and the note asking the team to cancel it is documented on the issue.
- Logged-in areas beyond the post-registration dashboard could not be tested: the site has no social sign-in, and phone-code login requires a real phone.

## Skills & tools used

Exploratory testing · Test reporting · Jira · Defect lifecycle · Screenshot evidence capture (browser automation) · Arabic/English technical writing
