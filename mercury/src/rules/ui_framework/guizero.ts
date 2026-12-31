import { register } from '../../register.js';

register({
  tech: 'guizero',
  name: 'guizero',
  type: 'ui_framework',
  pythonImports: ['guizero'],
  dependencies: [{ type: 'python', name: 'guizero' }],
});
