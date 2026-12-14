import { register } from '../../register.js';

register({
  tech: 'pyface',
  name: 'Pyface',
  type: 'ui_framework',
  pythonImports: ['pyface'],
  dependencies: [{ type: 'python', name: 'pyface' }],
});
