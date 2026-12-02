#!/usr/bin/env python3
"""Mghara session 2: DIFFERENT method from session 1.
Session 1 was manual exploratory on desktop in the user's Chrome.
Session 2 is scripted Playwright automation covering:
  A) Regression retest of key session-1 bugs (B2 listings blank, B3 Genie)
  B) Mobile-viewport pass (Pixel 7 emulation, touch)
  C) Deep logged-in journey with a NEW test account (areas session 1 never reached)
  D) Network/API failure capture + console errors on every page
  E) Performance timings + accessibility spot checks
NO checkout submission anywhere in this script (no orders this time).
"""
import json, os, time, traceback
from playwright.sync_api import sync_playwright

BASE = "https://mghara.com"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "session2")
SHOTS = os.path.join(OUT, "screenshots")
os.makedirs(SHOTS, exist_ok=True)

results = {"findings": [], "retest": [], "network_failures": [], "console_errors": [],
           "perf": {}, "a11y": {}, "journey_log": []}

def log(section, text):
    results["journey_log"].append(f"[{section}] {text}")
    print(f"[{section}] {text}", flush=True)

def finding(area, title, severity, details, shot=None):
    results["findings"].append({"area": area, "title": title, "severity": severity,
                                "details": details, "screenshot": shot})
    log("FINDING", f"{severity}: {title}")

def shot(page, name):
    path = os.path.join(SHOTS, name + ".png")
    try:
        page.screenshot(path=path)
        return "screenshots/" + name + ".png"
    except Exception as e:
        log("SHOT", f"failed {name}: {e}")
        return None

def attach_watchers(page, tag):
    def on_response(resp):
        try:
            if resp.status >= 400:
                results["network_failures"].append(
                    {"page": tag, "status": resp.status, "url": resp.url[:200]})
        except Exception:
            pass
    def on_console(msg):
        try:
            if msg.type == "error":
                results["console_errors"].append({"page": tag, "text": msg.text[:250]})
        except Exception:
            pass
    def on_failed(req):
        try:
            results["network_failures"].append(
                {"page": tag, "status": "FAILED", "url": req.url[:200],
                 "error": (req.failure or "")[:120]})
        except Exception:
            pass
    page.on("response", on_response)
    page.on("console", on_console)
    page.on("requestfailed", on_failed)

def body_text(page, limit=4000):
    try:
        return (page.inner_text("body") or "")[:limit]
    except Exception:
        return ""

