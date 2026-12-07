import React, { useState } from 'react';
import { History, CheckCircle2, XCircle, Clock, Zap, AlertTriangle, Layers } from 'lucide-react';

export default function StatusHistoryTimeline({ histories, websites }) {
  // Active tab state: 'all', or site.id (1 for PetalRank, 2 for LinkSprig)
  const [selectedSiteId, setSelectedSiteId] = useState('all');

  const parseUtcDate = (dateStr) => {
    if (!dateStr) return null;
    if (typeof dateStr === 'string' && !dateStr.endsWith('Z') && !dateStr.includes('+')) {
      return new Date(dateStr + 'Z');
    }
    return new Date(dateStr);
  };

  // Combine and sort real health checks from SQLite histories
  const getTimelineItems = (siteIdFilter) => {
    const items = [];

    websites.forEach((site) => {
      if (siteIdFilter !== 'all' && site.id !== Number(siteIdFilter)) return;
      const historyList = histories[site.id] || [];

      historyList.forEach((entry) => {
        items.push({
          ...entry,
          siteId: site.id,
          siteName: site.name,
          siteUrl: site.url
        });
      });
    });

    // Sort newest checks first
    return items.sort((a, b) => {
      const dateA = parseUtcDate(a.checked_at);
      const dateB = parseUtcDate(b.checked_at);
      return (dateB?.getTime() || 0) - (dateA?.getTime() || 0);
    });
  };

  const currentTimeline = getTimelineItems(selectedSiteId);

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/80 backdrop-blur-lg p-6 shadow-xl space-y-6">
      
      {/* Header & Site Filter Tabs */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-800/80 pb-4">
        <div className="flex items-center gap-2.5">
          <div className="p-2 rounded-lg bg-cyan-500/10 text-cyan-400">
            <History className="w-5 h-5" />
          </div>
          <div>
            <h3 className="text-base font-bold text-slate-100">Status History Timeline</h3>
            <p className="text-xs text-slate-400">Real-time SQLite check events logged per website</p>
          </div>
        </div>

        {/* Separate Site Tabs */}
        <div className="flex items-center gap-1.5 p-1 rounded-xl bg-slate-950/80 border border-slate-800">
          <button
            onClick={() => setSelectedSiteId('all')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
              selectedSiteId === 'all'
                ? 'bg-cyan-600 text-white shadow-md shadow-cyan-600/20'
                : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            All Sites
          </button>
          {websites.map((site) => (
            <button
              key={site.id}
              onClick={() => setSelectedSiteId(site.id)}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                selectedSiteId === site.id
                  ? 'bg-cyan-600 text-white shadow-md shadow-cyan-600/20'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              {site.name}
            </button>
          ))}
        </div>
      </div>

      {/* Timeline List View */}
      {currentTimeline.length === 0 ? (
        <div className="p-8 text-center border border-dashed border-slate-800 rounded-xl bg-slate-950/40">
          <Layers className="w-8 h-8 text-slate-500 mx-auto mb-2 opacity-60" />
          <p className="text-sm font-semibold text-slate-400">No Timeline Records Found</p>
          <p className="text-xs text-slate-500 mt-1">Health check events will populate here as checks run.</p>
        </div>
      ) : (
        <div className="relative pl-4 space-y-4 max-h-96 overflow-y-auto pr-2 before:absolute before:left-6 before:top-3 before:bottom-3 before:w-0.5 before:bg-slate-800">
          {currentTimeline.map((item, idx) => {
            const parsedDate = parseUtcDate(item.checked_at);
            const dateStr = parsedDate ? parsedDate.toLocaleDateString() : '';
            const timeStr = parsedDate ? parsedDate.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' }) : '';

            return (
              <div key={item.id || idx} className="relative flex items-start gap-4 group">
                
                {/* UP / DOWN Status Node Circle */}
                <div className={`relative z-10 p-1.5 rounded-full border shadow-md shrink-0 ${
                  item.is_up 
                    ? 'bg-slate-950 text-emerald-400 border-emerald-500/50 shadow-emerald-500/10' 
                    : 'bg-slate-950 text-rose-400 border-rose-500/50 shadow-rose-500/10'
                }`}>
                  {item.is_up ? (
                    <CheckCircle2 className="w-4 h-4" />
                  ) : (
                    <XCircle className="w-4 h-4" />
                  )}
                </div>

                {/* Timeline Event Card */}
                <div className="flex-1 p-3.5 rounded-xl bg-slate-950/70 border border-slate-800/80 group-hover:border-slate-700 transition-all shadow-sm">
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-1.5">
                    
                    {/* Site Badge & UP/DOWN Label */}
                    <div className="flex items-center gap-2">
                      <span className="text-xs font-bold text-slate-200">{item.siteName}</span>
                      <span className={`px-2 py-0.5 rounded text-[10px] font-bold border uppercase tracking-wider ${
                        item.is_up 
                          ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30' 
                          : 'bg-rose-500/10 text-rose-400 border-rose-500/30'
                      }`}>
                        {item.is_up ? 'UP' : 'DOWN'}
                      </span>
                    </div>

                    {/* Local Timestamp */}
                    <div className="flex items-center gap-1.5 text-[11px] font-mono text-slate-400">
                      <Clock className="w-3 h-3 text-slate-500" />
                      <span>{dateStr} {timeStr}</span>
                    </div>
                  </div>

                  {/* Metrics Row */}
                  <div className="flex items-center gap-4 text-xs font-mono text-slate-400 pt-1">
                    <div>
                      <span className="text-slate-500">Status: </span>
                      <span className={item.status_code >= 200 && item.status_code < 400 ? 'text-emerald-400 font-bold' : 'text-rose-400 font-bold'}>
                        {item.status_code ? `HTTP ${item.status_code}` : 'N/A'}
                      </span>
                    </div>

                    <div>
                      <span className="text-slate-500">Latency: </span>
                      <span className="text-cyan-400 font-bold">
                        {item.response_time_ms ? `${item.response_time_ms} ms` : 'N/A'}
                      </span>
                    </div>
                  </div>

                  {/* Error Message if DOWN/Error */}
                  {item.error_message && (
                    <div className="mt-2.5 p-2 rounded-lg bg-rose-500/10 border border-rose-500/20 text-rose-300 text-xs font-mono flex items-start gap-1.5">
                      <AlertTriangle className="w-3.5 h-3.5 text-rose-400 shrink-0 mt-0.5" />
                      <span>{item.error_message}</span>
                    </div>
                  )}

                </div>

              </div>
            );
          })}
        </div>
      )}

    </div>
  );
}
