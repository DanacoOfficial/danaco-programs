// Stabilizacja przed zrzutem: wyłączenie animacji i przejść, ukrycie kursora, czekanie na fonty.
module.exports = async (page, scenario, vp) => {
  await page.addStyleTag({ content: `*,*::before,*::after{animation:none!important;transition:none!important;caret-color:transparent!important}` });
  await page.evaluate(() => document.fonts.ready);
};
