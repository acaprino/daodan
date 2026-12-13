import { register } from '../../register.js';

register({
  tech: 'dearpygui',
  name: 'Dear PyGui',
  type: 'ui_framework',
  pythonImports: ['dearpygui'],
  dependencies: [{ type: 'python', name: 'dearpygui' }],
});
