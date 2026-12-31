import { register } from '../../register.js';
import { detectNugetComponent } from '../spec/nuget/component.js';

register({
  tech: 'nuget',
  name: 'NuGet',
  type: 'package_manager',
  files: ['.csproj'],
  detect: detectNugetComponent,
  reads: [
    '*.csproj',
    '*.fsproj',
    '*.vbproj',
    '*.vcxproj',
    'packages.config',
    'packages.lock.json',
    'Directory.Packages.props',
  ],
});
