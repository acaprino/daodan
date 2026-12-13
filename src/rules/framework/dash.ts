import { register } from '../../register.js';

register({
  tech: 'dash',
  name: 'Dash',
  type: 'framework',
  pythonImports: ['dash'],
  dependencies: [{ type: 'python', name: 'dash' }],
});
