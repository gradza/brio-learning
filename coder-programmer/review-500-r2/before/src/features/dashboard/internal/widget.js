import { getSession } from '../../auth/internal/session.js'; // PELANGGARAN: tembus internal auth
export function widget() { return 'widget untuk ' + getSession().user; }
