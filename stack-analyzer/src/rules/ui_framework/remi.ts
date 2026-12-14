import { register } from '../../register.js';

register({
  tech: 'remi',
  name: 'Remi',
  type: 'ui_framework',
  pythonImports: ['remi'],
  dependencies: [{ type: 'python', name: 'remi' }],
});
