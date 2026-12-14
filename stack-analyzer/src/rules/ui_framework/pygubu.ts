import { register } from '../../register.js';

register({
  tech: 'pygubu',
  name: 'Pygubu',
  type: 'ui_framework',
  pythonImports: ['pygubu'],
  dependencies: [{ type: 'python', name: 'pygubu' }],
});
