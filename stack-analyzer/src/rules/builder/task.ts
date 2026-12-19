import { register } from '../../register.js';

// The file names Task reads, in its order (taskfile.dev/docs/guide/running-tasks#supported-file-names). A Taskfile with
// no extension is the bash Taskfile convention, which Task does not read.
register({
  tech: 'task',
  name: 'Task',
  type: 'builder',
  files: [
    'Taskfile.yml',
    'taskfile.yml',
    'Taskfile.yaml',
    'taskfile.yaml',
    'Taskfile.dist.yml',
    'taskfile.dist.yml',
    'Taskfile.dist.yaml',
    'taskfile.dist.yaml',
  ],
});
