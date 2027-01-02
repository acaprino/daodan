import { composeFile, detectDockerComponent } from './component.js';
import { detectDockerfile } from './dockerfile.js';
import { dockerfileNames } from '../../../managerFiles.js';
import { register } from '../../../register.js';

register({
  tech: 'docker-compose',
  name: 'Docker Compose',
  type: 'tool',
  detect: detectDockerComponent,
  reads: [composeFile],
});

register({
  tech: 'docker',
  name: 'Docker',
  type: 'tool',
  files: ['.dockerignore'],
  detect: detectDockerfile,
  reads: dockerfileNames,
  dependencies: [
    { type: 'githubAction', name: 'docker/login-action' },
    { type: 'npm', name: '@pulumi/docker' },
    { type: 'python', name: 'pulumi-docker' },
    { type: 'golang', name: 'github.com/pulumi/pulumi-docker' },
    { type: 'python', name: 'docker' },
    { type: 'golang', name: 'github.com/docker/docker' },
  ],
});
