import { Users, UserCheck, Eye, Clock, Loader2, AlertCircle } from 'lucide-react';

function formatTimestamp(isoString) {
  if (!isoString) return 'Waiting for update...';
  const parsed = new Date(isoString);
  if (Number.isNaN(parsed.getTime())) return 'Just now';
  return parsed.toLocaleTimeString([], {
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
  });
}

export default function LiveActivityMonitor({ activity }) {
  const {
    currentlyOnline = 0,
    totalRegisteredUsers = 0,
    totalVisits = 0,
    lastUpdated = null,
    loading = false,
    error = '',
  } = activity || {};

  return (
    <section
      aria-label="Live user activity monitor"
      className="rounded-2xl border border-slate-200/90 bg-white p-5 shadow-xs"
    >
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl border border-emerald-200 bg-emerald-50 text-emerald-700">
            <Users className="h-4 w-4" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-base font-bold text-[#0B1528]">Live User Activity Monitor</h2>
              <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-200 bg-emerald-50 px-2.5 py-0.5 text-[11px] font-semibold text-emerald-700">
                <span className="relative flex h-2 w-2">
                  <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-emerald-400 opacity-75" />
                  <span className="relative inline-flex h-2 w-2 rounded-full bg-emerald-500" />
                </span>
                Live
              </span>
            </div>
            <p className="text-xs text-slate-500">
              Real-time anonymous visitor presence and workspace registration totals
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2 text-xs text-slate-500">
          {loading ? (
            <span className="inline-flex items-center gap-1.5 text-violet-700">
              <Loader2 className="h-3.5 w-3.5 animate-spin" />
              Updating...
            </span>
          ) : (
            <span className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1 text-[11px] font-medium text-slate-600">
              <Clock className="h-3 w-3 text-slate-400" />
              Last Updated: {formatTimestamp(lastUpdated)}
            </span>
          )}
        </div>
      </div>

      {error ? (
        <div className="mb-4 flex items-center gap-2 rounded-xl border border-amber-200 bg-amber-50 px-3.5 py-2.5 text-xs text-amber-950">
          <AlertCircle className="h-4 w-4 shrink-0 text-amber-700" />
          <span>{error}</span>
        </div>
      ) : null}

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <div className="rounded-2xl border border-emerald-200/80 bg-gradient-to-br from-emerald-50/60 via-white to-white p-4 transition hover:shadow-sm">
          <div className="flex items-start justify-between gap-2">
            <div>
              <p className="text-xs font-semibold tracking-wider text-slate-500 uppercase">
                Currently Online
              </p>
              <div className="mt-2 flex items-baseline gap-2">
                <p
                  data-testid="live-currently-online"
                  className="text-2xl font-bold tracking-tight text-[#0B1528]"
                >
                  {loading && !lastUpdated ? '—' : currentlyOnline}
                </p>
                <span className="inline-flex items-center gap-1 text-[11px] font-semibold text-emerald-700">
                  <span className="h-2 w-2 rounded-full bg-emerald-500" />
                  Active now
                </span>
              </div>
            </div>
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border border-emerald-200 bg-emerald-50 text-emerald-700">
              <Users className="h-5 w-5" />
            </div>
          </div>
          <p className="mt-2 text-xs text-slate-500">
            Unique active visitors within the last 60s
          </p>
        </div>

        <div className="rounded-2xl border border-slate-200/90 bg-white p-4 transition hover:border-violet-200 hover:shadow-sm">
          <div className="flex items-start justify-between gap-2">
            <div>
              <p className="text-xs font-semibold tracking-wider text-slate-500 uppercase">
                Total Registered Users
              </p>
              <p
                data-testid="live-registered-users"
                className="mt-2 text-2xl font-bold tracking-tight text-[#0B1528]"
              >
                {loading && !lastUpdated ? '—' : totalRegisteredUsers}
              </p>
            </div>
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border border-slate-200 bg-slate-100 text-[#0B1528]">
              <UserCheck className="h-5 w-5" />
            </div>
          </div>
          <p className="mt-2 text-xs text-slate-500">Created researcher accounts</p>
        </div>

        <div className="rounded-2xl border border-slate-200/90 bg-white p-4 transition hover:border-violet-200 hover:shadow-sm">
          <div className="flex items-start justify-between gap-2">
            <div>
              <p className="text-xs font-semibold tracking-wider text-slate-500 uppercase">
                Total Visits
              </p>
              <p
                data-testid="live-total-visits"
                className="mt-2 text-2xl font-bold tracking-tight text-[#0B1528]"
              >
                {loading && !lastUpdated ? '—' : totalVisits}
              </p>
            </div>
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border border-purple-100 bg-purple-50 text-purple-700">
              <Eye className="h-5 w-5" />
            </div>
          </div>
          <p className="mt-2 text-xs text-slate-500">Unique browser &amp; QR scan sessions</p>
        </div>
      </div>
    </section>
  );
}
