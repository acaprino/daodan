import { register } from '../../register.js';

register({
  tech: 'tksheet',
  name: 'tksheet',
  type: 'ui_framework',
  pythonImports: ['tksheet'],
  dependencies: [{ type: 'python', name: 'tksheet' }],
});
