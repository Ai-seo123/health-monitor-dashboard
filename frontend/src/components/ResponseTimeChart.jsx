import React, { useMemo } from 'react';
import { 
  ResponsiveContainer, 
  AreaChart, 
  Area, 
  XAxis, 
  YAxis, 
  Tooltip, 
  CartesianGrid, 
  Legend 
} from 'recharts';
import { Activity } from 'lucide-react';

const RANGE_OPTIONS = [
  { label: '5 min', hours: 0.0833, color: '#f97316', textColor: 'text-orange-400', borderColor: 'border-orange-500/60', bgActive: 'bg-orange-500/20', bgIdle: 'bg-slate-950 hover:bg-orange-500/10' },
  { label: '1 hr',  hours: 1,      color: '#8b5cf6', textColor: 'text-purple-400', borderColor: 'border-purple-500/60', bgActive: 'bg-purple-500/20', bgIdle: 'bg-slate-950 hover:bg-purple-500/10' },
  { label: '24 hr', hours: 24,     color: '#06b6d4', textColor: 'text-cyan-400',   borderColor: 'border-cyan-500/60',   bgActive: 'bg-cyan-500/20',   bgIdle: 'bg-slate-950 hover:bg-cyan-500/10'   },
];

export default function ResponseTimeChart({ histories, websites, chartHours = 24, onHoursChange }) {
  const activeOption = RANGE_OPTIONS.find(o => o.hours === chartHours) || RANGE_OPTIONS[2];

  // Filter history data client-side to the selected window
  const filteredHistories = useMemo(() => {
    if (chartHours >= 1) return histories; // backend already returns the right window for hour-level queries
    // Sub-hour: filter the 24h data already in memory
    const cutoff = Date.now() - chartHours * 60 * 60 * 1000;
    const result = {};
    Object.entries(histories).forEach(([id, list]) => {
      result[id] = (list || []).filter(entry => {
        const ts = entry.checked_at
          ? new Date(entry.checked_at.endsWith('Z') ? entry.checked_at : entry.checked_at + 'Z').getTime()
          : 0;
        return ts >= cutoff;
      });
    });
    return result;
  }, [histories, chartHours]);

  // Build chart time-series data points
  const chartData = useMemo(() => {
    if (!filteredHistories || Object.keys(filteredHistories).length === 0) return [];

    const timeMap = {};

    const parseUtcDate = (dateStr) => {
      if (!dateStr) return null;
      if (typeof dateStr === 'string' && !dateStr.endsWith('Z') && !dateStr.includes('+')) {
        return new Date(dateStr + 'Z');
      }
      return new Date(dateStr);
    };

    websites.forEach((site) => {
      const historyList = filteredHistories[site.id] || [];
      const keyName = site.name;

      historyList.forEach((entry) => {
        if (!entry.checked_at) return;
        const date = parseUtcDate(entry.checked_at);
        const timeLabel = date.toLocaleTimeString([], {
          hour: '2-digit',
          minute: '2-digit',
          ...(chartHours < 1 ? { second: '2-digit' } : {})
        });
        const timeKey = chartHours < 1
          ? date.toISOString().slice(0, 19) // Second resolution for 5-min view
          : date.toISOString().slice(0, 16); // Minute resolution for longer views

        if (!timeMap[timeKey]) {
          timeMap[timeKey] = { timeLabel, timestamp: date.getTime() };
        }
        timeMap[timeKey][keyName] = entry.is_up && entry.response_time_ms ? entry.response_time_ms : null;
      });
    });

    return Object.values(timeMap).sort((a, b) => a.timestamp - b.timestamp);
  }, [filteredHistories, websites, chartHours]);

  const colors = ['#06b6d4', '#8b5cf6', '#3b82f6'];

  const titleText = chartHours < 1
    ? 'Last 5 Minutes Response-Time'
    : chartHours === 1
      ? '1-Hour Response-Time History'
      : '24-Hour Response-Time History';

  const subtitleText = chartHours < 1
    ? 'Live latency metrics (ms) — last 5 minutes'
    : chartHours === 1
      ? 'Latency metrics (ms) captured over past 1 hour'
      : 'Latency metrics (ms) captured over past 24 hours';

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/80 backdrop-blur-lg p-6 shadow-xl">
      
      {/* Header row */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-6">
        <div className="flex items-center gap-2.5">
          <div className="p-2 rounded-lg bg-cyan-500/10 text-cyan-400">
            <Activity className="w-5 h-5" />
          </div>
          <div>
            <h3 className="text-base font-bold text-slate-100">{titleText}</h3>
            <p className="text-xs text-slate-400">{subtitleText}</p>
          </div>
        </div>

        {/* Time-range selector */}
        <div className="flex items-center gap-2">
          {RANGE_OPTIONS.map((opt) => {
            const isActive = chartHours === opt.hours;
            return (
              <button
                key={opt.label}
                onClick={() => onHoursChange && onHoursChange(opt.hours)}
                className={`
                  flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold border transition-all duration-200
                  ${isActive
                    ? `${opt.bgActive} ${opt.textColor} ${opt.borderColor} shadow-sm`
                    : `${opt.bgIdle} text-slate-400 border-slate-800 hover:${opt.textColor}`
                  }
                `}
              >
                {/* Signal dot — always visible, glows when active */}
                <span
                  className={`w-2 h-2 rounded-full shrink-0 transition-all duration-200 ${isActive ? 'animate-pulse shadow-[0_0_6px_1px]' : 'opacity-50'}`}
                  style={{ backgroundColor: opt.color, ...(isActive ? { boxShadow: `0 0 6px 1px ${opt.color}` } : {}) }}
                />
                {opt.label}
              </button>
            );
          })}
        </div>
      </div>

      {/* Chart area */}
      <div className="h-72 w-full">
        {chartData.length === 0 ? (
          <div className="h-full flex flex-col items-center justify-center text-slate-500 text-sm italic border border-dashed border-slate-800 rounded-xl gap-2">
            {chartHours < 1
              ? 'No data in the last 5 minutes — checks run every ~30 seconds'
              : 'Collecting response-time history data...'}
          </div>
        ) : (
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
              <defs>
                {websites.map((site, idx) => {
                  const color = colors[idx % colors.length];
                  return (
                    <linearGradient key={site.id} id={`color-${site.id}`} x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%"  stopColor={color} stopOpacity={0.4} />
                      <stop offset="95%" stopColor={color} stopOpacity={0.0} />
                    </linearGradient>
                  );
                })}
              </defs>

              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" vertical={false} />
              
              <XAxis 
                dataKey="timeLabel" 
                stroke="#64748b" 
                tick={{ fontSize: 11 }}
                tickLine={false}
              />
              
              <YAxis 
                stroke="#64748b" 
                tick={{ fontSize: 11 }}
                tickLine={false}
                unit=" ms"
              />

              <Tooltip 
                contentStyle={{ 
                  backgroundColor: '#090d16', 
                  borderColor: '#334155', 
                  borderRadius: '12px',
                  boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.5)',
                  color: '#f8fafc',
                  fontSize: '12px'
                }}
                formatter={(value) => value ? [`${value} ms`, ''] : ['Offline', '']}
              />

              <Legend 
                wrapperStyle={{ paddingTop: '10px', fontSize: '12px' }}
              />

              {websites.map((site, idx) => {
                const color = colors[idx % colors.length];
                return (
                  <Area
                    key={site.id}
                    type="monotone"
                    dataKey={site.name}
                    stroke={color}
                    strokeWidth={2}
                    fillOpacity={1}
                    fill={`url(#color-${site.id})`}
                    connectNulls
                  />
                );
              })}
            </AreaChart>
          </ResponsiveContainer>
        )}
      </div>
    </div>
  );
}
