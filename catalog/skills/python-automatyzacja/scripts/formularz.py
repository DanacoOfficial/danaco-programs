#!/usr/bin/env python3
# skill: python-automatyzacja
# danaco-id: danaco-id-1050
# program: python-automatyzacja
# plik: scripts/formularz.py
"""Test formularza w Selenium: wpisuje imię i ilość, wybiera dostawę, klika, czeka jawnie
(WebDriverWait) na wynik, zapisuje zrzut PNG i wydruk PDF A4. Przeglądarka i sterownik ze
zmiennych nakładki python-automatyzacja (FIREFOX_BIN/GECKODRIVER albo CHROME_BIN/CHROMEDRIVER).
Użycie: formularz.py firefox|chrome ADRES"""
import base64
import os
import sys

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.print_page_options import PrintOptions
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait


def przegladarka(nazwa):
    if nazwa == "firefox":
        from selenium.webdriver.firefox.service import Service
        o = webdriver.FirefoxOptions()
        o.binary_location = os.environ["FIREFOX_BIN"]
        for a in ("-headless", "--width=1280", "--height=800"):
            o.add_argument(a)
        return webdriver.Firefox(options=o, service=Service(os.environ["GECKODRIVER"]))
    from selenium.webdriver.chrome.service import Service
    o = webdriver.ChromeOptions()
    o.binary_location = os.environ["CHROME_BIN"]
    for a in ("--headless=new", "--no-sandbox", "--disable-dev-shm-usage", "--window-size=1280,800"):
        o.add_argument(a)
    return webdriver.Chrome(options=o, service=Service(os.environ["CHROMEDRIVER"]))


def main():
    nazwa, adres = sys.argv[1], sys.argv[2]
    d = przegladarka(nazwa)
    try:
        d.get(adres)
        d.find_element(By.ID, "imie").send_keys("Zażółć")
        pole = d.find_element(By.ID, "ilosc")
        pole.clear()
        pole.send_keys("3")
        Select(d.find_element(By.ID, "dostawa")).select_by_value("paczkomat")
        d.find_element(By.ID, "wyslij").click()
        WebDriverWait(d, 10).until(EC.text_to_be_present_in_element((By.ID, "wynik"), "Dziękujemy"))
        print(nazwa, d.capabilities["browserVersion"].split(".")[0], "|", d.find_element(By.ID, "wynik").text)
        d.save_screenshot(f"{nazwa}.png")
        po = PrintOptions()
        po.page_width, po.page_height, po.background = 21.0, 29.7, True
        with open(f"{nazwa}.pdf", "wb") as f:
            f.write(base64.b64decode(d.print_page(po)))
    finally:
        d.quit()


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-automatyzacja` · danaco-id-1050 · plik `scripts/formularz.py`