# ---------------------------------------------------------------- A) RETEST
def retest(ctx):
    page = ctx.new_page()
    attach_watchers(page, "retest")
    # B2: default /listings "places" view rendered blank in session 1
    page.goto(BASE + "/listings", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(2500)
    cards = page.evaluate("""() => {
        const links = [...document.querySelectorAll('a')].filter(a => a.offsetParent !== null);
        return links.length; }""")
    txt = body_text(page)
    s = shot(page, "R1-listings-places")
    still_blank = ("279" in txt and cards < 40) or len(txt.strip()) < 300
    results["retest"].append({"bug": "B2/MG-2 listings places view blank",
        "status": "STILL PRESENT (suspected)" if still_blank else "CHANGED - needs manual look",
        "evidence": f"visible links={cards}, body chars={len(txt)}", "screenshot": s})
    log("RETEST", f"B2 visible links={cards} bodychars={len(txt)}")
    # B3: Genie assistant - open and ask
    try:
        page.goto(BASE + "/", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(1500)
        bubble = page.locator("text=جني المغارة").first
        bubble.click(timeout=5000)
        page.wait_for_timeout(2000)
        inp = page.locator("input[type='text'], textarea").last
        inp.fill("عايز شاحن موبايل")
        page.keyboard.press("Enter")
        page.wait_for_timeout(6000)
        txt = body_text(page, 6000)
        s = shot(page, "R2-genie")
        err = ("خطأ" in txt and "اتصال" in txt) or "connection" in txt.lower()
        results["retest"].append({"bug": "B3/MG-3 Genie connection error",
            "status": "ERROR SHOWN" if err else "ANSWERED NORMALLY (intermittent, as before)",
            "evidence": "see screenshot", "screenshot": s})
        log("RETEST", f"B3 genie error_shown={err}")
    except Exception as e:
        results["retest"].append({"bug": "B3/MG-3 Genie", "status": f"RETEST INCONCLUSIVE: {e}",
                                  "evidence": "", "screenshot": None})
    page.close()

# ---------------------------------------------------------------- B) MOBILE
def mobile(ctx):
    page = ctx.new_page()
    attach_watchers(page, "mobile")
    page.goto(BASE + "/", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(2000)
    overflow = page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
    s = shot(page, "M1-home-mobile")
    if overflow and overflow > 4:
        finding("Mobile", "Horizontal overflow on mobile homepage",
                "Medium", f"scrollWidth exceeds viewport by {overflow}px at 390px wide.", s)
    else:
        log("MOBILE", f"home overflow={overflow} (ok)")
    # hamburger / menu
    try:
        btn = page.locator("button[aria-label*='menu'], button[aria-label*='القائمة'], "
                           "header button").first
        btn.click(timeout=4000)
        page.wait_for_timeout(1200)
        s = shot(page, "M2-menu-mobile")
        log("MOBILE", "menu button clicked, see M2")
    except Exception as e:
        finding("Mobile", "No working menu button found on mobile homepage",
                "High", f"Mobile nav may be unreachable. Detail: {e}", shot(page, "M2-menu-fail"))
    # products listing on mobile
    page.goto(BASE + "/listings?view=products", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(2500)
    s = shot(page, "M3-products-mobile")
    n_cards = page.evaluate("""() => [...document.querySelectorAll('a')]
        .filter(a => a.offsetParent !== null && /\\/(product|store)/.test(a.href)).length""")
    log("MOBILE", f"products view visible product/store links={n_cards}")
    if n_cards == 0:
        finding("Mobile", "Products view shows no product cards on mobile",
                "High", "Desktop products view worked in session 1; mobile renders none.", s)
    # open first store link if any
    store = page.evaluate("""() => { const a = [...document.querySelectorAll('a')]
        .find(a => a.offsetParent !== null && /\\/stores?\\//.test(a.href)); return a ? a.href : null; }""")
    if store:
        page.goto(store, wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(2000)
        shot(page, "M4-store-mobile")
        log("MOBILE", f"store page visited: {store}")
        results["store_url"] = store
    # login page mobile
    page.goto(BASE + "/login", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(1200)
    shot(page, "M5-login-mobile")
    page.close()

# ------------------------------------------------------- C) LOGGED-IN JOURNEY
EMAIL = "qa.test2@example.com"
PASSWORD = "QaTest@2026x"

def register_and_journey(ctx):
    page = ctx.new_page()
    attach_watchers(page, "journey")
    page.goto(BASE + "/register", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(1500)
    shot(page, "L0-register-form")
    # dump form structure for the record
    form_html = page.evaluate("""() => { const f = document.querySelector('form');
        return f ? f.outerHTML.slice(0, 3000) : 'NO FORM'; }""")
    results["register_form_html"] = form_html
    try:
        # name: first visible text input that is not email/password
        inputs = page.locator("form input:visible")
        filled = {"name": False, "email": False, "password": False, "phone": False}
        for i in range(inputs.count()):
            el = inputs.nth(i)
            t = (el.get_attribute("type") or "text").lower()
            nm = (el.get_attribute("name") or "").lower()
            ph = (el.get_attribute("placeholder") or "")
            if t == "email" or "mail" in nm:
                el.fill(EMAIL); filled["email"] = True
            elif t == "password":
                el.fill(PASSWORD); filled["password"] = True
            elif t == "tel" or "phone" in nm or "هاتف" in ph or "موبايل" in ph:
                el.fill("01001234567"); filled["phone"] = True
            elif t == "text" and not filled["name"]:
                el.fill("QA Test Two"); filled["name"] = True
        log("JOURNEY", f"register fields filled: {filled}")
        page.locator("form button[type='submit'], form button").last.click(timeout=6000)
        page.wait_for_timeout(4000)
        shot(page, "L1-after-register")
        txt = body_text(page)
        logged_in = any(k in txt for k in ["تسجيل الخروج", "حسابي", "لوحة", "طلباتي", "مرحب"])
        results["registered"] = logged_in
        log("JOURNEY", f"after register url={page.url} logged_in_hint={logged_in}")
        if not logged_in:
            finding("Logged-in journey", "Registration with valid data did not reach a logged-in state",
                    "High", f"After submit, URL={page.url}. Session 1 registration worked; recheck manually.",
                    "screenshots/L1-after-register.png")
            page.close(); return
    except Exception as e:
        finding("Logged-in journey", "Registration flow broke under automation",
                "Medium", f"Exception: {e}", "screenshots/L0-register-form.png")
        page.close(); return

    # discover account-area links
    links = page.evaluate("""() => [...document.querySelectorAll('a')]
        .map(a => ({href: a.href, text: (a.innerText || '').trim().slice(0, 40)}))
        .filter(x => /profile|account|order|dashboard|setting|address|favorite|wishlist|notification|حساب|طلبات|عنوان|مفضل|إعداد|إشعار/i.test(x.href + ' ' + x.text))""")
    results["account_links"] = links[:30]
    log("JOURNEY", f"account links found: {len(links)}")
    visited = set()
    for lk in links[:10]:
        href = lk["href"]
        if href in visited or "logout" in href or "خروج" in lk["text"]:
            continue
        visited.add(href)
        try:
            page.goto(href, wait_until="networkidle", timeout=45000)
            page.wait_for_timeout(1500)
            name = "L2-" + (href.rstrip("/").split("/")[-1] or "page")[:24]
            s = shot(page, name)
            txt = body_text(page)
            if len(txt.strip()) < 120:
                finding("Logged-in journey", f"Account page nearly empty: {href}",
                        "Medium", f"Body text only {len(txt.strip())} chars when logged in.", s)
            log("JOURNEY", f"visited {href} chars={len(txt)}")
        except Exception as e:
            log("JOURNEY", f"visit failed {href}: {e}")

    # wrong-password login test (after logout via direct URL guess + login page)
    try:
        page.goto(BASE + "/logout", wait_until="networkidle", timeout=30000)
        page.wait_for_timeout(1000)
        page.goto(BASE + "/login", wait_until="networkidle", timeout=45000)
        page.wait_for_timeout(1000)
        em = page.locator("form input[type='email'], form input[name*='mail']").first
        pw = page.locator("form input[type='password']").first
        em.fill(EMAIL); pw.fill("WrongPass!9")
        page.locator("form button[type='submit'], form button").last.click(timeout=6000)
        page.wait_for_timeout(3000)
        s = shot(page, "L3-wrong-password")
        txt = body_text(page)
        has_err = any(k in txt for k in ["غير صحيحة", "خطأ", "invalid", "incorrect", "فشل"])
        results["wrong_password_error_shown"] = has_err
        if not has_err:
            finding("Logged-in journey", "Wrong-password login shows no visible error message",
                    "Medium", "Submitted wrong password; no error text detected on the page.", s)
        log("JOURNEY", f"wrong password error_shown={has_err}")
        # forgot password presence
        forgot = page.evaluate("""() => [...document.querySelectorAll('a')]
            .some(a => /forgot|reset|نسيت/i.test(a.href + ' ' + (a.innerText || '')))""")
        results["forgot_password_link"] = bool(forgot)
        log("JOURNEY", f"forgot password link present={forgot}")
    except Exception as e:
        log("JOURNEY", f"login tests inconclusive: {e}")
    page.close()

# ---------------------------------------------------------------- D/E) PERF + A11Y
def perf_a11y(ctx):
    page = ctx.new_page()
    attach_watchers(page, "perf")
    for label, url in [("home", BASE + "/"),
                       ("listings_products", BASE + "/listings?view=products")]:
        try:
            t0 = time.time()
            page.goto(url, wait_until="load", timeout=60000)
            page.wait_for_timeout(800)
            timing = page.evaluate("""() => { const t = performance.timing;
                return {domContentLoaded: t.domContentLoadedEventEnd - t.navigationStart,
                        load: t.loadEventEnd - t.navigationStart}; }""")
            results["perf"][label] = {"wall_ms": int((time.time() - t0) * 1000), **timing}
            log("PERF", f"{label}: {results['perf'][label]}")
        except Exception as e:
            log("PERF", f"{label} failed: {e}")
    try:
        page.goto(BASE + "/", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(1500)
        a = page.evaluate("""() => {
            const imgs = [...document.images];
            const noAlt = imgs.filter(i => !i.hasAttribute('alt') || i.alt.trim() === '').length;
            const inputs = [...document.querySelectorAll('input, select, textarea')];
            const noLabel = inputs.filter(i => !i.id || !document.querySelector(`label[for='${i.id}']`)).length;
            return {images: imgs.length, imagesNoAlt: noAlt, inputs: inputs.length,
                    inputsNoLabel: noLabel, lang: document.documentElement.lang,
                    dir: document.documentElement.dir}; }""")
        results["a11y"]["home"] = a
        log("A11Y", f"home: {a}")
        if a["images"] and a["imagesNoAlt"] / max(a["images"], 1) > 0.3:
            finding("Accessibility", "Many homepage images have no alt text",
                    "Low", f"{a['imagesNoAlt']} of {a['images']} images lack alt text (screen readers / broken-image fallback).",
                    None)
    except Exception as e:
        log("A11Y", f"failed: {e}")
    page.close()

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path="/home/hatch/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome",
            proxy={"server": "http://127.0.0.1:8888"},
            args=["--ignore-certificate-errors"])
        desktop = browser.new_context(viewport={"width": 1440, "height": 1000},
                                      locale="ar-EG", timezone_id="Africa/Cairo",
                                      ignore_https_errors=True)
        pixel = p.devices.get("Pixel 7") or {}
        mob_kwargs = dict(locale="ar-EG", timezone_id="Africa/Cairo", ignore_https_errors=True)
        if pixel:
            mob_kwargs.update({k: pixel[k] for k in ("viewport", "user_agent",
                              "device_scale_factor", "is_mobile", "has_touch") if k in pixel})
        else:
            mob_kwargs["viewport"] = {"width": 390, "height": 844}
        mobile_ctx = browser.new_context(**mob_kwargs)
        for name, fn, ctx in [("RETEST", retest, desktop), ("MOBILE", mobile, mobile_ctx),
                              ("JOURNEY", register_and_journey, desktop),
                              ("PERF", perf_a11y, mobile_ctx)]:
            try:
                fn(ctx)
            except Exception:
                log(name, "SECTION CRASHED:\n" + traceback.format_exc()[-800:])
        browser.close()
    # dedupe network failures
    seen = set(); ded = []
    for nf in results["network_failures"]:
        k = (nf["status"], nf["url"])
        if k not in seen:
            seen.add(k); ded.append(nf)
    results["network_failures"] = ded[:60]
    results["console_errors"] = results["console_errors"][:30]
    with open(os.path.join(OUT, "results.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=1)
    print("DONE. findings:", len(results["findings"]),
          "| network failures:", len(results["network_failures"]),
          "| console errors:", len(results["console_errors"]), flush=True)

if __name__ == "__main__":
    main()
