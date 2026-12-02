# Mghara.com — Session 2 Findings (2 Dec 2026)

A second pass over **mghara.com**, run with different methods from session 1:

1. **Scripted automation (Playwright, Python)** — repeatable probes of the public site and the logged-in account area.
2. **A live exploratory logged-in journey** — registration, profile, addresses, jobs, notifications.
3. **RoboTest AI** — 123 test cases generated from the findings, a full test plan, and a Peer Review (52/100). The 89 black-box cases were imported into Jira and executed in waves; executed cases that passed were removed from Jira — the delivery is bugs only.

Test account used: a dedicated QA account; every change made during testing was restored afterwards.

## New bugs found (12) — all filed in the same Jira project (MG)

| Bug | Jira | Severity | Summary |
|---|---|---|---|
| BUG_01 | MG-38 | Medium | The Genie chat bubble covers the Search button on the mobile products listing |
| BUG_02 | MG-39 | Low | Homepage loads in ~6.1s vs ~1.2s for the listings page (same connection) |
| BUG_03 | MG-40 | Low | 27 of 30 homepage images have no alt text |
| BUG_04 | MG-41 | Low | Mobile intro splash gates the whole site and its main button is cut off |
| BUG_05 | MG-42 | High | Profile accepts an invalid phone ("abc", "123", "+15550199") and saves it |
| BUG_06 | MG-43 | Medium | Address city dropdown contains 236,799 DOM options, 213,955 of them blank |
| BUG_07 | MG-44 | Low | The Genie returns a medical knee brace as a result for a charger query |
| BUG_08 | MG-45 | Low | Jobs page pre-fills the headline with the user's personal name |
| BUG_09 | MG-46 | Low | Empty address submit shows the browser's English validation tooltip on the Arabic form |
| BUG_10 | MG-47 | Medium | The address form itself accepts letters ("abc") as the recipient phone and saves the address |
| BUG_11 | MG-37 | Medium | Password can be changed without entering the current password |
| BUG_12 | MG-36 | Medium | Password change accepts a mismatched confirmation and applies the new password |

BUG_11 and BUG_12 were found by **executing the RoboTest-generated cases** (TC_034_1 / TC_036_1) against the live site; the test account's password was restored and verified after each.

## Retest of a session-1 bug

- **MG-2 (default listings view renders blank) is FIXED** — the view now renders store cards; a retest comment with a proof screenshot was added to the issue.

## Verified working (executed cases that passed)

- Logout works; direct access to /account while logged out redirects to login.
- Profile security: SQL-injection and XSS payloads in the name field are stored as plain text (no breakage, no script execution); a too-short password is rejected; an empty password change is treated as "leave unchanged"; unsaved profile edits are not persisted when navigating away.
- Mobile: hamburger menu opens with its categories; the bottom navigation bar stays visible while scrolling; the intro splash does not reappear after a refresh once dismissed; no horizontal overflow in landscape.
- Language switch to English works (page direction flips to LTR).
- The OTP section shows the same phone number as the profile (in sync after a restore).

## Observation (reported, not filed as a bug)

- The product page's "Add to favorites" button adds the item to the wish list ("مفضلتي"), while the dedicated "Favorites" section of the account stays empty — ambiguous design, documented here rather than filed.

## Not executed (honest limits)

- Mobile cart cases (badge counter, quantity controls): the mobile product grid did not expose product links to the automation; cart behaviour itself was covered in session 1.
- Address-form boundary probes (150-character address line, default-address toggle): the form's real field structure was mapped (`phone`, `address_line`), but the automated fill did not complete reliably; the form's validation defects that matter are filed as MG-43/MG-46/MG-47.
- Checkout-validation cases: covered by session 1's critical MG-1 (a real order created with phone "123"); session 2 probed the checkout without ever submitting an order.

## Consolidation note

Session 2 originally ran in a second Jira project (MG2). On completion, all 12 bugs were **moved into the original MG project** (MG-36–MG-47) with their screenshots and comments intact, the executed test-case issues were deleted, and the MG2 project was removed. Final state: **one Jira project, 47 bugs, bugs only.**
