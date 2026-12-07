import React from 'react';
import { Gauge, Info } from 'lucide-react';

export default function UsageLimitsCard({ usage = [] }) {
  if (!usage || usage.length === 0) {
    return null;
  }

  return (
    <div className="p-6 rounded-2xl border border-slate-800 bg-slate-900/60 backdrop-blur-md space-y-4">
      
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <div className="p-2 rounded-lg bg-indigo-500/10 text-indigo-400">
            <Gauge className="w-5 h-5" />
          </div>
          <div>
            <h3 className="text-base font-bold text-slate-100">Internal Feature Usage & Limits</h3>
            <p className="text-xs text-slate-400">Telemetry metrics calculated using actual application usage tracking</p>
          </div>
        </div>
        <span className="text-xs font-mono text-slate-400 px-3 py-1 rounded-full bg-slate-950 border border-slate-800">
          Monthly Window
        </span>
      </div>

      {/* Usage Table */}
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs text-slate-300">
          <thead className="bg-slate-950/80 text-slate-400 uppercase font-semibold border-b border-slate-800">
            <tr>
              <th className="py-3 px-4">Feature</th>
              <th className="py-3 px-4">Used</th>
              <th className="py-3 px-4">Limit</th>
              <th className="py-3 px-4">Remaining</th>
              <th className="py-3 px-4">Usage %</th>
              <th className="py-3 px-4">Source</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60 font-mono">
            {usage.map((item) => {
              const pct = typeof item.usage_pct === 'number' ? item.usage_pct : null;
              
              return (
                <tr key={item.id} className="hover:bg-slate-800/40 transition-colors">
                  <td className="py-3 px-4 font-sans font-semibold text-slate-100">{item.feature_name}</td>
                  <td className="py-3 px-4 text-cyan-400 font-bold">{typeof item.used === 'number' ? item.used.toLocaleString() : item.used}</td>
                  <td className="py-3 px-4 text-slate-300">
                    {typeof item.limit === 'number' ? item.limit.toLocaleString() : item.limit}
                  </td>
                  <td className="py-3 px-4">
                    {item.remaining === 'Unlimited' ? (
                      <span className="px-2 py-0.5 rounded text-[11px] font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">
                        Unlimited
                      </span>
                    ) : item.remaining === 'Unavailable' ? (
                      <span className="px-2 py-0.5 rounded text-[11px] font-semibold bg-amber-500/10 text-amber-400 border border-amber-500/30">
                        Unavailable
                      </span>
                    ) : (
                      <span className="font-bold text-emerald-400">
                        {typeof item.remaining === 'number' ? item.remaining.toLocaleString() : item.remaining}
                      </span>
                    )}
                  </td>
                  <td className="py-3 px-4">
                    {pct !== null ? (
                      <div className="flex items-center gap-2">
                        <div className="w-20 bg-slate-950 rounded-full h-2 overflow-hidden border border-slate-800">
                          <div 
                            className={`h-full rounded-full ${pct > 80 ? 'bg-rose-500' : pct > 50 ? 'bg-amber-400' : 'bg-cyan-400'}`}
                            style={{ width: `${Math.min(pct, 100)}%` }}
                          ></div>
                        </div>
                        <span className="text-slate-300 text-[11px] font-semibold">{pct}%</span>
                      </div>
                    ) : (
                      <span className="text-slate-500">—</span>
                    )}
                  </td>
                  <td className="py-3 px-4 font-sans">
                    <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-slate-950 text-slate-400 border border-slate-800 truncate max-w-[150px] inline-block">
                      {item.source || 'PetalRank Production Telemetry'}
                    </span>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      <div className="flex items-center gap-2 text-[11px] text-slate-400 bg-slate-950/40 p-2.5 rounded-xl border border-slate-800/60">
        <Info className="w-4 h-4 text-cyan-400 shrink-0" />
        <span>Remaining quota is calculated as <code>max(limit - used, 0)</code>. External provider accounts without remaining balance APIs display <strong>Unavailable</strong>.</span>
      </div>

    </div>
  );
}
