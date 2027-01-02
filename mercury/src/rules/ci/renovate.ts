import { renovateConfig } from '../../managerFiles.js';
import { register } from '../../register.js';

register({
  tech: 'renovate',
  name: 'Renovate',
  type: 'ci',
  files: renovateConfig,
  dependencies: [{ type: 'npm', name: 'renovate' }],
});
