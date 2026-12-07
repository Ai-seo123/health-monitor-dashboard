import React from 'react';
import { Cpu, Key, Activity, CheckCircle, AlertTriangle, XCircle, RefreshCw, ShieldCheck, Database, Link2 } from 'lucide-react';

export default function ServicesHealthGrid({ services = [], credentials = [], usage = [], apiConnections = [], onCheckService, checkingServiceId }) {
  if ((!services || services.length === 0) && (!apiConnections || apiConnections.length === 0)) {
    return null;
  }

  // Target exactly 3 integrations in API Connections & Balance section
  const allowedKeys = ['dataforseo', 'ai_services', 'openrouter', 'gemini_health', 'resend'];

  const rawList = apiConnections && apiConnections.length > 0 ? apiConnections : services.map(s => {
    let connStatus = "Connected";
    if (s.status === 'unavailable' || s.status === 'failed' || s.error_message) {
      connStatus = "Not Connected";
    } else if (s.status === 'last_known') {
      connStatus = "Connected (Last Known)";
    }
    return {
      id: s.id,
      service_key: s.service_key,
      api_name: s.service_name,
      group_name: s.group_name || 'API Services',
      connection_status: connStatus,
      balance_remaining: 'Unavailable',
      usage: 'N/A',
      last_checked: s.last_checked_at,
      error_message: s.error_message,
      monitoring_method: s.monitoring_method
    };
  });

  const connectionsList = rawList.filter(item => {
    const key = (item.service_key || '').toLowerCase();
    const name = (item.api_name || item.service_name || '').toLowerCase();
    return allowedKeys.includes(key) ||
           name.includes('dataforseo') ||
           name.includes('ai providers') ||
           name.includes('openrouter') ||
           name.includes('resend');
  });

  // Group connections by group_name
  const groups = connectionsList.reduce((acc, item) => {
    const group = item.group_name || 'API Services';
    if (!acc[group]) acc[group] = [];
    acc[group].push(item);
    return acc;
  }, {});

  const getConnectionBadge = (status) => {
    const s = (status || '').toLowerCase();
    if (s === 'connected' || s === 'healthy' || s === 'valid' || s === 'active') {
      return (
        <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">
          <CheckCircle className="w-3 h-3" /> Connected
        </span>
      );
    }
    if (s.includes('last known')) {
      return (
        <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-amber-500/10 text-amber-400 border border-amber-500/30">
          <AlertTriangle className="w-3 h-3" /> Connected (Last Known)
        </span>
      );
    }
    if (s.includes('authentication')) {
      return (
        <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-amber-500/20 text-amber-300 border border-amber-500/40">
          <AlertTriangle className="w-3 h-3" /> Auth Issue
        </span>
      );
    }
    if (s.includes('update required')) {
      return (
        <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-cyan-500/20 text-cyan-300 border border-cyan-500/40">
          <Activity className="w-3 h-3" /> Update Required
        </span>
      );
    }
    return (
      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-rose-500/10 text-rose-400 border border-rose-500/30">
        <XCircle className="w-3 h-3" /> {status || 'Not Connected'}
      </span>
    );
  };

  const formatTimestamp = (ts) => {
    if (!ts) return 'Just now';
    try {
      const date = new Date(ts.endsWith('Z') ? ts : ts + 'Z');
      return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
    } catch (e) {
      return 'Just now';
    }
  };

  return (
    <div className="space-y-6">

      {/* API Connections & Balance Section */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-bold text-slate-100 flex items-center gap-2">
            <Cpu className="w-5 h-5 text-cyan-400" />
            API Connections & Balance
          </h2>
          <span className="text-xs text-slate-400">{connectionsList.length} Monitored API Integrations</span>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {Object.entries(groups).map(([groupName, groupItems]) => (
            <div key={groupName} className="p-5 rounded-2xl border border-slate-800 bg-slate-900/60 backdrop-blur-md space-y-4">
              <div className="flex items-center justify-between border-b border-slate-800/80 pb-3">
                <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider flex items-center gap-2">
                  <Link2 className="w-4 h-4 text-cyan-400" />
                  {groupName}
                </h3>
                <span className="text-xs font-mono px-2 py-0.5 rounded bg-slate-800 text-slate-400">
                  {groupItems.length} Providers
                </span>
              </div>

              <div className="space-y-3">
                {groupItems.map((item) => (
                  <div key={item.id} className="p-4 rounded-xl bg-slate-950/50 border border-slate-800/60 hover:border-slate-700 transition-all space-y-3">
                    
                    {/* Card Header: API Name & Connection Badge */}
                    <div className="flex items-center justify-between gap-2">
                      <div>
                        <h4 className="text-sm font-bold text-slate-100">{item.api_name}</h4>
                        <p className="text-xs text-slate-400 font-mono mt-0.5">{item.monitoring_method}</p>
                      </div>
                      <div className="flex items-center gap-2">
                        {getConnectionBadge(item.connection_status)}
                        {onCheckService && (
                          <button
                            onClick={() => onCheckService(item.id)}
                            disabled={checkingServiceId === item.id}
                            className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 transition-colors disabled:opacity-50"
                            title="Run Safe Connection Check"
                          >
                            <RefreshCw className={`w-3.5 h-3.5 ${checkingServiceId === item.id ? 'animate-spin text-cyan-400' : ''}`} />
                          </button>
                        )}
                      </div>
                    </div>

                    {/* Standardized API Card Metrics Grid */}
                    {((item.service_key || '').toLowerCase() === 'resend' || (item.api_name || '').toLowerCase().includes('resend')) ? (
                      <div className="space-y-2 pt-2 border-t border-slate-900 text-xs">
                        <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
                          <div>
                            <span className="text-slate-500 block text-[10px] uppercase font-semibold">Connection</span>
                            <span className={`font-semibold text-xs ${item.connection_status === 'Connected' ? 'text-emerald-400' : 'text-rose-400'}`}>
                              {item.connection_status}
                            </span>
                          </div>

                          <div>
                            <span className="text-slate-500 block text-[10px] uppercase font-semibold">Domain</span>
                            <span className="font-mono text-xs text-slate-200 font-semibold">
                              {item.domain || 'linksprig.com'}
                            </span>
                          </div>

                          <div>
                            <span className="text-slate-500 block text-[10px] uppercase font-semibold">Domain Status</span>
                            <span className={`font-semibold text-xs ${item.domain_status === 'verified' ? 'text-emerald-400' : 'text-amber-400'}`}>
                              {item.domain_status || 'Unavailable'}
                            </span>
                          </div>

                          <div>
                            <span className="text-slate-500 block text-[10px] uppercase font-semibold">Sending</span>
                            <span className={`font-semibold text-xs ${item.sending === 'enabled' ? 'text-emerald-400' : 'text-slate-400'}`}>
                              {item.sending || 'Unavailable'}
                            </span>
                          </div>
                        </div>

                        <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-2 pt-2 border-t border-slate-900/60">
                          <div>
                            <span className="text-slate-500 block text-[10px] uppercase font-semibold">Monthly Quota</span>
                            <span className="font-mono text-xs text-cyan-400 font-semibold">
                              {(item.monthly_used !== undefined && item.monthly_used !== 'Unavailable')
                                ? `${item.monthly_used} / ${item.monthly_limit || 3000}`
                                : 'Unavailable'}
                            </span>
                          </div>

                          <div>
                            <span className="text-slate-500 block text-[10px] uppercase font-semibold">Daily Quota</span>
                            <span className="font-mono text-xs text-cyan-400 font-semibold">
                              {(item.daily_used !== undefined && item.daily_used !== 'Unavailable')
                                ? `${item.daily_used} / ${item.daily_limit || 100}`
                                : 'Unavailable'}
                            </span>
                          </div>

                          <div>
                            <span className="text-slate-500 block text-[10px] uppercase font-semibold">Monthly Remaining</span>
                            <span className="font-mono text-xs text-emerald-400 font-semibold">
                              {(item.monthly_remaining !== undefined && item.monthly_remaining !== 'Unavailable')
                                ? `${item.monthly_remaining}`
                                : 'Unavailable'}
                            </span>
                          </div>

                          <div>
                            <span className="text-slate-500 block text-[10px] uppercase font-semibold">Daily Remaining</span>
                            <span className="font-mono text-xs text-emerald-400 font-semibold">
                              {(item.daily_remaining !== undefined && item.daily_remaining !== 'Unavailable')
                                ? `${item.daily_remaining}`
                                : 'Unavailable'}
                            </span>
                          </div>

                          <div>
                            <span className="text-slate-500 block text-[10px] uppercase font-semibold">Rate Limit</span>
                            <span className="font-mono text-xs text-slate-300 font-semibold">
                              {item.ratelimit_limit || 'Unavailable'}
                            </span>
                          </div>

                          <div>
                            <span className="text-slate-500 block text-[10px] uppercase font-semibold">Rate Remaining</span>
                            <span className="font-mono text-xs text-slate-300 font-semibold">
                              {item.ratelimit_remaining || 'Unavailable'}
                            </span>
                          </div>

                          <div>
                            <span className="text-slate-500 block text-[10px] uppercase font-semibold">Last Checked</span>
                            <span className="font-mono text-[11px] text-slate-400">
                              {formatTimestamp(item.last_checked)}
                            </span>
                          </div>
                        </div>
                      </div>
                    ) : ((item.service_key || '').toLowerCase() === 'gemini_health' || (item.api_name || '').toLowerCase().includes('gemini')) ? (
                      <div className="space-y-2 pt-2 border-t border-slate-900 text-xs">
                        <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
                          <div>
                            <span className="text-slate-500 block text-[10px] uppercase font-semibold">Connection</span>
                            <span className={`font-semibold text-xs ${item.connection_status === 'Connected' ? 'text-emerald-400' : 'text-rose-400'}`}>
                              {item.connection_status}
                            </span>
                          </div>

                          <div>
                            <span className="text-slate-500 block text-[10px] uppercase font-semibold">API</span>
                            <span className="font-mono text-xs text-slate-200 font-semibold">
                              Gemini API
                            </span>
                          </div>

                          <div>
                            <span className="text-slate-500 block text-[10px] uppercase font-semibold">API Status</span>
                            <span className={`font-semibold text-xs ${(item.api_status || '').includes('200') ? 'text-emerald-400' : 'text-amber-400'}`}>
                              {item.api_status || '200 OK'}
                            </span>
                          </div>

                          <div>
                            <span className="text-slate-500 block text-[10px] uppercase font-semibold">Last Checked</span>
                            <span className="font-mono text-[11px] text-slate-400">
                              {formatTimestamp(item.last_checked)}
                            </span>
                          </div>
                        </div>

                        <div className="grid grid-cols-1 sm:grid-cols-3 gap-2 pt-2 border-t border-slate-900/60">
                          <div className="sm:col-span-1">
                            <span className="text-slate-500 block text-[10px] uppercase font-semibold">Configured Models</span>
                            <span className="font-mono text-xs text-cyan-400 font-semibold">
                              Gemini 2.5 Flash, Gemini 2.5 Flash Lite
                            </span>
                          </div>

                          <div>
                            <span className="text-slate-500 block text-[10px] uppercase font-semibold">Monthly Spend</span>
                            <span className="font-mono text-xs text-slate-400 font-semibold">
                              {item.monthly_spend || 'Unavailable'}
                            </span>
                          </div>

                          <div>
                            <span className="text-slate-500 block text-[10px] uppercase font-semibold">Spend Cap</span>
                            <span className="font-mono text-xs text-slate-400 font-semibold">
                              {item.spend_cap || 'Unavailable'}
                            </span>
                          </div>
                        </div>
                      </div>
                    ) : (
                      <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 pt-2 border-t border-slate-900 text-xs">
                        <div>
                          <span className="text-slate-500 block text-[10px] uppercase font-semibold">Connection</span>
                          <span className={`font-semibold text-xs ${item.connection_status.startsWith('Connected') ? 'text-emerald-400' : 'text-rose-400'}`}>
                            {item.connection_status}
                          </span>
                        </div>

                        <div>
                          <span className="text-slate-500 block text-[10px] uppercase font-semibold">Balance / Remaining</span>
                          <span className={`font-mono text-xs font-semibold ${item.balance_remaining === 'Unavailable' ? 'text-slate-400' : 'text-cyan-400'}`}>
                            {item.balance_remaining}
                          </span>
                        </div>

                        <div>
                          <span className="text-slate-500 block text-[10px] uppercase font-semibold">Usage</span>
                          <span className="font-mono text-xs text-slate-300 font-semibold">
                            {item.usage || 'N/A'}
                          </span>
                        </div>

                        <div>
                          <span className="text-slate-500 block text-[10px] uppercase font-semibold">Last Checked</span>
                          <span className="font-mono text-[11px] text-slate-400">
                            {formatTimestamp(item.last_checked)}
                          </span>
                        </div>
                      </div>
                    )}

                    {/* Error message ONLY when connection/credential validation fails */}
                    {item.connection_status !== 'Connected' && item.connection_status !== 'Connected (Last Known)' && item.error_message && (
                      <div className="p-2.5 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs font-mono">
                        Error: {item.error_message}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>

    </div>
  );
}
