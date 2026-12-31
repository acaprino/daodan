import { register } from '../../register.js';

register({
  tech: 'uvicorn',
  name: 'Uvicorn',
  type: 'tool',
  dependencies: [{ type: 'python', name: 'uvicorn' }],
});
