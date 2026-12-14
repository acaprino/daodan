import { register } from '../../register.js';

register({
  tech: 'tsnode',
  name: 'ts-node',
  type: 'runtime',
  dependencies: [{ type: 'npm', name: 'ts-node' }],
});
