import { register } from '../../register.js';

register({
  tech: 'fastlane',
  name: 'fastlane',
  type: 'builder',
  dependencies: [{ type: 'ruby', name: 'fastlane' }],
});
