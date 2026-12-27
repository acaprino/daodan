import { register } from '../../register.js';

// The three places of the Dev Container specification (https://containers.dev/implementors/spec/#devcontainerjson).
register({
  tech: 'devcontainers',
  name: 'Dev Containers',
  type: 'tool',
  matchFullPath: true,
  files:
    /(?:^|\/)(?:\.devcontainer(?:\/[^/]+)?\/devcontainer\.json|(?<!\.devcontainer\/)\.devcontainer\.json)$/,
  example: '.devcontainer/devcontainer.json',
});
