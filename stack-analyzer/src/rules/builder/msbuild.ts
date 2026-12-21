import { register } from '../../register.js';

// The NuGet reader already validates the project root and its XML namespace.
register({
  tech: 'msbuild',
  name: 'MSBuild',
  type: 'builder',
});
