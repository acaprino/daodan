import { register } from '../../register.js';
import { detectGradle } from '../spec/jvm/index.js';

register({
  tech: 'gradle',
  name: 'Gradle',
  type: 'package_manager',
  detect: detectGradle,
  reads: [
    'build.gradle',
    'build.gradle.kts',
    'settings.gradle',
    'settings.gradle.kts',
    'gradle/libs.versions.toml',
  ],
  dependencies: [{ type: 'githubAction', name: 'gradle/actions/setup-gradle' }],
});
