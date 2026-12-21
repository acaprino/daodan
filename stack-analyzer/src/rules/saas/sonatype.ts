import { register } from '../../register.js';

register({
  tech: 'sonatype',
  name: 'Sonatype',
  type: 'saas',
  dependencies: [
    { type: 'maven', name: 'org.sonatype.central:central-publishing-maven-plugin' },
  ],
});
