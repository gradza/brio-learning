import { getSession } from '../../../shared/session.js';
export function authLabel() { return 'auth:' + getSession().user; }
