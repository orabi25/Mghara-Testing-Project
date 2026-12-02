# Mghara.com — Exploratory Testing Findings
Session: 2 Dec 2026, 01:49–02:11 EET, desktop (1438px / 1920px), Chrome.
35 findings: 3 Critical, 6 High, 15 Medium, 11 Low.
Side effects: ONE real test order created by the checkout bug itself — ORD-S636-261201-000001 (823.00 EGP, COD, unconfirmed, no cancel button). ONE test account: "QA Test" / qa.test@example.com. No payments made.

## CRITICAL
- B1 — Checkout accepts an invalid phone and places an order with no review step. /checkout → /orders/ORD-S636-261201-000001. Steps: add 399 EGP charger, qty 2, checkout, name "QA Test", phone "123", fake Cairo address, COD, click "تأكيد الطلب و الدفع عند الاستلام". Expected: phone rejected, review step before ordering. Actual: order ORD-S636-261201-000001 created instantly (823 EGP COD); no review screen; no cancel control on tracking page.
- B2 — Default listings view renders no results and breaks global search. /listings + every homepage search (/listings?category=&q=موبايل). Page says "Showing 1 to 16 of 279 results" with 18 pages of pagination but the results area is blank — no cards, no count, no empty-state. Products view works (/listings?view=products — 2,621 products); the default "places" view is broken and homepage search feeds it.
- B3 — "جني المغارة" AI assistant completely non-functional. Any page (tested /d/events). Sample chip "نفسي في برجر تحت 150", typed "عايز مطعم قريب", "asdfqwer" — all return "معلش، حصلت مشكلة في الاتصال. جرّب تاني كمان شوية، أو استخدم البحث اللي فوق." while the header claims "متصل بالبيانات الحية" with a green dot.

## HIGH
- B4 — Out-of-stock products listed as purchasable, no stock badge on listings grid. /listings?view=products, /d/stores/smart-egytech. 11 of 12 add attempts failed with toast "نفد من المخزون"; store pages DO show badges — inconsistent.
- B5 — Product cards have no detail page. /listings?view=products. Image/title not links; clicking does nothing; only "+ أضف للسلة" works.
- B6 — No ratings data anywhere, yet rating filters/sorts and rated examples are advertised. /d/stores "4.5 وأعلى" → 0 of 279 stores; no card shows a numeric rating; homepage Genie example cites 4.5 / 4.8 ratings; Smart-EgyTech shows 0.0 yet labelled "(موثق)".
- B7 — Most advertised "doors" are empty. /real-estate (0), /jobs (0), /d/events (0), /restaurants (0 within 8 km), /emergency (0), auctions (0), /deals (no offers), /guides (no articles) — all still promoted on the homepage.
- B9 — Registration activates instantly with no email verification. /register with qa.test@example.com (cannot receive mail) → /account immediately usable; banner only: "إيميلك لسه مش مؤكّد".
- B10 — Cart quantity typed in the box does not update totals until Enter; misleading toast "تم تحديث الكمية وتطبيق سعر الجملة." although unit price unchanged (399). /cart. After Enter totals correct (2×399+25=823).

