import { register } from '../../register.js';

register({
  tech: 'superqt',
  name: 'superqt',
  type: 'ui_framework',
  pythonImports: ['superqt'],
  dependencies: [{ type: 'python', name: 'superqt' }],
});
