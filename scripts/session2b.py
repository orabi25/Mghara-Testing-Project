#!/usr/bin/env python3
"""Mghara session 2b: fix-ups for session 2 automation mistakes.
- Registration scoped to the REAL register form (the one containing a password
  field), not the global search form that session 2 grabbed by mistake.
- Deep logged-in journey on the new account.
- Genie retest with a robust bubble click.
- Mobile: dismiss the intro splash (تخطّي) then open the hamburger menu.
Outputs into session2/ (results2b.json + screenshots J*/G*/N*).
NO checkout, NO orders.
"""
import json, os, traceback
from playwright.sync_api import sync_playwright

BASE = "https://mghara.com"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "session2")
SHOTS = os.path.join(OUT, "screenshots")
os.makedirs(SHOTS, exist_ok=True)
EXE = "/home/hatch/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"

R = {"findings": [], "log": [], "network_failures": [], "console_errors": []}
def log(t): R["log"].append(t); print(t, flush=True)
def finding(area, title, sev, details, shot=None):
    R["findings"].append({"area": area, "title": title, "severity": sev,
                          "details": details, "screenshot": shot})
    log(f"FINDING {sev}: {title}")
def shot(page, name):
    p = os.path.join(SHOTS, name + ".png")
    try: page.screenshot(path=p); return "screenshots/" + name + ".png"
    except Exception as e: log(f"shot fail {name}: {e}"); return None
def watch(page, tag):
    page.on("response", lambda r: R["network_failures"].append(
        {"page": tag, "status": r.status, "url": r.url[:200]}) if r.status >= 400 else None)
    page.on("console", lambda m: R["console_errors"].append(
        {"page": tag, "text": m.text[:250]}) if m.type == "error" else None)
def body(page, n=4000):
    try: return (page.inner_text("body") or "")[:n]
    except Exception: return ""

EMAIL, PASSWORD = "qa.test2@example.com", "QaTest@2026x"

