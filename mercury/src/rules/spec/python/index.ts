import { detectPythonLockfile, requirementsText } from './lockfile.js';
import { requirementsName } from '../../../managerFiles.js';
import { register } from '../../../register.js';

register({
  tech: 'python',
  name: 'Python',
  type: 'language',
  files: ['requirements.txt'],
  extensions: ['.py', '.gyp', '.py3', '.pyde', '.pyi', '.pyp', '.pyt', '.pyw', '.rpy'],
  dependencies: [
    { type: 'githubAction', name: 'actions/setup-python' },
    { type: 'docker', name: 'python' },
    { type: 'docker', name: 'circleci/python' },
    { type: 'docker', name: 'cimg/python' },
    { type: 'docker', name: 'bitnami/python' },
  ],
  detect: [detectPythonLockfile],
  reads: [
    'pyproject.toml',
    'uv.lock',
    'Pipfile',
    'hatch.toml',
    'setup.cfg',
    'setup.py',
    requirementsName,
    requirementsText,
    // The imports of every rule's `pythonImports`.
    '*.py',
    '*.pyw',
  ],
});
