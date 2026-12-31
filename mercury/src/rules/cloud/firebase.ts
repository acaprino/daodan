import { register } from '../../register.js';

register({
  tech: 'firebase',
  name: 'Firebase',
  type: 'cloud',
  files: ['.firebaserc'],
  dotenv: ['FIREBASE_'],
  dependencies: [
    { type: 'ruby', name: 'fastlane-plugin-firebase_app_distribution' },
    { type: 'rust', name: 'firebase-rs' },
    { type: 'npm', name: 'firebase' },
    { type: 'npm', name: /^@firebase\//, example: '@firebase/auth' },
    { type: 'githubAction', name: 'w9jds/firebase-action' },
    {
      type: 'githubAction',
      name: 'wzieba/Firebase-Distribution-Github-Action',
    },
    { type: 'python', name: 'firebase-admin' },
    { type: 'swiftpm', name: 'github.com/firebase/firebase-ios-sdk' },
    { type: 'npm', name: 'firebase-admin' },
    { type: 'pub', name: 'firebase_core' },
    { type: 'pub', name: 'firebase_auth' },
    { type: 'pub', name: 'firebase_storage' },
    { type: 'pub', name: 'firebase_database' },
    { type: 'pub', name: 'firebase' },
  ],
});
