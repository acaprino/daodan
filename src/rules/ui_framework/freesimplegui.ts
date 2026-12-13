import { register } from '../../register.js';

register({
  tech: 'freesimplegui',
  name: 'FreeSimpleGUI',
  type: 'ui_framework',
  pythonImports: ['FreeSimpleGUI'],
  dependencies: [{ type: 'python', name: 'FreeSimpleGUI' }],
});
