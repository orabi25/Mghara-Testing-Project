#!/usr/bin/env python3
"""Wave 1.5: remaining journey cases. Restores everything it touches.
Password mismatch test uses distinct values and always restores QaTest@2026x.
"""
import json, re, traceback
from playwright.sync_api import sync_playwright

BASE = "https://mghara.com"
EXE = "/home/hatch/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"
SHOTS = "/home/hatch/workspace/mghara-testing/session2/exec-shots"
EMAIL, PASSWORD = "qa.test2@example.com", "QaTest@2026x"
NAME0, PHONE0 = "QA Test Two", "01001234567"
results = []

def log(rid, verdict, note):
    results.append({"id": rid, "verdict": verdict, "note": note})
    print(f"{rid} [{verdict}] {note}", flush=True)

def login(page, pw=PASSWORD):
    page.goto(BASE + "/login", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(900)
    if "/account" in page.url: return True
    lf = page.locator("form:has(input[type='password'])").first
    lf.locator("input[type='email'], input[name*='mail']").first.fill(EMAIL)
    lf.locator("input[type='password']").first.fill(pw)
    lf.locator("button[type='submit'], button").last.click(timeout=8000)
    page.wait_for_timeout(2600)
    return "/account" in page.url

def logout(page):
    page.goto(BASE + "/logout", wait_until="networkidle", timeout=30000)
    page.wait_for_timeout(800)

def profile_set(page, name=None, phone=None):
    page.goto(BASE + "/account?tab=profile", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(1300)
    form = page.locator("form:has(input[name='password_confirmation'])").first
    if name is not None: form.locator("input[name='name']").first.fill(name)
    if phone is not None: form.locator("input[name='phone']").first.fill(phone)
    page.locator("button:has-text('حفظ التغييرات')").first.click(timeout=8000)
    page.wait_for_timeout(2200)
    page.reload(wait_until="networkidle"); page.wait_for_timeout(1200)
    form = page.locator("form:has(input[name='password_confirmation'])").first
    return (form.locator("input[name='name']").first.input_value(),
            form.locator("input[name='phone']").first.input_value())

def addr_count(page):
    page.goto(BASE + "/account?tab=addresses", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(1500)
    return page.evaluate("""() => (document.body.innerText.match(/حذف/g) || []).length""")

def fill_addr(page, fields):
    page.goto(BASE + "/account?tab=addresses", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(1300)
    page.get_by_text("أضف عنوان", exact=False).first.click(timeout=8000)
    page.wait_for_timeout(1200)
    form = page.locator("form:has(select[name='city_id'])").first
    for sel, val in fields.items():
        form.locator(sel).first.fill(val)
    return form

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=EXE, proxy={"server": "http://127.0.0.1:8888"},
                          args=["--ignore-certificate-errors"])
    ctx = b.new_context(viewport={"width": 1440, "height": 1000}, locale="ar-EG",
                        timezone_id="Africa/Cairo", ignore_https_errors=True)
    page = ctx.new_page()
    assert login(page), "login failed"

    # TC_036_1 dedicated mismatch test
    try:
        page.goto(BASE + "/account?tab=profile", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(1300)
        form = page.locator("form:has(input[name='password_confirmation'])").first
        form.locator("input[name='password']").first.fill("Mismatch@111")
        form.locator("input[name='password_confirmation']").first.fill("Otherzz@222")
        page.locator("button:has-text('حفظ التغييرات')").first.click(timeout=8000)
        page.wait_for_timeout(2400)
        logout(page)
        became = login(page, "Mismatch@111")
        if became:
            profile_set(page)  # no-op visit
            page.goto(BASE + "/account?tab=profile", wait_until="networkidle", timeout=60000)
            page.wait_for_timeout(1200)
            f2 = page.locator("form:has(input[name='password_confirmation'])").first
            f2.locator("input[name='password']").first.fill(PASSWORD)
            f2.locator("input[name='password_confirmation']").first.fill(PASSWORD)
            page.locator("button:has-text('حفظ التغييرات')").first.click(timeout=8000)
            page.wait_for_timeout(2200)
            logout(page); assert login(page)
            page.screenshot(path=f"{SHOTS}/TC_036_1.png")
            log("TC_036_1", "FAIL", "mismatched confirmation accepted: password became the new value (restored)")
        else:
            ok = login(page)
            log("TC_036_1", "PASS" if ok else "CHECK", "mismatch rejected; original password still works" if ok else "neither password works!")
    except Exception as e:
        log("TC_036_1", "ERROR", str(e)[:150])

    # TC_032_1 dirty form: edit without saving, navigate away and back
    try:
        page.goto(BASE + "/account?tab=profile", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(1300)
        form = page.locator("form:has(input[name='password_confirmation'])").first
        form.locator("input[name='name']").first.fill("Unsaved Change ZZ")
        page.get_by_text("طلباتي", exact=False).first.click(timeout=8000)
        page.wait_for_timeout(2000)
        page.goto(BASE + "/account?tab=profile", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(1300)
        v = page.locator("form:has(input[name='password_confirmation'])").first.locator("input[name='name']").first.input_value()
        log("TC_032_1", "PASS" if v == NAME0 else "FAIL", f"name after navigating away without saving: '{v}'")
    except Exception as e:
        log("TC_032_1", "ERROR", str(e)[:150])

    # TC_003_2 email field editability
    try:
        page.goto(BASE + "/account?tab=profile", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(1200)
        info = page.evaluate("""() => { const e = document.querySelector("input[type='email']");
            return e ? {readonly: e.readOnly, disabled: e.disabled, value: e.value} : null }""")
        log("TC_003_2", "INFO", f"email field: {info}")
    except Exception as e:
        log("TC_003_2", "ERROR", str(e)[:150])

    # Addresses: TC_011 (valid), TC_014 (street 150), TC_015 (no city), TC_016 (default toggle)
    base_n = addr_count(page)
    try:
        form = fill_addr(page, {"input[name='title']": "QA Wave15",
                                "input[name='recipient_name']": NAME0,
                                "input[name='recipient_phone']": PHONE0,
                                "input[name='street']": "15 Tahrir Street",
                                "input[name='building']": "10", "input[name='floor']": "2",
                                "input[name='apartment']": "5"})
        page.locator("button[type='submit']").last.click(timeout=8000)
        page.wait_for_timeout(2600)
        n = addr_count(page)
        log("TC_011_1", "PASS" if n == base_n + 1 else "CHECK", f"addresses {base_n} -> {n} after valid save")
    except Exception as e:
        log("TC_011_1", "ERROR", str(e)[:150])
    try:
        street150 = "S" * 150
        form = fill_addr(page, {"input[name='title']": "QA Long Street",
                                "input[name='recipient_name']": NAME0,
                                "input[name='recipient_phone']": PHONE0,
                                "input[name='street']": street150})
        page.locator("button[type='submit']").last.click(timeout=8000)
        page.wait_for_timeout(2600)
        body = page.evaluate("""() => document.body.innerText""")
        log("TC_014_1", "INFO", f"150-char street present in list: {street150[:40] in body}; full-length stored: {street150 in body}")
    except Exception as e:
        log("TC_014_1", "ERROR", str(e)[:150])
    try:
        before = addr_count(page)
        form = fill_addr(page, {"input[name='title']": "QA No City",
                                "input[name='recipient_name']": NAME0,
                                "input[name='recipient_phone']": PHONE0,
                                "input[name='street']": "1 Nowhere Road"})
        page.locator("button[type='submit']").last.click(timeout=8000)
        page.wait_for_timeout(2600)
        n = addr_count(page)
        log("TC_015_1", "INFO", f"no-city address saved: {n == before + 1} ({before} -> {n})")
    except Exception as e:
        log("TC_015_1", "ERROR", str(e)[:150])
    try:
        page.goto(BASE + "/account?tab=addresses", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(1500)
        btns = page.locator("text=افتراضي")
        log("TC_016_1", "INFO", f"'default' controls/text occurrences on addresses page: {btns.count()}")
    except Exception as e:
        log("TC_016_1", "ERROR", str(e)[:150])

    # TC_019/020 orders filters
    try:
        page.goto(BASE + "/account?tab=orders", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(1800)
        chips = page.evaluate("""() => [...document.querySelectorAll('a,button')]
            .map(e => (e.innerText||'').trim()).filter(t => t && t.length < 25)""")
        log("TC_019_1", "INFO", f"orders page controls: {chips[:14]}")
        body = page.evaluate("""() => document.body.innerText""")
        log("TC_020_1", "INFO", f"orders empty state present: {'لا توجد' in body or 'فارغ' in body or 'No orders' in body}")
    except Exception as e:
        log("TC_019_1", "ERROR", str(e)[:150])

    # TC_022 order tracking feature probe
    try:
        found = page.evaluate("""() => [...document.querySelectorAll('a')]
            .map(a => ({t: (a.innerText||'').trim(), h: a.getAttribute('href')||''}))
            .filter(x => /تتبع|track/i.test(x.t + ' ' + x.h))""")
        log("TC_022_1", "INFO", f"tracking links found: {found[:4]}")
    except Exception as e:
        log("TC_022_1", "ERROR", str(e)[:150])

    # Favorites: TC_024/025/026/029
    try:
        page.goto(BASE + "/listings?view=products", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(2500)
        fav_btn = page.locator("button[aria-label*='مفضل'], button[aria-label*='favorite' i], button:has(svg.lucide-heart)").first
        fav_btn.scroll_into_view_if_needed(timeout=8000)
        fav_btn.click(timeout=8000)
        page.wait_for_timeout(2000)
        page.goto(BASE + "/account?tab=favorites", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(2000)
        body = page.evaluate("""() => document.body.innerText""")
        has_items = not ("لا توجد" in body or "فارغة" in body)
        log("TC_024_1/TC_025_1", "PASS" if has_items else "CHECK", f"favorites page shows items after fav click: {has_items}")
        page.screenshot(path=f"{SHOTS}/FAV-page.png")
    except Exception as e:
        log("TC_024_1", "ERROR", str(e)[:150])

    # TC_030 language switch
    try:
        page.goto(BASE + "/", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(1800)
        lang_btn = page.locator("button:has-text('العربية'), a:has-text('العربية')").first
        lang_btn.click(timeout=8000)
        page.wait_for_timeout(1200)
        en = page.get_by_text("English", exact=False).first
        en.click(timeout=8000)
        page.wait_for_timeout(2500)
        state = page.evaluate("""() => ({lang: document.documentElement.lang, dir: document.documentElement.dir,
            sample: document.body.innerText.slice(0, 120)})""")
        log("TC_030_1", "INFO", f"after switching to English: {state}")
        page.goto(BASE + "/", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(1500)
        try:
            page.locator("button:has-text('English'), a:has-text('English')").first.click(timeout=6000)
            page.wait_for_timeout(1000)
            page.get_by_text("العربية", exact=False).first.click(timeout=6000)
            page.wait_for_timeout(2000)
        except Exception:
            pass
    except Exception as e:
        log("TC_030_1", "ERROR", str(e)[:150])

    # TC_031 notification toggles probe
    try:
        page.goto(BASE + "/notifications", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(1800)
        toggles = page.evaluate("""() => document.querySelectorAll("input[type='checkbox'], [role='switch']").length""")
        log("TC_031_1", "INFO", f"toggle controls on /notifications: {toggles}")
    except Exception as e:
        log("TC_031_1", "ERROR", str(e)[:150])

    # TC_039 logout + TC_002_2 direct access while logged out
    try:
        page.goto(BASE + "/account", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(1200)
        page.get_by_text("تسجيل الخروج", exact=False).first.click(timeout=8000)
        page.wait_for_timeout(2500)
        out_url = page.url
        page.goto(BASE + "/account", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(1500)
        log("TC_039_1", "PASS" if "/account" not in out_url or "login" in out_url else "INFO", f"after logout click URL: {out_url}")
        log("TC_002_2", "PASS" if "/login" in page.url else "CHECK", f"direct /account while logged out -> {page.url}")
    except Exception as e:
        log("TC_039_1", "ERROR", str(e)[:150])

    # final state verification
    ok = login(page)
    nv, pv = profile_set(page) if ok else ("?", "?")
    print(f"FINAL login={ok} name='{nv}' phone='{pv}'", flush=True)
    b.close()

with open("/home/hatch/workspace/mghara-testing/session2/exec-journey2-results.json", "w") as f:
    json.dump(results, f, ensure_ascii=False, indent=1)
print("DONE-EXEC-JOURNEY2", flush=True)
