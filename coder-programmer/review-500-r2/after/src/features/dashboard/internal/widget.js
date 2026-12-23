import { getSession } from '../../../shared/session.js'; // lewat shared, bukan internal auth
export function widget() { return 'widget untuk ' + getSession().user; }
