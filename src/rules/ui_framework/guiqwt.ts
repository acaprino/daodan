import { register } from '../../register.js';

register({
  tech: 'guiqwt',
  name: 'guiqwt',
  type: 'ui_framework',
  pythonImports: ['guiqwt'],
  dependencies: [{ type: 'python', name: 'guiqwt' }],
});
