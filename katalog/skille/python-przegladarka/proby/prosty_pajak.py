import scrapy

class ProstySpider(scrapy.Spider):
    name = "prosty"
    start_urls = ["https://example.com"]
    custom_settings = {
        "ROBOTSTXT_OBEY": True,
        "USER_AGENT": "DanacoBot/1.0 (+https://example.invalid/bot)",
        "DOWNLOAD_DELAY": 0.5,
        "LOG_LEVEL": "WARNING",
    }

    def parse(self, response):
        yield {
            "url": response.url,
            "tytul": response.css("title::text").get(),
            "liczba_linkow": len(response.css("a::attr(href)").getall()),
        }
