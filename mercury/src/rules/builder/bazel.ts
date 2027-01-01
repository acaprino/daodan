import { register } from '../../register.js';

// The boundary markers of a Bazel repository (bazel.build/concepts/build-ref, src/main/cpp/workspace_layout.cc at 9.3.3).
// BUILD and BUILD.bazel mark packages, which lie inside such a repository; a bare BUILD is also the build file of Pants
// and Please.
register({
  tech: 'bazel',
  name: 'Bazel',
  type: 'builder',
  files: ['MODULE.bazel', 'REPO.bazel', 'WORKSPACE', 'WORKSPACE.bazel'],
});
