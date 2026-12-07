"""Uji pelajaran bacaan: 10 soal, cloze, pemahaman, dikte, dan progresnya tersimpan.

Jalankan dari akar repo:  python tests/test_reading.py

Pelajaran dibuka lewat localStorage supaya unit 5 tidak perlu diunlock manual:
semua pelajaran unit 1-4 dan dua pelajaran pertama unit 3 ditandai selesai.
"""
import os
import pathlib
import sys

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]
URL = (ROOT / "index.html").as_uri()
OUT = pathlib.Path(__file__).resolve().parent / "out"
CHANNEL = os.environ.get("PW_CHANNEL", "msedge")

DONE = {f"u{u}l{l}": True for u in range(1, 5) for l in range(1, 5) if not (u == 3 and l > 2)}
STATE = {"xp": 0, "streak": 0, "last": None, "day": None, "dayXp": 0, "done": DONE, "rate": 0.9}


def main():
    OUT.mkdir(exist_ok=True)
    errs = []

    with sync_playwright() as p:
        b = p.chromium.launch(channel=CHANNEL) if CHANNEL else p.chromium.launch()
        page = b.new_page(viewport={"width": 390, "height": 844})
        page.on("console", lambda m: errs.append(f"{m.type}: {m.text}")
                if m.type == "error" else None)
        page.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))

        page.goto(URL)
        page.evaluate("s => localStorage.setItem('inggris_v1', JSON.stringify(s))", STATE)
        page.reload()

        print("baris pelajaran:", page.eval_on_selector_all("[data-lesson]", "e => e.length"))
        print("unit:", page.eval_on_selector_all(".unit-head h2", "e => e.map(x => x.textContent)"))

        page.click('[data-lesson="u5l1"]')
        page.wait_for_timeout(300)

        n = page.evaluate("() => ses.queue.length")
        print("jumlah soal:", n)
        print("jenis:", page.evaluate("() => ses.queue.map(q => q.type)"))
        assert n == 10, f"pelajaran bacaan harus 10 soal, dapat {n}"

        seen_cloze = seen_comp = False
        for _ in range(n):
            q = page.evaluate("""() => { const q = ses.queue[ses.i];
                return { type:q.type, answer:q.answer, blanks:q.blanks || null,
                         words:q.words ? q.words.map(w => [w.w, w.real]) : null }; }""")

            if q["type"] == "cloze":
                for w in q["blanks"]:
                    page.evaluate("w => [...document.querySelectorAll('[data-bank]')]"
                                  ".find(b => b.dataset.bank === w).click()", w)
                page.wait_for_timeout(120)
                if not seen_cloze:
                    page.screenshot(path=str(OUT / "cloze-filled.png"))
            elif q["type"] == "readselect":
                for w, real in q["words"]:
                    if real:
                        page.evaluate("w => [...document.querySelectorAll('[data-word]')]"
                                      ".find(b => b.dataset.word === w).click()", w)
            elif q["type"] in ("type", "dictation"):
                page.fill("#typed", q["answer"])
            else:
                page.evaluate("a => [...document.querySelectorAll('[data-opt]')]"
                              ".find(b => b.dataset.opt === a).click()", q["answer"])

            assert not page.eval_on_selector("#btnMain", "b => b.disabled"), \
                f"tombol periksa mati padahal sudah dijawab ({q['type']})"

            page.click("#btnMain")
            page.wait_for_timeout(160)
            fb = page.eval_on_selector(".fb", "e => e.className")
            assert "ok" in fb, f"jawaban benar tidak diterima ({q['type']}): {fb}"

            if q["type"] == "comp" and not seen_comp:
                page.screenshot(path=str(OUT / "comp.png"))
                seen_comp = True
            page.click("#btnMain")
            page.wait_for_timeout(140)

        title = page.eval_on_selector(".result h2", "e => e.textContent")
        acc = page.eval_on_selector(".bignum", "e => e.textContent")
        state = page.evaluate("() => { const s = JSON.parse(localStorage.getItem('inggris_v1'));"
                              " return {xp:s.xp, done:Object.keys(s.done).filter(k => k.startsWith('u5'))}; }")
        print("hasil:", title, "| akurasi:", acc)
        print("tersimpan:", state)

        page.click("#btnHome")
        page.wait_for_timeout(200)
        unlocked = page.eval_on_selector('[data-lesson="u5l2"]', "b => !b.disabled")
        print("u5l2 terbuka:", unlocked)

        page.set_viewport_size({"width": 320, "height": 720})
        page.click('[data-lesson="u5l2"]')
        page.wait_for_timeout(250)
        overflow = page.evaluate(
            "() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
        print("meluber di 320px:", overflow)
        b.close()

    print("error konsol:", errs or "tidak ada")
    ok = (acc == "100%" and "u5l1" in state["done"] and unlocked
          and overflow == 0 and not errs)
    print("OK" if ok else "GAGAL")
    sys.exit(0 if ok else 1)


main()