## MEDIUM
- B8 — "Continue with Google" sign-in does not exist. /login and /register checked fully (incl. text search for Google/جوجل): only email/password + phone-code link. (Filed as Medium.)
- B11 — Product images wrong/mismatched: first three Nile products share one generic iPhone photo; "سامسونج Galaxy A57 5G" shows a crossword/newspaper photo; the cart line for the charger shows the crossword photo too.
- B12 — Copy-paste/placeholder content: nearly every store described "متجر إلكترونيات على مغارة" regardless of type; Smart-EgyTech described as home appliances but sells car parts/sports/cameras; Home.Tech descriptions scraped from another marketplace, truncated mid-sentence; /p/about is one sentence "المنصة لا تبيع" while the site takes orders.
- B13 — Merchant flow claims don't match signup. /sell promises mobile verification, review/approval, category+package choice; /register?persona=seller is the plain generic form — no business fields, no verification, instant activation; pricing absent ("الباقات وأسعارها تُعلن قريبًا").
- B14 — Pagination ignores the `page` parameter. /listings?view=products&page=2 shows page 1; real parameter is `product_page`.
- B15 — Special-character search silently ignored, inconsistent between views: products view returns all 2,621 products for q=@#$%^&*; places view returns 0 with no message.
- B16 — Claim-your-business search finds nothing even for an exact existing store ("Smart-EgyTech"). /claim-business — no results, no count, no empty-state.
- B17 — Advertise form labels two fields with no inputs: "القسم" and "المساحة" are bare labels. /advertise.
- B18 — Floating Genie button covers key content: grand total on /cart and /checkout partially hidden; panel auto-opens on store pages.
- B19 — Toast layout broken for long names: text overflows/wraps mid-word, ⚠️ lands mid-text, × overlaps the name; success toast repeats "1 قطعة = 1 قطعة".
- B20 — Legal pages contradict the product: policies say "منصة وسيطة لا تبيع المنتجات ولا تحصّل قيمتها" while checkout takes card/wallet payment and tracking shows a mghara courier with live GPS.
- B21 — RFQ form contains test data and a raw field name: sector list includes literal "test"; requester-name label is the raw string "requester_name"; deadline uses US mm/dd/yyyy on an Arabic form. /rfq/create.
- B22 — "اقترح باب" opens the AI chat instead of a suggestion form (homepage doors section) — and that chat is broken (B3).
- B23 — "فعّل الإشعارات" footer button does nothing: no permission prompt, toast, or state change.
- B24 — App-store links don't exist; app story contradicts itself: homepage has only "التطبيق قريبًا…" text with no buttons, while /demo advertises "تطبيق للتاجر" as if it exists.

## LOW
- B25 — Arabic grammar/number formatting: "1 موردين", "1 أصناف", "في سلتك 2 منتج", quantity "2.000000×" on tracking page, "1 قطعة = 1 قطعة" toasts.
- B26 — Site-wide validation is the browser's native English tooltip ("Please fill out this field.") instead of Arabic inline errors (login, forgot password, quick chat, RFQ, Genie). Registration is the exception with good Arabic errors.
- B27 — Country dropdown duplicates ("كوراساو", "صربيا" twice each); Egypt buried near the end. /register.
- B28 — Headings render with a strikethrough-like decorative stroke; "طوارئ24ساعة" missing space; listings count "Showing1to16of2621results" missing spaces.
- B29 — Checkout line item shows empty parentheses "2× شاحن نيل فون 25 وات()"; checkout form has no email field.
- B30 — Store page gaps: no directions button; address is only "مصر"; generated-looking store email; cover image is a product photo; category chips overflow with horizontal scrollbar; "أنشطة مشابهة" section renders empty.
- B31 — 404 page has no header/footer/navigation (only home/back links) — a dead end, though clean and branded.
- B32 — Mixed Arabic/English throughout: "Alibaba RFQ", "Daleel Masr", "Claim Your Business" eyebrow, English product names/descriptions.
- B33 — Sort options that cannot work with current data: "التقييم" / "الأقرب ليك دلوقتي" / "الأعلى تقييم" with no ratings or location data.
- B34 — Product title encoding artifact: "130¬∞ Wide Angle" (degree symbol renders as ¬∞).
- B35 — Homepage hero search placeholder truncated ("مشويات، شقة، سباك…"); Genie header subtitle clipped at panel edge (1438px viewport).

## Covered, no issues
Branded 404 (no raw errors); registration validation (invalid email, password meter, mismatch, duplicate-email Arabic message); cart math (399+25=424; 2×399+25=823) and removal/empty state; empty-field submit blocking (native validation); homepage + merchant FAQ answers match; policy pages exist and are complete (dated 2026-11-26); all footer links resolve; emergency numbers correct (123, 122, 180, 129, 121, 125, 01221111256) and tabs work; jobs/real-estate filters return proper empty states; store category counts and pagination math consistent; "المتوفر فقط" filter works; deals empty state proper; order tracking page exists with timeline.

## Blocked / not tested
Logged-in areas beyond the post-registration dashboard (profile edit, addresses, favorites, orders list, logged-in checkout) — no session could be established (no Google sign-in exists; phone-code login needs his real phone). Multi-store cart — only 1 of 12 products in stock. Checkout invalid-email — no email field exists. Demo/claim/advertise forms not submitted (no-spam rule). Theme toggle, language dropdown, country dialog, "حدد موقعي" not tested.
