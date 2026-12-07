import React from 'react';
import { AlertCircle, CheckCircle2 } from 'lucide-react';

export default function RecentErrorsLog({ websites }) {
  // Aggregate recent errors across all sites
  const allErrors = [];

  websites.forEach((site) => {
    const errors = site.recent_errors || [];
    errors.forEach((err) => {
      allErrors.push({
        ...err,
        siteName: site.name,
        siteUrl: site.url
      });
    });
  });

  const parseUtcDate = (dateStr) => {
    if (!dateStr) return new Date();
    if (typeof dateStr === 'string' && !dateStr.endsWith('Z') && !dateStr.includes('+')) {
      return new Date(dateStr + 'Z');
    }
    return new Date(dateStr);
  };

  // Sort by checked_at desc
  allErrors.sort((a, b) => parseUtcDate(b.checked_at) - parseUtcDate(a.checked_at));

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/80 backdrop-blur-lg p-6 shadow-xl">
      <div className="flex items-center gap-2 mb-4">
        <div className="p-2 rounded-lg bg-rose-500/10 text-rose-400">
          <AlertCircle className="w-5 h-5" />
        </div>
        <div>
          <h3 className="text-base font-bold text-slate-100">Recent Incident & Failure Logs</h3>
          <p className="text-xs text-slate-400">Recorded errors when checks failed</p>
        </div>
      </div>

      {allErrors.length === 0 ? (
        <div className="p-6 text-center border border-dashed border-slate-800 rounded-xl bg-slate-950/40">
          <CheckCircle2 className="w-8 h-8 text-emerald-400 mx-auto mb-2 opacity-80" />
          <p className="text-sm font-semibold text-slate-300">No Incidents Detected</p>
          <p className="text-xs text-slate-500 mt-1">All monitored websites are healthy and responding smoothly.</p>
        </div>
      ) : (
        <div className="space-y-3 max-h-60 overflow-y-auto pr-1">
          {allErrors.map((err, idx) => (
            <div key={idx} className="p-3.5 rounded-xl bg-slate-950/80 border border-rose-900/30 flex items-start justify-between gap-4">
              <div>
                <div className="flex items-center gap-2">
                  <span className="text-xs font-bold text-slate-200">{err.siteName}</span>
                  <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-rose-500/20 text-rose-300 border border-rose-500/30">
                    {err.status_code ? `HTTP ${err.status_code}` : 'CHECK FAILED'}
                  </span>
                </div>
                <p className="text-xs font-mono text-rose-300 mt-1">{err.error_message}</p>
              </div>
              <span className="text-[11px] text-slate-500 shrink-0">
                {parseUtcDate(err.checked_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })}
              </span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
