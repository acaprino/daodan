import { register } from '../../register.js';
import { detectAnt } from '../spec/jvm/ant.js';

register({
  tech: 'ant',
  name: 'Apache Ant',
  type: 'builder',
  detect: detectAnt,
  reads: ['build.xml'],
});
