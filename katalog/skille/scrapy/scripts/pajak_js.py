# skill: scrapy
# danaco-id: danaco-id-0211
# program: scrapy
# plik: scripts/pajak_js.py
"""Pobiera stronę przez scrapy-playwright (Chromium) albo zwykłym pobieraniem i liczy elementy li.produkt.
Użycie: scrapy runspider pajak_js.py -a adres=URL [-a js=0]
js=1 (domyślnie) renderuje JavaScript, js=0 pobiera surowy HTML z serwera."""
import scrapy


class StronaJsSpider(scrapy.Spider):
    name = "strona_js"
    custom_settings = {
        "DOWNLOAD_HANDLERS": {
            "http": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
            "https": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
        },
        "PLAYWRIGHT_LAUNCH_OPTIONS": {"headless": True},
    }

    def __init__(self, adres=None, js="1", **kw):
        super().__init__(**kw)
        self.adres, self.renderuj = adres, js == "1"

    async def start(self):
        yield scrapy.Request(self.adres, meta={"playwright": self.renderuj})

    def parse(self, response):
        print("elementow:", len(response.css("li.produkt")))

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `scrapy` · danaco-id-0211 · plik `scripts/pajak_js.py`
