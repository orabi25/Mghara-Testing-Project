#!/usr/bin/env python3
"""Cart family (mobile, guest) via the product page + favorites via product page (desktop, logged in)."""
import json
from playwright.sync_api import sync_playwright

BASE = "https://mghara.com"
EXE = "/home/hatch/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"
SHOTS = "/home/hatch/workspace/mghara-testing/session2/exec-shots"
EMAIL, PASSWORD = "qa.test2@example.com", "QaTest@2026x"
results = []

def log(rid, verdict, note):
    results.append({"id": rid, "verdict": verdict, "note": note})
    print(f"{rid} [{verdict}] {note}", flush=True)

def first_product(page):
    return page.evaluate("""() => { const links = [...document.querySelectorAll('a')].filter(a => /\\/p\\//.test(a.getAttribute('href')||''));
        const t = links.find(a => (a.innerText||'').includes('نيل فون')) || links[0];
        return t ? t.getAttribute('href') : null; }""")

def cart_text(page):
    return page.evaluate("""() => document.body.innerText.replace(/\\s+/g,' ').slice(0, 400)""")

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=EXE, proxy={"server": "http://127.0.0.1:8888"},
                          args=["--ignore-certificate-errors"])
    # ---------- MOBILE CART (guest)
    mctx = b.new_context(viewport={"width": 390, "height": 844}, locale="ar-EG",
                         timezone_id="Africa/Cairo", ignore_https_errors=True,
                         is_mobile=True, has_touch=True,
                         user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15")
    mp = mctx.new_page()
    try:
        mp.goto(BASE + "/listings?view=products", wait_until="networkidle", timeout=90000)
        mp.wait_for_timeout(4500)
        href = first_product(mp)
        mp.goto(BASE + href, wait_until="networkidle", timeout=90000)
        mp.wait_for_timeout(3000)
        btns = mp.evaluate("""() => [...document.querySelectorAll('button,a')].map(e => (e.innerText||'').trim().slice(0,25)).filter(Boolean).slice(0, 25)""")
        print("PRODUCT PAGE BUTTONS:", json.dumps(btns, ensure_ascii=False), flush=True)
        added = mp.evaluate("""() => { const b = [...document.querySelectorAll('button,a')].find(e => /أضف.*(سلة|عربة)|add to cart/i.test(e.innerText||''));
            if (b) { b.click(); return (b.innerText||'').trim().slice(0,25); } return null; }""")
        mp.wait_for_timeout(3000)
        mp.goto(BASE + "/cart", wait_until="networkidle", timeout=90000)
        mp.wait_for_timeout(2500)
        t1 = cart_text(mp)
        log("TC_039_2-prep", "INFO", f"add via product page: {added}; cart shows item: {'شاحن' in t1 or 'نيل' in t1}")
        mp.screenshot(path=f"{SHOTS}/CART-mobile.png")
        # qty increase (TC_035_2)
        mp.evaluate("""() => { const b = [...document.querySelectorAll('button')].find(e => (e.innerText||'').trim() === '+'); if (b) b.click(); }""")
        mp.wait_for_timeout(2500)
        t2 = cart_text(mp)
        log("TC_035_2", "INFO", f"after + click, cart totals changed: {t1 != t2}")
        # qty decrease below 1 (TC_040_1): minus twice
        for _ in range(2):
            mp.evaluate("""() => { const b = [...document.querySelectorAll('button')].find(e => (e.innerText||'').trim() === '−' || (e.innerText||'').trim() === '-'); if (b) b.click(); }""")
            mp.wait_for_timeout(1800)
        t3 = cart_text(mp)
        log("TC_040_1", "INFO", f"after two minus clicks: item still present: {'نيل' in t3 or 'شاحن' in t3}; empty text: {'فارغة' in t3 or 'لا توجد' in t3}")
        # guest persistence (TC_039_2): leave and return
        mp.goto(BASE + "/", wait_until="networkidle", timeout=90000)
        mp.wait_for_timeout(2000)
        mp.goto(BASE + "/cart", wait_until="networkidle", timeout=90000)
        mp.wait_for_timeout(2500)
        t4 = cart_text(mp)
        log("TC_039_2", "INFO", f"guest cart after leaving and returning: item present: {'نيل' in t4 or 'شاحن' in t4}")
        # two-tab sync (TC_044_1)
        mp2 = mctx.new_page()
        mp2.goto(BASE + "/cart", wait_until="networkidle", timeout=90000)
        mp2.wait_for_timeout(2000)
        mp2.evaluate("""() => { const b = [...document.querySelectorAll('button')].find(x => /حذف|إزالة/.test(x.innerText||'')); if (b) b.click(); }""")
        mp2.wait_for_timeout(2500)
        mp.reload(wait_until="networkidle"); mp.wait_for_timeout(2000)
        t5 = cart_text(mp)
        log("TC_044_1", "INFO", f"after removal in tab 2 + reload in tab 1: item present: {'نيل' in t5 or 'شاحن' in t5}")
        mp2.close()
    except Exception as e:
        log("CART", "ERROR", str(e)[:140])

    # ---------- FAVORITES via product page (desktop, logged in)
    ctx = b.new_context(viewport={"width": 1440, "height": 1000}, locale="ar-EG",
                        timezone_id="Africa/Cairo", ignore_https_errors=True)
    page = ctx.new_page()
    try:
        page.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
        page.wait_for_timeout(1500)
        lf = page.locator("form:has(input[type='password'])").first
        lf.locator("input[type='email'], input[name*='mail']").first.fill(EMAIL)
        lf.locator("input[type='password']").first.fill(PASSWORD)
        lf.locator("button[type='submit'], button").last.click(timeout=10000)
        page.wait_for_timeout(3000)
        page.goto(BASE + "/listings?view=products", wait_until="networkidle", timeout=90000)
        page.wait_for_timeout(4500)
        href = first_product(page)
        page.goto(BASE + href, wait_until="networkidle", timeout=90000)
        page.wait_for_timeout(3000)
        fav = page.evaluate("""() => { const b = [...document.querySelectorAll('button,a')].find(e => /مفضل|أمنية|أمنياتي|wishlist|favorite/i.test((e.innerText||'') + ' ' + (e.getAttribute('aria-label')||'')));
            if (b) { b.click(); return (b.innerText||'').trim().slice(0,25); } return null; }""")
        page.wait_for_timeout(2500)
        page.goto(BASE + "/account?tab=favorites", wait_until="networkidle", timeout=90000)
        page.wait_for_timeout(3000)
        n = page.evaluate("""() => [...document.querySelectorAll('a')].filter(a => /\\/p\\//.test(a.getAttribute('href')||'')).length""")
        body = page.evaluate("""() => document.body.innerText""")
        log("TC_026_1-family", "INFO", f"product-page favorite control: {fav}; favorites tab /p/ links: {n}; has recommendations rail: {n > 3}")
        page.screenshot(path=f"{SHOTS}/FAV2-page.png")
    except Exception as e:
        log("TC_026_1", "ERROR", str(e)[:140])
    b.close()

with open("/home/hatch/workspace/mghara-testing/session2/exec-cart-results.json", "w") as f:
    json.dump(results, f, ensure_ascii=False, indent=1)
print("DONE-EXEC-CART", flush=True)
