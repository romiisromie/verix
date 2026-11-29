"""Иконка приложения 1024×1024 (без прозрачности, как требует App Store) и экран заставки 2732×2732.
Запуск: python mobile/make_assets.py  (нужен Playwright: pip install playwright)."""
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path(__file__).parent / "assets"
OUT.mkdir(exist_ok=True)

# Тот же логотип, что и на сайте, на сплошном жёлтом фоне: iOS сам скругляет углы иконки
ICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="1024" height="1024">
  <rect width="64" height="64" fill="#ffd23f"/>
  <path d="M15 19 L30 47 L45 19" fill="none" stroke="#1b1a3a" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="52" cy="13" r="4.5" fill="#ff4f9a" stroke="#1b1a3a" stroke-width="2"/>
</svg>"""

SPLASH = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2732 2732" width="2732" height="2732">
  <rect width="2732" height="2732" fill="#fffaf0"/>
  <g transform="translate(1066 1066) scale(9.4)">
    <rect x="9" y="9" width="50" height="50" rx="11" fill="#1b1a3a"/>
    <rect x="5" y="5" width="50" height="50" rx="11" fill="#ffd23f" stroke="#1b1a3a" stroke-width="3"/>
    <path d="M17 17 L30 45 L43 17" fill="none" stroke="#1b1a3a" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="46" cy="14" r="4" fill="#ff4f9a" stroke="#1b1a3a" stroke-width="1.5"/>
  </g>
</svg>"""

def render(svg, size, name, dark_bg=None):
    html = f"<html><body style='margin:0;background:transparent'>{svg}</body></html>"
    page.set_viewport_size({"width": size, "height": size})
    page.set_content(html)
    page.locator("svg").screenshot(path=str(OUT / name), omit_background=False)

with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge")
    page = browser.new_page()
    render(ICON, 1024, "icon-only.png")
    render(SPLASH, 2732, "splash.png")
    render(SPLASH.replace("#fffaf0", "#16141f"), 2732, "splash-dark.png")
    browser.close()
print("ok:", [f.name for f in OUT.iterdir()])
