import { register } from '../../register.js';

register({
  tech: 'pywebview',
  name: 'pywebview',
  type: 'ui_framework',
  pythonImports: ['webview'],
  dependencies: [{ type: 'python', name: 'pywebview' }],
});
