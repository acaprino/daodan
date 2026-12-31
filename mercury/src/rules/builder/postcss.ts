import { register } from '../../register.js';

register({
  tech: 'postcss',
  name: 'PostCSS',
  type: 'builder',
  dependencies: [{ type: 'npm', name: 'postcss' }],
});
