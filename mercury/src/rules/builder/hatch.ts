import { register } from '../../register.js';

// Hatch standalone configuration (`hatch.toml`) and PyPI distribution (`hatch`).
// `[tool.hatch]` inside `pyproject.toml` is recorded by `spec/python/lockfile.ts`; build backend `hatchling` stays separate.
register({
  tech: 'hatch',
  name: 'Hatch',
  type: 'builder',
  files: ['hatch.toml'],
  dependencies: [{ type: 'python', name: 'hatch' }],
});
