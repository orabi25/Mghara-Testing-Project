#!/usr/bin/env python3
"""Mobile wave (Batch C subset) — guest, mobile viewports. Runs parallel to desktop work."""
import json
from playwright.sync_api import sync_playwright

BASE = "https://mghara.com"
EXE = "/home/hatch/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"
SHOTS = "/home/hatch/workspace/mghara-testing/session2/exec-shots"
results = []

def log(rid, verdict, note):
    results.append({"id": rid, "verdict": verdict, "note": note})
    print(f"{rid} [{verdict}] {note}", flush=True)

def dismiss_splash(page):
    try:
        skip = page.get_by_text("تخطّي", exact=False).first
        if skip.is_visible(timeout=2500):
            skip.click(timeout=4000); page.wait_for_timeout(1200); return True
    except Exception:
        pass
    return False

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=EXE, proxy={"server": "http://127.0.0.1:8888"},
                          args=["--ignore-certificate-errors"])
    # --- small screen 320px: TC_005_3 + TC_007_3
    ctx = b.new_context(viewport={"width": 320, "height": 700}, locale="ar-EG",
                        timezone_id="Africa/Cairo", ignore_https_errors=True,
                        is_mobile=True, has_touch=True,
                        user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15")
    page = ctx.new_page()
    try:
        page.goto(BASE + "/", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(2500)
        info = page.evaluate("""() => { const skip = [...document.querySelectorAll('a,button')].find(e => (e.innerText||'').includes('تخطّي'));
            const r = skip ? skip.getBoundingClientRect() : null;
            return {splashText: document.body.innerText.includes('صباح الخير'), skip: r ? {x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width)} : null,
                    vw: innerWidth, overflow: document.documentElement.scrollWidth > innerWidth}; }""")
        log("TC_005_3", "INFO", f"320px splash: {info}")
        page.screenshot(path=f"{SHOTS}/MOB-320-splash.png")
        if info.get("skip"):
            sx = info["skip"]["x"]
            log("TC_007_3", "INFO", f"skip button at x={sx} on 320px RTL viewport (left side = {sx < 100})")
        dismiss_splash(page)
        # TC_006_3 refresh behavior
        page.reload(wait_until="networkidle"); page.wait_for_timeout(2200)
        again = page.evaluate("""() => document.body.innerText.includes('صباح الخير')""")
        log("TC_006_3", "INFO", f"splash reappears after refresh: {again}")
        dismiss_splash(page)
    except Exception as e:
        log("TC_005_3", "ERROR", str(e)[:130])
    ctx.close()

    # --- main mobile context 390px
    ctx = b.new_context(viewport={"width": 390, "height": 844}, locale="ar-EG",
                        timezone_id="Africa/Cairo", ignore_https_errors=True,
                        is_mobile=True, has_touch=True,
                        user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15")
    page = ctx.new_page()
    page.goto(BASE + "/", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(2200)
    dismiss_splash(page)

    # Hamburger family
    try:
        ham = page.evaluate("""() => { const b = [...document.querySelectorAll('button')].find(x => /☰|menu|القائمة/i.test((x.getAttribute('aria-label')||'') + ' ' + x.innerHTML));
            if (b) { b.click(); return true; } return false; }""")
        page.wait_for_timeout(1500)
        drawer = page.evaluate("""() => { const navs = [...document.querySelectorAll('nav,aside,[class*=drawer],[class*=menu]')].filter(e => e.offsetParent !== null);
            return navs.map(e => ({cls: (e.className||'').slice(0,30), links: e.querySelectorAll('a').length})).slice(0,4); }""")
        log("TC_011_3", "PASS" if ham and drawer else "CHECK", f"hamburger opened={ham}; visible nav blocks: {drawer}")
        page.screenshot(path=f"{SHOTS}/MOB-hamburger.png")
        # double-tap rapid (TC_016_3)
        page.evaluate("""() => { const b = [...document.querySelectorAll('button')].find(x => /☰|menu|القائمة/i.test((x.getAttribute('aria-label')||'') + ' ' + x.innerHTML)); if (b) { b.click(); b.click(); } }""")
        page.wait_for_timeout(900)
        log("TC_016_3", "INFO", "rapid double-tap on hamburger done; page responsive: " + str(page.evaluate("""() => document.readyState""")))
        # backdrop close (TC_020_3): reopen then tap backdrop corner
        page.evaluate("""() => { const b = [...document.querySelectorAll('button')].find(x => /☰|menu|القائمة/i.test((x.getAttribute('aria-label')||'') + ' ' + x.innerHTML)); if (b) b.click(); }""")
        page.wait_for_timeout(1200)
        page.touchscreen.tap(30, 420)
        page.wait_for_timeout(1000)
        log("TC_020_3", "INFO", "backdrop tap after opening menu done")
    except Exception as e:
        log("TC_011_3", "ERROR", str(e)[:130])

    # Bottom navigation
    try:
        tabs = page.evaluate("""() => { const bar = [...document.querySelectorAll('nav,div')].find(e => { const s = getComputedStyle(e);
            return s.position === 'fixed' && Math.abs(e.getBoundingClientRect().bottom - innerHeight) < 3 && e.querySelectorAll('a').length >= 3; });
            return bar ? [...bar.querySelectorAll('a')].map(a => ({t: (a.innerText||'').trim().slice(0,15), h: a.getAttribute('href')||''})) : []; }""")
        log("TC_023_2", "PASS" if len(tabs) >= 4 else "CHECK", f"bottom nav tabs: {tabs}")
        # account tab as guest (TC_029_2)
        acc = page.evaluate("""() => { const a = [...document.querySelectorAll('a')].find(x => /حساب|account/i.test((x.innerText||'') + ' ' + (x.getAttribute('href')||'')) && x.closest('nav,div') && getComputedStyle(x.closest('nav,div')).position === 'fixed');
            if (a) { a.click(); return a.getAttribute('href'); } return null; }""")
        page.wait_for_timeout(2200)
        log("TC_029_2", "PASS" if "/login" in page.url else "CHECK", f"guest tapped account tab (href={acc}) -> {page.url}")
        page.goto(BASE + "/", wait_until="networkidle", timeout=60000); page.wait_for_timeout(1500); dismiss_splash(page)
        # sticky on scroll (TC_027_2)
        page.goto(BASE + "/listings?view=products", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(2200)
        page.evaluate("""() => window.scrollTo(0, 2500)""")
        page.wait_for_timeout(1000)
        vis = page.evaluate("""() => { const bar = [...document.querySelectorAll('nav,div')].find(e => { const s = getComputedStyle(e);
            return s.position === 'fixed' && Math.abs(e.getBoundingClientRect().bottom - innerHeight) < 3; });
            return bar ? bar.getBoundingClientRect().height : 0; }""")
        log("TC_027_2", "PASS" if vis > 0 else "CHECK", f"bottom bar height after scrolling 2500px: {vis}")
        # orientation (TC_032_2)
        page.set_viewport_size({"width": 844, "height": 390})
        page.wait_for_timeout(1200)
        land = page.evaluate("""() => document.documentElement.scrollWidth <= innerWidth + 1""")
        page.set_viewport_size({"width": 390, "height": 844})
        page.wait_for_timeout(1000)
        log("TC_032_2", "INFO", f"no horizontal overflow in landscape: {land}")
    except Exception as e:
        log("TC_023_2", "ERROR", str(e)[:130])

    # Cart badge as guest (TC_025_2) — needs an in-stock product (Nile charger was in stock)
    try:
        page.goto(BASE + "/listings?view=products", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(2200)
        added = page.evaluate("""() => { const cards = [...document.querySelectorAll('a[href*=\"/products/\"]')];
            const target = cards.find(a => (a.innerText||'').includes('نيل فون')) || cards[0];
            if (!target) return 'no card';
            let root = target; for (let i=0;i<4 && root.parentElement;i++) root = root.parentElement;
            const btn = [...root.querySelectorAll('button')].find(x => /أضف|add/i.test(x.innerText||''));
            if (btn) { btn.click(); return 'clicked'; } return 'no add btn'; }""")
        page.wait_for_timeout(2500)
        badge = page.evaluate("""() => { const bar = [...document.querySelectorAll('nav,div')].find(e => getComputedStyle(e).position === 'fixed' && Math.abs(e.getBoundingClientRect().bottom - innerHeight) < 3);
            return bar ? bar.innerText.replace(/\\s+/g,' ').slice(0,80) : 'no bar'; }""")
        log("TC_025_2", "INFO", f"add action: {added}; bottom bar text after: {badge}")
        page.screenshot(path=f"{SHOTS}/MOB-badge.png")
    except Exception as e:
        log("TC_025_2", "ERROR", str(e)[:130])
    b.close()

with open("/home/hatch/workspace/mghara-testing/session2/exec-mobile-results.json", "w") as f:
    json.dump(results, f, ensure_ascii=False, indent=1)
print("DONE-EXEC-MOBILE", flush=True)
