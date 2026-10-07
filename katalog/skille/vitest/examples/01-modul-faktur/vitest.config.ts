import { defineConfig } from 'vitest/config';
export default defineConfig({
  test: {
    include: ['src/**/*.test.{ts,js,tsx,jsx}', 'test/**/*.test.{ts,js,tsx,jsx}'],
    environment: 'node',              // plik DOM: komentarz // @vitest-environment happy-dom
    restoreMocks: true,               // atrapy przywracane po każdym teście – brak przecieków stanu
    unstubGlobals: true, unstubEnvs: true,
    testTimeout: 5_000,
    coverage: {
      provider: 'v8',
      include: ['src/**/*.{ts,js,tsx,jsx}'],
      exclude: ['**/*.test.*', '**/*.bench.*', '**/*.d.ts', 'src/**/index.{ts,js}'],
      reporter: ['text-summary', 'json-summary', 'html'],
      reportsDirectory: 'wyniki/pokrycie',
      thresholds: { lines: 80, branches: 75, functions: 80, statements: 80 },
    },
  },
});
