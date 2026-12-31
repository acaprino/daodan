import { register } from '../../register.js';

register({
  tech: 'firebase.firestore',
  name: 'Firebase Firestore',
  type: 'db',
  dependencies: [
    {
      type: 'terraform.resource',
      name: /^google_firestore_/,
      example: 'google_firestore_database',
    },
    { type: 'php', name: 'google/cloud-firestore' },
    { type: 'terraform.resource', name: 'airbyte_destination_firestore' },
    { type: 'pub', name: 'cloud_firestore' },
    { type: 'golang', name: 'cloud.google.com/go/firestore' },
  ],
});
