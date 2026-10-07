import baseline from "./.dependency-cruiser-known-violations.json" with { type: "json" };
export default {
  forbidden: [
    {
      name: "ui-nie-moze-ominac-logiki",
      severity: "error",
      from: { path: "^src/warstwa-ui" },
      to: { path: "^src/warstwa-dane" },
    },
  ],
  options: { knownViolations: baseline },
};
