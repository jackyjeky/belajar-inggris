"""Jalur gagal: jawab salah sampai nyawa habis, lalu pastikan layar hasil
menampilkan kegagalan dan progres tidak bertambah.

Jalankan dari akar repo:  python tests/test_fail_path.py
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


async def answer_correct(pg):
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


async def run_lesson(pg, lid, screenshot=None, wrong=False):
    await pg.evaluate(f"startLesson(LESSONS.find(l => l.id === '{lid}'))")
    await pg.wait_for_timeout(350)
    if screenshot:
        await pg.screenshot(path=str(OUT / screenshot))

    steps = 0
    while steps < 60:
        steps += 1
        if await pg.query_selector("#btnAgain"):
            break
        if not await pg.evaluate("ses.revealed"):
            if wrong:
                q = await pg.evaluate(
                    "() => { const q = ses.queue[ses.i]; return {t:q.type,"
                    " o:(q.options||[])[0],"
                    " w:(q.words||[]).filter(x => x.real).map(x => x.w)[0]}; }")
                if q["t"] in ("type", "dictation"):
                    await pg.fill("#typed", "zzz")
                elif q["t"] == "readselect":
                    await pg.click(f'[data-word="{q["w"]}"]')
                else:
                    await pg.click(f'[data-opt="{q["o"]}"]')
            else:
                await answer_correct(pg)
        await pg.click("#btnMain")
        await pg.wait_for_timeout(120)

    await pg.wait_for_timeout(300)
    return await pg.evaluate(
        "() => ({xp:S.xp, streak:S.streak,"
        " title:document.querySelector('.result h2')?.textContent ?? null,"
        " acc:document.querySelector('.bignum')?.textContent ?? null,"
        " sub:document.querySelector('.result .qsub')?.textContent ?? null})")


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
        await pg.wait_for_timeout(400)

        passed = await run_lesson(pg, "u1l1")
        print("lulus:", passed)
        await pg.screenshot(path=str(OUT / "result-pass.png"))

        # layar memilih kata dan mendikte, untuk dokumentasi
        for lesson, kind, name in [("u4l2", "readselect", "readselect.png"),
                                   ("u4l1", "dictation", "dictation.png")]:
            await pg.evaluate(f"startLesson(LESSONS.find(l => l.id === '{lesson}'))")
            await pg.wait_for_timeout(350)
            await pg.evaluate("k => { const i = ses.queue.findIndex(q => q.type === k);"
                              " if (i >= 0) { ses.i = i; renderLesson(); } }", kind)
            await pg.wait_for_timeout(250)
            await pg.screenshot(path=str(OUT / name))

        failed = await run_lesson(pg, "u2l1", wrong=True)
        print("gagal:", failed)
        await pg.screenshot(path=str(OUT / "result-fail.png"))
        await b.close()

    print("error konsol:", errs or "tidak ada")
    ok = (passed["xp"] > 0
          and passed["acc"] == "100%"
          and failed["xp"] == passed["xp"]      # gagal tidak menambah XP
          and failed["acc"] != "100%"
          and not errs)
    print("OK" if ok else "GAGAL")
    sys.exit(0 if ok else 1)


asyncio.run(main())
