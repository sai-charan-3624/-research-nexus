export const VISITOR_ID_STORAGE_KEY = 'rn_visitor_id_v1';
export const VISITOR_LAST_HB_STORAGE_KEY = 'rn_visitor_last_hb_v1';
export const HEARTBEAT_INTERVAL_MS = 20000;
export const STATS_REFRESH_INTERVAL_MS = 10000;
const TAB_THROTTLE_MS = 15000;

const VALID_VISITOR_ID_RE = /^[A-Za-z0-9_-]{16,64}$/;

function generateAnonymousVisitorId() {
  try {
    if (typeof window !== 'undefined' && window.crypto?.randomUUID) {
      return `vis_${window.crypto.randomUUID().replace(/-/g, '')}`;
    }
  } catch {
    // Fallback below
  }
  const randA = Math.random().toString(36).slice(2, 12);
  const randB = Math.random().toString(36).slice(2, 12);
  const timePart = Date.now().toString(36);
  return `vis_${timePart}${randA}${randB}`.slice(0, 36);
}

export function getOrCreateVisitorId() {
  try {
    const existing = window.localStorage.getItem(VISITOR_ID_STORAGE_KEY);
    if (existing && VALID_VISITOR_ID_RE.test(existing)) {
      return existing;
    }
    const created = generateAnonymousVisitorId();
    window.localStorage.setItem(VISITOR_ID_STORAGE_KEY, created);
    return created;
  } catch {
    return generateAnonymousVisitorId();
  }
}

export function claimHeartbeatSlot(force = false) {
  const now = Date.now();
  try {
    const raw = window.localStorage.getItem(VISITOR_LAST_HB_STORAGE_KEY);
    const last = raw ? Number(raw) : 0;
    if (!force && Number.isFinite(last) && now - last < TAB_THROTTLE_MS) {
      return false;
    }
    window.localStorage.setItem(VISITOR_LAST_HB_STORAGE_KEY, String(now));
    return true;
  } catch {
    return true;
  }
}
