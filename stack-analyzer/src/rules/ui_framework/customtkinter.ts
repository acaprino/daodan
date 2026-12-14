import { register } from '../../register.js';

register({
  tech: 'customtkinter',
  name: 'CustomTkinter',
  type: 'ui_framework',
  pythonImports: ['customtkinter'],
  dependencies: [{ type: 'python', name: 'customtkinter' }],
});
