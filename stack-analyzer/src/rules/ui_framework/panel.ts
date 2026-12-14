import { register } from '../../register.js';

register({
  tech: 'panel',
  name: 'Panel',
  type: 'ui_framework',
  pythonImports: ['panel'],
  dependencies: [{ type: 'python', name: 'panel' }],
});
