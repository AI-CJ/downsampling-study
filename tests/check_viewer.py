"""Exercise the exported file offline in a local Chrome or Chromium browser."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright


def check_viewer(file, executable):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=executable)
        page = browser.new_page(viewport={"width": 1050, "height": 720}, offline=True)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(file.resolve().as_uri())
        plot = page.locator(".js-plotly-plot")
        drag_area = page.locator(".nsewdrag")
        drag_area.wait_for()
        counts = "g => g.data.map(trace => trace.x.filter(x => x !== null).length)"
        assert plot.evaluate(counts) == [202, 20, 20, 20]

        page.locator(".updatemenu-header").click()
        page.locator(".updatemenu-dropdown-button").filter(has_text="40").click()
        assert plot.evaluate(counts) == [202, 80, 80, 80]
        page.locator(".legend .traces").filter(has_text="MinMax").click()
        graph = "document.querySelector('.js-plotly-plot')"
        page.wait_for_function(f"{graph}.data[2].visible === 'legendonly'")

        box = drag_area.bounding_box()
        page.mouse.move(box["x"] + 0.12 * box["width"], box["y"] + 10)
        page.mouse.down()
        page.mouse.move(box["x"] + 0.27 * box["width"], box["y"] + 0.95 * box["height"], steps=10)
        page.mouse.up()
        page.wait_for_function(f"{graph}._fullLayout.xaxis.range[1] < 400")
        drag_area.dblclick()
        page.wait_for_function(f"{graph}._fullLayout.xaxis.range[1] >= 699")
        assert not errors, errors
        browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html", type=Path)
    parser.add_argument("--browser", required=True)
    args = parser.parse_args()
    check_viewer(args.html, args.browser)
