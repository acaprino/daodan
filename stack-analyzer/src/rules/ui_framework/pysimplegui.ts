import { register } from '../../register.js';

register({
  tech: 'pysimplegui',
  name: 'PySimpleGUI',
  type: 'ui_framework',
  pythonImports: ['PySimpleGUI'],
  dependencies: [{ type: 'python', name: 'PySimpleGUI' }],
});
