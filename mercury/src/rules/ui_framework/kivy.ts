import { register } from '../../register.js';

register({
  tech: 'kivy',
  name: 'Kivy',
  type: 'ui_framework',
  pythonImports: ['kivy'],
  dependencies: [{ type: 'python', name: 'Kivy' }],
});
