import { register } from '../../register.js';

// Public exports of radix-ui@1.9.1 (dist/index.d.ts). The scope also publishes
// icons and internal utilities, so a namespace match would overstate usage.
const primitives = [
  'accessible-icon',
  'accordion',
  'alert-dialog',
  'aspect-ratio',
  'avatar',
  'checkbox',
  'collapsible',
  'context-menu',
  'dialog',
  'direction',
  'dropdown-menu',
  'form',
  'hover-card',
  'label',
  'menubar',
  'navigation-menu',
  'one-time-password-field',
  'password-toggle-field',
  'popover',
  'portal',
  'progress',
  'radio-group',
  'scroll-area',
  'select',
  'separator',
  'slider',
  'slot',
  'switch',
  'tabs',
  'toast',
  'toggle',
  'toggle-group',
  'toolbar',
  'tooltip',
  'visually-hidden',
];

register({
  tech: 'radixui',
  name: 'Radix UI',
  type: 'ui',
  dependencies: [
    { type: 'npm', name: '@radix-ui/react-context' },
    ...primitives.map((part) => ({ type: 'npm' as const, name: `@radix-ui/react-${part}` })),
    { type: 'npm', name: 'radix-ui' },
  ],
});
