import { register } from '../../register.js';

register({
  tech: 'mkdocs',
  name: 'MkDocs',
  type: 'ssg',
  // Both MkDocs and Zensical accept mkdocs.yml. Material declares MkDocs as a requirement.
  dependencies: [
    { type: 'python', name: 'mkdocs' },
    { type: 'python', name: 'mkdocs-material' },
    { type: 'docker', name: 'squidfunk/mkdocs-material' },
  ],
});
