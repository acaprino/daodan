import { register } from '../../register.js';

// Taskipy PyPI distribution (`taskipy`); `[tool.taskipy]` inside `pyproject.toml` is recorded by `spec/python/lockfile.ts`.
register({
  tech: 'taskipy',
  name: 'Taskipy',
  type: 'builder',
  dependencies: [{ type: 'python', name: 'taskipy' }],
});
