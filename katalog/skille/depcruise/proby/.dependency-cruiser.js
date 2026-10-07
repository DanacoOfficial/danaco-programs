export default {
  forbidden: [
    {
      name: "ui-nie-moze-ominac-logiki",
      severity: "error",
      comment: "warstwa-ui nie moze importowac bezposrednio z warstwa-dane, tylko przez warstwa-logika",
      from: { path: "^src/warstwa-ui" },
      to: { path: "^src/warstwa-dane" },
    },
  ],
  options: {},
};
