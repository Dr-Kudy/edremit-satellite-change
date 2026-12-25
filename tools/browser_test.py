"""Optional Playwright smoke test of the delivered HTML at two viewport sizes."""
import csv
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    with (ROOT / "results" / name).open() as stream:
        return list(csv.DictReader(stream))


def exercise(browser, width, height):
    mobile = width < 600
    page = browser.new_page(viewport=dict(width=width,height=height),
                            offline=True, is_mobile=mobile, has_touch=mobile)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("request", lambda req: errors.append(req.url) if req.url.startswith("http") else None)
    page.goto((ROOT / "explore.html").as_uri())
    page.wait_for_selector("#title:not(:empty)",timeout=5000)
    def click(b):
        b.tap() if mobile else b.click()
    def check_width():
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    def shot(name):
        if os.environ.get("SCREENSHOTS"):
            page.screenshot(path=Path(os.environ["SCREENSHOTS"])/f"{name}-{width}.png", full_page=True)
    shot("atlas")
    assert page.locator("img").evaluate("el=>el.naturalWidth") == 987
    assert page.evaluate("""async()=>{let im=new Image();im.src=getComputedStyle(document.querySelector('.photo'))
        .backgroundImage.slice(5,-2);await im.decode();return im.naturalWidth===264&&im.naturalHeight===594}""")
    for j, row in enumerate(read("sites.csv")):
        click(page.locator("nav button").nth(j))
        assert page.locator("#title").inner_text().startswith(row["site"])
        assert row["east"] in page.locator("#xy").inner_text()
        assert row["omit_25"]+"/25" in page.locator("#stress").inner_text()
        assert page.locator("#plot circle").count()==9 and page.locator("#plot rect").count()==9
        assert ("passes." in page.locator("#hits").inner_text()) == (row["selected"]=="True")
        for n in range(4):
            page.locator("#dates").select_option(index=n)
            check_width()
            assert page.locator("#left").evaluate("e=>e.style.backgroundPositionY")==f"{12.5*j:g}%"
    for k, row in enumerate(read("sensitivity.csv")):
        page.locator("#optical").select_option(index=k//3)
        page.locator("#radar").select_option(index=k%3)
        assert page.locator("#hits").inner_text().startswith(row["count"]+" cells in "+row["groups"]+" groups")
    click(page.locator("#reset"))
    assert page.locator("#hits").inner_text().startswith("7 cells in 5 groups")
    for key, pos in [("Home","0%"), ("End","100%")]:
        page.locator("#drag").press(key)
        assert page.locator("#boundary").evaluate("e=>e.style.left")==pos
    click(page.locator("summary").first)
    assert page.locator("#annual tr").count()==9
    click(page.locator("summary").last)
    check_width()
    assert not errors, errors
    print("PASS", width, height, "offline, 9 sites, 4 date pairs, 9 rules, keyboard and layout")
    page.close()


if __name__=="__main__":
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        for dims in ((1440,940),(390,844)):
            exercise(b,*dims)
        b.close()
