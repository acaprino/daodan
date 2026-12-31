import { register } from '../../register.js';

// Emitted by the Swift manifest reader, independently of the dependency list.
register({
  tech: 'swiftpm',
  name: 'Swift Package Manager',
  type: 'package_manager',
});
