import { register } from '../../register.js';

// PDM lockfile (`pdm.lock`) and PyPI distribution (`pdm`); `[tool.pdm]` inside `pyproject.toml` is recorded by `spec/python/lockfile.ts`.
register({
  tech: 'pdm',
  name: 'PDM',
  type: 'package_manager',
  files: ['pdm.lock'],
  dependencies: [{ type: 'python', name: 'pdm' }],
});
