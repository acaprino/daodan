import { register } from '../../register.js';

register({
  tech: 'streamlit',
  name: 'Streamlit',
  type: 'framework',
  pythonImports: ['streamlit'],
  dependencies: [{ type: 'python', name: 'streamlit' }],
});