def journey(page):
    watch(page, "journey")
    page.goto(BASE + "/register", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(1500)
    form = page.locator("form:has(input[type='password'])").first
    log(f"register form count={page.locator('form').count()}, pw forms={page.locator('form:has(input[type=password])').count()}")
    shot(page, "J0-register")
    filled = {}
    inputs = form.locator("input:visible")
    for i in range(inputs.count()):
        el = inputs.nth(i)
        t = (el.get_attribute("type") or "text").lower()
        nm = (el.get_attribute("name") or "").lower()
        ph = el.get_attribute("placeholder") or ""
        if t == "email" or "mail" in nm:
            el.fill(EMAIL); filled["email"] = True
        elif t == "password":
            el.fill(PASSWORD); filled["password"] = True
        elif t == "tel" or "phone" in nm or "هاتف" in ph or "موبايل" in ph or "جوال" in ph:
            el.fill("01001234567"); filled["phone"] = True
        elif t == "text" and "name" not in filled:
            el.fill("QA Test Two"); filled["name"] = True
    log(f"filled: {filled}")
    form.locator("button[type='submit'], button").last.click(timeout=8000)
    page.wait_for_timeout(4500)
    s = shot(page, "J1-after-register")
    txt = body(page)
    logged = any(k in txt for k in ["تسجيل الخروج", "حسابي", "طلباتي", "لوحة التحكم"])
    R["registered"] = logged
    log(f"after register: url={page.url} logged={logged}")
    if not logged:
        finding("Logged-in journey", "Registration did not reach a logged-in state (2b)",
                "High", f"URL after submit: {page.url}. See screenshot.", s)
        return
    links = page.evaluate("""() => [...document.querySelectorAll('a')]
        .map(a => ({href: a.href, text: (a.innerText || '').trim().slice(0, 40)}))
        .filter(x => /profile|account|order|dashboard|setting|address|favorite|wishlist|notification|حساب|طلبات|عنوان|مفضل|إعداد|إشعار|السلة/i.test(x.href + ' ' + x.text))""")
    R["account_links"] = links[:30]
    log(f"account links: {len(links)}")
    visited = set()
    for lk in links[:10]:
        href = lk["href"]
        if href in visited or "logout" in href or "خروج" in lk["text"]:
            continue
        visited.add(href)
        try:
            page.goto(href, wait_until="networkidle", timeout=45000)
            page.wait_for_timeout(1500)
            nm = "J2-" + (href.rstrip("/").split("/")[-1] or "page")[:24]
            s = shot(page, nm)
            t = body(page)
            if len(t.strip()) < 120:
                finding("Logged-in journey", f"Account page nearly empty: {href}",
                        "Medium", f"Only {len(t.strip())} chars of body text when logged in.", s)
            log(f"visited {href} chars={len(t)}")
        except Exception as e:
            log(f"visit fail {href}: {e}")
    # wrong password
    try:
        page.goto(BASE + "/logout", wait_until="networkidle", timeout=30000)
        page.wait_for_timeout(800)
        page.goto(BASE + "/login", wait_until="networkidle", timeout=45000)
        page.wait_for_timeout(1000)
        lf = page.locator("form:has(input[type='password'])").first
        lf.locator("input[type='email'], input[name*='mail']").first.fill(EMAIL)
        lf.locator("input[type='password']").first.fill("WrongPass!9")
        lf.locator("button[type='submit'], button").last.click(timeout=8000)
        page.wait_for_timeout(3000)
        s = shot(page, "J3-wrong-password")
        txt = body(page)
        err = any(k in txt for k in ["غير صحيحة", "خطأ", "invalid", "incorrect", "فشل", "لا تتطابق"])
        R["wrong_password_error"] = err
        if not err:
            finding("Logged-in journey", "Wrong-password login shows no visible error",
                    "Medium", "Submitted a wrong password for a real account; no error text appeared.", s)
        forgot = page.evaluate("""() => [...document.querySelectorAll('a')]
            .some(a => /forgot|reset|نسيت/i.test(a.href + ' ' + (a.innerText || '')))""")
        R["forgot_link"] = bool(forgot)
        log(f"wrong-pw error={err}, forgot link={forgot}")
    except Exception as e:
        log(f"login tests inconclusive: {e}")

def genie(page):
    watch(page, "genie")
    page.goto(BASE + "/", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(1500)
    clicked = page.evaluate("""() => {
        const els = [...document.querySelectorAll('button, a, div')];
        const el = els.find(e => (e.innerText || '').includes('جني المغارة') && e.offsetParent !== null);
        if (el) { el.click(); return true; } return false; }""")
    log(f"genie bubble clicked={clicked}")
    page.wait_for_timeout(2500)
    try:
        inp = page.locator("input[type='text']:visible, textarea:visible").last
        inp.fill("عايز شاحن موبايل سريع")
        page.keyboard.press("Enter")
        page.wait_for_timeout(7000)
    except Exception as e:
        log(f"genie input fail: {e}")
    s = shot(page, "G1-genie-retest")
    txt = body(page, 6000)
    err = "خطأ في الاتصال" in txt or "connection error" in txt.lower()
    R["genie_error_shown"] = err
    log(f"genie error_shown={err}")

def mobile_menu(page):
    watch(page, "mobile2")
    page.goto(BASE + "/", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(2000)
    skipped = page.evaluate("""() => {
        const el = [...document.querySelectorAll('button, a')].find(
            e => (e.innerText || '').includes('تخط') && e.offsetParent !== null);
        if (el) { el.click(); return true; } return false; }""")
    log(f"splash skipped={skipped}")
    page.wait_for_timeout(2000)
    shot(page, "N1-after-skip")
    try:
        burger = page.locator("header button, nav button").first
        burger.click(timeout=5000)
        page.wait_for_timeout(1500)
        s = shot(page, "N2-menu-open")
        txt = body(page)
        log(f"menu opened, body chars={len(txt)}")
        R["mobile_menu_works"] = True
    except Exception as e:
        R["mobile_menu_works"] = False
        finding("Mobile", "Hamburger menu does not open after skipping the intro splash",
                "High", f"After dismissing the splash, the header menu button click failed: {e}",
                shot(page, "N2-menu-fail"))

def main():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=EXE, proxy={"server": "http://127.0.0.1:8888"},
                              args=["--ignore-certificate-errors"])
        d = b.new_context(viewport={"width": 1440, "height": 1000}, locale="ar-EG",
                          timezone_id="Africa/Cairo", ignore_https_errors=True)
        pg = d.new_page()
        for fn in (journey, genie):
            try: fn(pg)
            except Exception: log("CRASH:\n" + traceback.format_exc()[-600:])
        pixel = p.devices.get("Pixel 7") or {}
        kw = dict(locale="ar-EG", timezone_id="Africa/Cairo", ignore_https_errors=True)
        if pixel:
            kw.update({k: pixel[k] for k in ("viewport", "user_agent", "device_scale_factor",
                                             "is_mobile", "has_touch") if k in pixel})
        else:
            kw["viewport"] = {"width": 390, "height": 844}
        m = b.new_context(**kw)
        try: mobile_menu(m.new_page())
        except Exception: log("MOBILE CRASH:\n" + traceback.format_exc()[-600:])
        b.close()
    seen = set(); ded = []
    for nf in R["network_failures"]:
        k = (nf["status"], nf["url"])
        if k not in seen: seen.add(k); ded.append(nf)
    R["network_failures"] = ded[:40]
    R["console_errors"] = R["console_errors"][:20]
    with open(os.path.join(OUT, "results2b.json"), "w", encoding="utf-8") as f:
        json.dump(R, f, ensure_ascii=False, indent=1)
    print("DONE2B findings:", len(R["findings"]), flush=True)

if __name__ == "__main__":
    main()
