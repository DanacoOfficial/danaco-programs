const puppeteer = require("puppeteer-core");
(async () => {
  const browser = await puppeteer.launch({
    executablePath: process.env.PUPPETEER_EXECUTABLE_PATH,
    headless: true,
    args: ["--no-sandbox", "--disable-dev-shm-usage"],
  });
  const page = await browser.newPage();
  await page.setViewport({ width: 800, height: 400 });
  await page.goto("file://" + process.cwd() + "/strona.html");
  const tytul = await page.title();
  const tekstH1 = await page.$eval("#tytul", el => el.textContent);
  console.log("TYTUL_STRONY:", tytul);
  console.log("TEKST_H1:", tekstH1);
  await page.screenshot({ path: "zrzut.png" });
  await page.pdf({ path: "strona.pdf", format: "A5" });
  await browser.close();
})();
