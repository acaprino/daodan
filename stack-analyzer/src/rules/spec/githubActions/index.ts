import { detectGithubActionsComponent } from './component.js';
import { register } from '../../../register.js';

register({
  tech: 'github.actions',
  name: 'Github Actions',
  type: 'ci',
  detect: detectGithubActionsComponent,
});

// The same detector adds these two, for the workflows of their folders.
register({ tech: 'forgejo.actions', name: 'Forgejo Actions', type: 'ci' });
register({ tech: 'gitea.actions', name: 'Gitea Actions', type: 'ci' });
