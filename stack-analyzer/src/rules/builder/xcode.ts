import { register } from '../../register.js';

register({
  tech: 'xcode',
  name: 'Xcode',
  type: 'builder',
  matchFullPath: true,
  files: /(?:^|\/)[^/]+\.xcodeproj\/project\.pbxproj$/,
  example: 'App.xcodeproj/project.pbxproj',
});
