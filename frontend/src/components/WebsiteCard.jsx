import React from 'react';
import { 
  CheckCircle2, 
  XCircle, 
  Clock, 
  ShieldCheck, 
  ShieldAlert, 
  ShieldX, 
  ExternalLink, 
  Play, 
  AlertTriangle,
  Zap,
  Percent
} from 'lucide-react';

export default function WebsiteCard({ site, checking, onManualCheck, onEdit }) {
  const check = site.latest_check || {};
  const isUp = check.is_up;

  const parseUtcDate = (dateStr) => {
    if (!dateStr) return null;
    if (typeof dateStr === 'string' && !dateStr.endsWith('Z') && !dateStr.includes('+')) {
      return new Date(dateStr + 'Z');
    }
    return new Date(dateStr);
  };

  // Format SSL Info
  const formatSsl = () => {
    if (check.ssl_valid === null) return { status: 'N/A', color: 'text-slate-400', icon: ShieldAlert };
    if (check.ssl_valid) {
      if (!check.ssl_expiry) return { status: 'Valid', color: 'text-emerald-400', icon: ShieldCheck };
      const expiryDate = parseUtcDate(check.ssl_expiry);
      const diffDays = Math.ceil((expiryDate - new Date()) / (1000 * 60 * 60 * 24));
      return {
        status: `Valid (${diffDays}d left)`,
        expiry: expiryDate.toLocaleDateString(),
        color: diffDays < 15 ? 'text-amber-400' : 'text-emerald-400',
        icon: ShieldCheck
      };
    }
    return { status: 'Invalid / Expired', color: 'text-rose-400', icon: ShieldX };
  };

  const sslInfo = formatSsl();
  const SslIcon = sslInfo.icon;

  // Format last checked relative time
  const formatLastChecked = (isoString) => {
    if (!isoString) return 'Never checked';
    const date = parseUtcDate(isoString);
    const now = new Date();
    const diffSec = Math.floor((now - date) / 1000);
    if (diffSec < 60) return `${diffSec}s ago`;
    const diffMin = Math.floor(diffSec / 60);
    if (diffMin < 60) return `${diffMin}m ago`;
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  return (
    <div className={`relative flex flex-col justify-between rounded-2xl border transition-all duration-200 p-6 bg-slate-900/80 backdrop-blur-lg shadow-xl hover:shadow-2xl ${
      isUp ? 'border-slate-800 hover:border-slate-700' : 'border-rose-900/40 hover:border-rose-800/60'
    }`}>
      
      {/* Top Bar: Name, URL, Status Badge */}
      <div>
        <div className="flex items-start justify-between gap-3 mb-4">
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-lg font-bold text-slate-100">{site.name}</h2>
              <a 
                href={site.url} 
                target="_blank" 
                rel="noreferrer" 
                className="text-slate-500 hover:text-cyan-400 transition-colors"
                title="Open URL"
              >
                <ExternalLink className="w-4 h-4" />
              </a>
            </div>
            <p className="text-xs text-slate-400 truncate max-w-xs font-mono mt-0.5">{site.url}</p>
          </div>

          {/* Status Badge */}
          <div className={`flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold border ${
            isUp 
              ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30' 
              : 'bg-rose-500/10 text-rose-400 border-rose-500/30'
          }`}>
            <span className={`w-2 h-2 rounded-full ${isUp ? 'bg-emerald-400 animate-pulse' : 'bg-rose-500'}`}></span>
            {isUp ? 'ONLINE' : 'OFFLINE'}
          </div>
        </div>

        {/* Metrics Grid */}
        <div className="grid grid-cols-2 gap-3 mb-4">
          
          {/* HTTP Status */}
          <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800/80">
            <span className="text-[10px] font-semibold tracking-wider uppercase text-slate-400 block mb-1">
              HTTP Status
            </span>
            <div className="flex items-center gap-1.5">
              {check.status_code ? (
                <span className={`text-base font-bold font-mono ${
                  check.status_code >= 200 && check.status_code < 400 ? 'text-emerald-400' : 'text-rose-400'
                }`}>
                  {check.status_code}
                </span>
              ) : (
                <span className="text-base font-bold font-mono text-slate-500">N/A</span>
              )}
            </div>
          </div>

          {/* Response Time */}
          <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800/80">
            <span className="text-[10px] font-semibold tracking-wider uppercase text-slate-400 block mb-1">
              Response Time
            </span>
            <div className="flex items-center gap-1">
              <Zap className="w-4 h-4 text-cyan-400" />
              <span className={`text-base font-bold font-mono ${
                !check.response_time_ms ? 'text-slate-500' :
                check.response_time_ms < 300 ? 'text-emerald-400' :
                check.response_time_ms < 800 ? 'text-amber-400' : 'text-rose-400'
              }`}>
                {check.response_time_ms ? `${check.response_time_ms} ms` : 'N/A'}
              </span>
            </div>
          </div>

          {/* 24h Uptime % */}
          <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800/80">
            <span className="text-[10px] font-semibold tracking-wider uppercase text-slate-400 block mb-1">
              24h Uptime
            </span>
            <div className="flex items-center gap-1">
              <Percent className="w-3.5 h-3.5 text-blue-400" />
              <span className="text-base font-bold font-mono text-blue-400">
                {site.uptime_percentage}%
              </span>
            </div>
          </div>

          {/* SSL Validity */}
          <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800/80">
            <span className="text-[10px] font-semibold tracking-wider uppercase text-slate-400 block mb-1">
              SSL Certificate
            </span>
            <div className="flex items-center gap-1.5">
              <SslIcon className={`w-4 h-4 ${sslInfo.color}`} />
              <span className={`text-xs font-semibold truncate ${sslInfo.color}`}>
                {sslInfo.status}
              </span>
            </div>
          </div>

        </div>

        {/* Error Alert Message (if check failed) */}
        {check.error_message && (
          <div className="mb-4 p-3 rounded-xl bg-rose-500/10 border border-rose-500/20 text-rose-300 text-xs flex items-start gap-2">
            <AlertTriangle className="w-4 h-4 text-rose-400 shrink-0 mt-0.5" />
            <div>
              <span className="font-semibold block">Last Error:</span>
              <p className="font-mono text-[11px] break-all">{check.error_message}</p>
            </div>
          </div>
        )}
      </div>

      {/* Card Footer: Timestamp & Action Button */}
      <div className="pt-4 border-t border-slate-800/80 flex items-center justify-between gap-2">
        <div className="flex items-center gap-1.5 text-xs text-slate-400">
          <Clock className="w-3.5 h-3.5 text-slate-500" />
          <span>Checked {formatLastChecked(check.checked_at)}</span>
        </div>

        <button
          onClick={() => onManualCheck(site.id)}
          disabled={checking}
          className="flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-semibold bg-cyan-600/20 hover:bg-cyan-600/30 text-cyan-300 border border-cyan-500/30 disabled:opacity-50 transition-all hover:scale-[1.02] active:scale-[0.98]"
        >
          <Play className={`w-3.5 h-3.5 fill-current ${checking ? 'animate-spin' : ''}`} />
          <span>{checking ? 'Checking...' : 'Check Now'}</span>
        </button>
      </div>

    </div>
  );
}
