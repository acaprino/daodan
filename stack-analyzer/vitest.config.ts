// eslint-disable-next-line import/no-unresolved
import { defineConfig } from 'vitest/config';

export default defineConfig({
  test: {
    environment: 'node',
    // include: ['build/**/*.test.js'],
    include: ['src/**/*.test.ts'],
    globalSetup: 'src/tests/readerInputs.global.ts',
    setupFiles: 'src/tests/openedFiles.ts',
    clearMocks: true,
    env: {},
    coverage: {
      enabled: true,
      reporter: ['cobertura'],
      provider: 'v8',
    },
  },
  json: {},
});
