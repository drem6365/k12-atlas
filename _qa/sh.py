from playwright.sync_api import sync_playwright
CHROME = "/usr/local/bin/chromium"
URL = "file:///home/user/Doubao/chats/38460323011888386/学科知识图谱/K12小初高.html"
def run(pages):
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        for name, w, h, steps in pages:
            pg = b.new_page(viewport={"width": w, "height": h}, has_touch=True, device_scale_factor=1)
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(URL); pg.wait_for_timeout(1200)
            for act in steps:
                try: act(pg)
                except Exception as ex: print("step fail:", ex)
                pg.wait_for_timeout(700)
            pg.screenshot(path=name)
            print(name, "err:", errs[:2])
            pg.close()
        b.close()
