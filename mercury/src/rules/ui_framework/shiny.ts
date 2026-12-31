import { register } from '../../register.js';

register({
  tech: 'shiny',
  name: 'Shiny',
  type: 'ui_framework',
  pythonImports: ['shiny'],
  dependencies: [{ type: 'python', name: 'shiny' }],
});
