import { register } from '../../register.js';

register({
  tech: 'onnx',
  name: 'ONNX',
  type: 'tool',
  dependencies: [{ type: 'python', name: 'onnx' }],
});
