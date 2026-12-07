"""Jalan satu pelajaran sampai selesai, cek state tersimpan.

Jalankan dari akar repo:  python tests/test_smoke.py
Butuh Playwright + browser Chromium:  pip install playwright && playwright install
Kalau tidak mau mengunduh browser, pakai Edge yang sudah terpasang:
    set PW_CHANNEL=msedge        (PowerShell: $env:PW_CHANNEL="msedge")
"""
import asyncio
import os
import pathlib
import sys

from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]
URL = (ROOT / "index.html").as_uri()
OUT = pathlib.Path(__file__).resolve().parent / "out"
CHANNEL = os.environ.get("PW_CHANNEL", "msedge")


async def main():
    OUT.mkdir(exist_ok=True)
    errs = []
    async with async_playwright() as p:
        b = await p.chromium.launch(channel=CHANNEL) if CHANNEL else await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        pg = await ctx.new_page()
        pg.on("console", lambda m: errs.append(f"{m.type}: {m.text}")
              if m.type in ("error", "warning") else None)
        pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))

        await pg.goto(URL)
        await pg.wait_for_timeout(500)
        await pg.screenshot(path=str(OUT / "home.png"), full_page=True)

        desktop = await ctx.new_page()
        await desktop.set_viewport_size({"width": 1280, "height": 900})
        await desktop.goto(URL)
        await desktop.wait_for_timeout(400)
        await desktop.screenshot(path=str(OUT / "home-desktop.png"))
        await desktop.close()

        await pg.click('[data-lesson="u1l1"]')
        await pg.wait_for_timeout(400)

        steps = 0
        while steps < 40:
            steps += 1
            if await pg.query_selector("#btnAgain"):
                break
            if not await pg.evaluate("!!(typeof ses !== 'undefined' && ses.revealed)"):
                q = await pg.evaluate(
                    "() => { const q = ses.queue[ses.i]; return {t:q.type, a:q.answer,"
                    " w:(q.words||[]).filter(x => x.real).map(x => x.w)}; }")
                if q["t"] in ("type", "dictation"):
                    await pg.fill("#typed", q["a"])
                elif q["t"] == "readselect":
                    for w in q["w"]:
                        await pg.click(f'[data-word="{w}"]')
                else:
                    await pg.click(f'[data-opt="{q["a"]}"]')
            await pg.click("#btnMain")
            await pg.wait_for_timeout(180)

        await pg.wait_for_timeout(300)
        await pg.screenshot(path=str(OUT / "result.png"))

        state = await pg.evaluate(
            "() => ({xp:S.xp, streak:S.streak, done:Object.keys(S.done), dayXp:S.dayXp})")
        await b.close()

    print("langkah:", steps)
    print("state:", state)
    print("error konsol:", errs or "tidak ada")
    ok = steps < 40 and state["xp"] > 0 and "u1l1" in state["done"] and not errs
    print("OK" if ok else "GAGAL")
    sys.exit(0 if ok else 1)


asyncio.run(main())
