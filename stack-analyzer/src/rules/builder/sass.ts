import { register } from '../../register.js';

register({
  tech: 'sass',
  name: 'Sass',
  type: 'builder',
  dependencies: [{ type: 'npm', name: 'sass' }],
});
