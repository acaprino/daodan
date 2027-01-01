import { register } from '../../register.js';

// Wireit npm dependency and `package.json#wireit` configuration (`spec/nodejs/component.ts`).
register({
  tech: 'wireit',
  name: 'Wireit',
  type: 'builder',
  dependencies: [{ type: 'npm', name: 'wireit' }],
});
