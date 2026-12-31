import { register } from '../../register.js';

// Poe the Poet standalone task files (`poethepoet/config/config.py`, `DEFAULT_CONFIG_FILENAMES`) and PyPI distribution.
// `[tool.poe]` inside `pyproject.toml` is recorded by `spec/python/lockfile.ts`.
register({
  tech: 'poethepoet',
  name: 'Poe the Poet',
  type: 'builder',
  files: ['poe_tasks.toml', 'poe_tasks.yaml', 'poe_tasks.json'],
  dependencies: [{ type: 'python', name: 'poethepoet' }],
});
