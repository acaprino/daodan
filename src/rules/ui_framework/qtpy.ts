import { register } from '../../register.js';

register({
  tech: 'qtpy',
  name: 'QtPy',
  type: 'ui_framework',
  pythonImports: ['qtpy'],
  dependencies: [{ type: 'python', name: 'QtPy' }],
});
