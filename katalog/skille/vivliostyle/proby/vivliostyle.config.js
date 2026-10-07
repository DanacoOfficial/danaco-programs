// @ts-check
import { defineConfig } from '@vivliostyle/cli';

export default defineConfig({
  title: "Ksiazka Testowa",
  author: "Agent",
  language: "pl",
  size: "A5",
  browser: "chrome@153.0.8010.36",
  image: "ghcr.io/vivliostyle/cli:11.3.3",
  entry: ["manuscript.md"],
});
