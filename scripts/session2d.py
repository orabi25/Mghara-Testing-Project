#!/usr/bin/env python3
"""Session 2d: evidence captures with the probed selectors.
Facts from probe.py: profile phone = input[name='phone'] (type text);
city select name='city_id' with 236,799 options; account phone currently 'abc'.
"""
import json, os, traceback
from playwright.sync_api import sync_playwright

BASE = "https://mghara.com"
HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "session2", "screenshots")
EXE = "/home/hatch/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"
EMAIL, PASSWORD = "qa.test2@example.com", "QaTest@2026x"
log_lines, extra = [], {}
def log(t): log_lines.append(t); print(t, flush=True)
def shot(page, name):
    try: page.screenshot(path=os.path.join(SHOTS, name + ".png")); log("shot " + name)
    except Exception as e: log(f"shot fail {name}: {e}")

def register_check(ctx):
    page = ctx.new_page()
    page.goto(BASE + "/register", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(1500)
    form = page.locator("form:has(input[type='password'])").first
    inputs = form.locator("input:visible")
    for i in range(inputs.count()):
        el = inputs.nth(i)
        t = (el.get_attribute("type") or "text").lower()
        nm = (el.get_attribute("name") or "").lower()
        if t == "checkbox": el.check()
        elif t == "email" or "mail" in nm: el.fill("qa.test3@example.com")
        elif t == "password": el.fill("QaTest@2026x")
        elif t == "tel" or "phone" in nm: el.fill("01009998877")
        elif t == "text" and nm == "name": el.fill("QA Test Three")
    page.wait_for_timeout(800)
    state = page.evaluate("""() => { const b = [...document.querySelectorAll('button')]
        .find(x => (x.innerText || '').includes('إنشاء الحساب'));
        if (!b) return null; const cs = getComputedStyle(b);
        return {disabled: b.disabled, aria: b.getAttribute('aria-disabled'),
                opacity: cs.opacity, cls: b.className}; }""")
    extra["register_submit"] = state
    log(f"register submit state: {state}")
    shot(page, "S5b-register-filled")
    page.close()

def journey(ctx):
    page = ctx.new_page()
    page.goto(BASE + "/login", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(1000)
    lf = page.locator("form:has(input[type='password'])").first
    lf.locator("input[type='email'], input[name*='mail']").first.fill(EMAIL)
    lf.locator("input[type='password']").first.fill(PASSWORD)
    lf.locator("button[type='submit'], button").last.click(timeout=8000)
    page.wait_for_timeout(3000)
    log(f"login -> {page.url}")
    # PROFILE as-is (phone currently 'abc')
    page.goto(BASE + "/account?tab=profile", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(1500)
    shot(page, "S1-phone-abc")
    # OTP sub-section
    try:
        page.locator("button:has-text('توثيق الموبايل')").first.click(timeout=6000)
        page.wait_for_timeout(1500)
        shot(page, "S2a-otp-section")
    except Exception as e: log(f"otp tab: {e}")
    # Restore the phone properly and verify after reload
    page.locator("button:has-text('البيانات الشخصية')").first.click(timeout=6000)
    page.wait_for_timeout(1200)
    page.locator("input[name='phone']:visible").first.fill("01001234567")
    page.locator("button:has-text('حفظ التغييرات')").first.click(timeout=8000)
    page.wait_for_timeout(2500)
    page.goto(BASE + "/account?tab=profile", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(1500)
    vals = page.evaluate("""() => [...document.querySelectorAll("input[name='phone']")]
        .map(i => ({val: i.value, vis: i.offsetParent !== null, ph: i.placeholder || ''}))""")
    extra["phones_after_restore"] = vals
    log(f"phones after restore+reload: {vals}")
    shot(page, "S2b-after-restore")
    # ADDRESSES: city options sampling + page shot
    page.goto(BASE + "/account?tab=addresses", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(1500)
    city = page.evaluate("""() => { const s = document.querySelector("select[name='city_id']");
        if (!s) return null; const o = [...s.options];
        const blank = o.filter(x => !(x.text || '').trim()).length;
        const pick = [0, 1, 2, 40, 1000, 100000].map(i => o[i] ? (o[i].text || '').slice(0, 30) : null);
        return {count: o.length, blank: blank, samples: pick}; }""")
    extra["city_select"] = city
    log(f"city select: {city}")
    shot(page, "S3-addresses")
    try:
        page.locator("button:has-text('حفظ العنوان')").first.click(timeout=5000)
        page.wait_for_timeout(1200)
        shot(page, "S7-empty-address")
    except Exception as e: log(f"empty submit: {e}")
    # JOBS
    page.goto(BASE + "/account?tab=jobs", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(1500)
    shot(page, "S6-jobs-prefill")
    # GENIE
    page.goto(BASE + "/", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(1500)
    opened = page.evaluate("""() => { const b = [...document.querySelectorAll('button, a')]
        .find(e => (e.innerText || '').includes('جنّي المغارة') && e.offsetParent !== null);
        if (b) { b.click(); return true; } return false; }""")
    page.wait_for_timeout(2500)
    vis_inputs = page.locator("textarea:visible, input[type='text']:visible").count()
    log(f"genie opened={opened} visible_inputs={vis_inputs}")
    if opened:
        try:
            inp = page.locator("textarea:visible").last
            if inp.count() == 0: inp = page.locator("input[type='text']:visible").last
            inp.fill("عايز شاحن موبايل سريع")
            page.keyboard.press("Enter")
            page.wait_for_timeout(10000)
        except Exception as e: log(f"genie ask: {e}")
        shot(page, "S4-genie-charger")
    page.close()

def main():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=EXE, proxy={"server": "http://127.0.0.1:8888"},
                              args=["--ignore-certificate-errors"])
        ctx = b.new_context(viewport={"width": 1440, "height": 1000}, locale="ar-EG",
                            timezone_id="Africa/Cairo", ignore_https_errors=True)
        for fn in (register_check, journey):
            try: fn(ctx)
            except Exception: log("CRASH:\n" + traceback.format_exc()[-600:])
        b.close()
    with open(os.path.join(HERE, "session2", "results2d.json"), "w", encoding="utf-8") as f:
        json.dump({"log": log_lines, "extra": extra}, f, ensure_ascii=False, indent=1)
    print("DONE2D", flush=True)

if __name__ == "__main__":
    main()
