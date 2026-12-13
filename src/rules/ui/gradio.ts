import { register } from '../../register.js';

register({
  tech: 'gradio',
  name: 'Gradio',
  type: 'ui',
  pythonImports: ['gradio'],
  dependencies: [{ type: 'python', name: 'gradio' }],
});
