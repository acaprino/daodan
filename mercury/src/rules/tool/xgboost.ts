import { register } from '../../register.js';

register({
  tech: 'xgboost',
  name: 'XGBoost',
  type: 'tool',
  dependencies: [{ type: 'python', name: 'xgboost' }],
});
