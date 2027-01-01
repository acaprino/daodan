import { register } from '../../register.js';

register({
  tech: 'wxpython',
  name: 'wxPython',
  type: 'ui_framework',
  pythonImports: ['wx'],
  dependencies: [{ type: 'python', name: 'wxpython' }],
});
