# Mghara.com — Exploratory Testing Project

Exploratory testing of **[mghara.com](https://mghara.com)** — an Egyptian online marketplace/directory (stores, restaurants, services, real estate, cars and technicians) — performed as a real client-style engagement: two sessions with full bug reporting on Jira and screenshot evidence for every bug.

## Results at a glance

| | |
|---|---|
| **Bugs found** | **47** (35 in session 1 + 12 in session 2) |
| Critical | 3 |
| High | 7 |
| Medium | 20 |
| Low | 17 |
| Screenshot evidence | Attached to the Jira issues (session 1: 34 of 35 — the remaining one is intermittent, documented with a retest note) |
| Test sessions | Session 1: 2 Dec 2026, 01:49–02:11 EET, Chrome (desktop). Session 2: 2 Dec 2026 — scripted Playwright automation, a live logged-in journey, and RoboTest AI case generation + execution |

## The 3 critical bugs

1. **Checkout creates a real order with an invalid phone number** — no phone validation, no order-review step, and no way to cancel the order afterwards. A test order (823 EGP, cash on delivery) was created by simply entering the phone `123`.
2. **The default listings page renders completely blank** — it claims "Showing 1 to 16 of 279 results" over 18 pages but shows zero cards, and every homepage search lands on this broken view.
3. **The "Genie of Mghara" AI assistant failed every query** with a connection error while its header claimed it was "connected to live data" (later retests showed it is intermittent).

## What I did

- Ran a charter-driven **exploratory testing session** covering: homepage and global search, listings (places + products views), product/cart/checkout flows, registration and login, merchant ("sell") flow, claim-your-business, advertise and RFQ forms, the AI assistant, legal/about pages, and the 404 page.
- Filed all 35 defects on **Jira** (project `MG`), each with clear reproduction steps, expected vs actual results, and a severity rating.
- Captured a **real screenshot for every reproducible bug** and attached it to its Jira issue.

## Session 2 — automation, logged-in journey, RoboTest AI

A second pass with different methods: scripted Playwright probes, a live logged-in journey on a dedicated test account, and 123 RoboTest AI test cases (89 black-box cases imported into Jira and executed in waves). It found **12 more bugs** (MG-36–MG-47) — including two password-change defects found by executing the generated cases — and confirmed a session-1 critical bug (the blank listings view, MG-2) is now **fixed**. Full details: `findings-session2.md`.

## Repository contents

- `findings.md` — the session 1 findings: all 35 bugs, the areas covered with no issues, and what could not be tested (and why).
- `findings-session2.md` — the session 2 findings: the 12 new bugs, what was verified working, and what could not be executed (and why).
- `screenshots/` — session 1 screenshot evidence, one file per Jira issue (`MG-01-…` → issue `MG-1`, and so on). MG-3 has no screenshot: the Genie error is intermittent and did not reproduce on retest, which is documented on the issue itself.
- `session2/screenshots/` — session 2 evidence and execution screenshots.
- `session2/robotest-outputs.md` — what RoboTest AI produced in session 2 (test plan summary, generation batches, bug reports, Peer Review).
- `scripts/` — the Playwright automation scripts used in session 2 (probes, the RoboTest-cases runner, and the execution waves).

## Jira project

All 47 bugs are tracked in one project, each with its evidence attached:
**[Mghara project board](https://aorabi110.atlassian.net/jira/software/projects/MG/boards/5)** (issues `MG-1` – `MG-47`)

## Notes

- Testing side effects were kept minimal and transparent: one test account and one test order (`ORD-S636-261201-000001`, cash on delivery, no payment made) — the order exists because of critical bug #1 itself, and the note asking the team to cancel it is documented on the issue.
- Logged-in areas beyond the post-registration dashboard could not be tested: the site has no social sign-in, and phone-code login requires a real phone.

## Skills & tools used

Python · Playwright · Chromium · RoboTest AI · Jira · GitHub
