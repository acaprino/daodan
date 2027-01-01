import { register } from '../../register.js';
import { detectMaestroFlow, flowPath } from '../spec/maestro/component.js';

register({
  tech: 'maestro',
  name: 'Maestro',
  type: 'test',
  detect: detectMaestroFlow,
  reads: ['.maestro/', flowPath],
});
