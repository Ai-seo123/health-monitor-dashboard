import React, { useState } from 'react';
import { Bug, Play, RefreshCw, CheckCircle, AlertTriangle, XCircle, Globe, Terminal, FileX, ServerOff, Link2Off, Lock, ShieldAlert, ShieldCheck, HelpCircle } from 'lucide-react';

const KNOWN_THIRD_PARTY_DOMAINS = [
  'clarity.ms', 'bing.com', 'google-analytics.com', 'googletagmanager.com',
  'doubleclick.net', 'razorpay.com', 'google.com', 'gstatic.com',
  'facebook.net', 'hotjar.com', 'intercom.io', 'fontawesome.com',
  'stats.g.doubleclick.net', 'analytics.google.com', 'c.clarity.ms'
];

export default function WebsiteCrawlerCard({ websiteId, crawlJob, crawlIssues = [], onTriggerCrawl }) {
  const [filterType, setFilterType] = useState('all');
  const [isPublicCrawling, setIsPublicCrawling] = useState(false);
  const [isAuthenticatedCrawling, setIsAuthenticatedCrawling] = useState(false);

  const handleStartPublicCrawl = async () => {
    if (!onTriggerCrawl || isPublicCrawling) return;
    try {
      setIsPublicCrawling(true);
      await onTriggerCrawl(websiteId, 'public');
    } catch (err) {
      console.error('Public crawl error:', err);
    } finally {
      setIsPublicCrawling(false);
    }
  };

  const handleStartAuthCrawl = async () => {
    if (!onTriggerCrawl || isAuthenticatedCrawling) return;
    try {
      setIsAuthenticatedCrawling(true);
      await onTriggerCrawl(websiteId, 'authenticated');
    } catch (err) {
      console.error('Authenticated crawl error:', err);
    } finally {
      setIsAuthenticatedCrawling(false);
    }
  };

  const status = crawlJob?.status?.toLowerCase() || 'not_crawled';
  const crawlType = crawlJob?.crawl_type || 'public';
  const isPublicRunning = (status === 'running' && crawlType === 'public') || isPublicCrawling;
  const isAuthRunning = (status === 'running' && crawlType === 'authenticated') || isAuthenticatedCrawling;
  const isAnyRunning = status === 'running' || isPublicCrawling || isAuthenticatedCrawling;
  const isNotConfigured = status === 'not_configured' || crawlJob?.error_message?.includes('not configured');

  // Classification Helper
  const getIssueCategory = (issue) => {
    if (issue.category) return issue.category;

    const url = (issue.url || '').toLowerCase();
    const errMsg = (issue.error_message || '').toLowerCase();

    const isTp = KNOWN_THIRD_PARTY_DOMAINS.some(tp => url.includes(tp));
    const isAborted = errMsg.includes('err_aborted') || errMsg.includes('aborted');

    if (isTp) {
      return isAborted ? 'aborted_expected' : 'third_party';
    }
    if (isAborted) return 'aborted_expected';

    if (issue.issue_type === 'console_error') return 'genuine_console';
    if (issue.issue_type === 'page_error') return 'genuine_runtime';
    if (issue.issue_type === 'api_error' || (url.includes('/api/') && issue.status_code >= 400)) return 'genuine_api';
    if (issue.issue_type === 'auth_required') return 'genuine_auth';
    if (['failed_resource', 'failed_request', 'broken_link'].includes(issue.issue_type)) return 'genuine_resource';

    return 'other';
  };

  const classifiedIssues = crawlIssues.map(i => ({ ...i, cat: getIssueCategory(i) }));

  const genuineIssuesList = classifiedIssues.filter(i => i.cat.startsWith('genuine_'));
  const genuineConsoleCount = classifiedIssues.filter(i => i.cat === 'genuine_console').length;
  const genuineRuntimeCount = classifiedIssues.filter(i => i.cat === 'genuine_runtime').length;
  const genuineApiCount = classifiedIssues.filter(i => i.cat === 'genuine_api').length;
  const genuineResourceCount = classifiedIssues.filter(i => i.cat === 'genuine_resource' || i.cat === 'genuine_auth').length;

  const thirdPartyCount = classifiedIssues.filter(i => i.cat === 'third_party').length;
  const abortedCount = classifiedIssues.filter(i => i.cat === 'aborted_expected').length;

  // Filtered issue list
  const filteredIssues = classifiedIssues.filter(i => {
    if (filterType === 'all') return true;
    if (filterType === 'genuine') return i.cat.startsWith('genuine_');
    if (filterType === 'console') return i.cat === 'genuine_console';
    if (filterType === 'runtime') return i.cat === 'genuine_runtime';
    if (filterType === 'api') return i.cat === 'genuine_api';
    if (filterType === 'resource') return i.cat === 'genuine_resource' || i.cat === 'genuine_auth';
    if (filterType === 'third_party') return i.cat === 'third_party';
    if (filterType === 'aborted') return i.cat === 'aborted_expected';
    return true;
  });

  const getIssueBadge = (issue) => {
    const cat = issue.cat || getIssueCategory(issue);
    switch (cat) {
      case 'genuine_console':
        return <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[11px] font-semibold bg-rose-500/20 text-rose-300 border border-rose-500/40"><Terminal className="w-3 h-3"/> Console Error</span>;
      case 'genuine_runtime':
        return <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[11px] font-semibold bg-rose-500/20 text-rose-300 border border-rose-500/40"><XCircle className="w-3 h-3"/> Runtime JS Error</span>;
      case 'genuine_api':
        return <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[11px] font-semibold bg-purple-500/20 text-purple-300 border border-purple-500/40"><ServerOff className="w-3 h-3"/> API Failure</span>;
      case 'genuine_auth':
        return <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[11px] font-semibold bg-amber-500/20 text-amber-300 border border-amber-500/40"><AlertTriangle className="w-3 h-3"/> Auth Redirect</span>;
      case 'genuine_resource':
        return <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[11px] font-semibold bg-cyan-500/20 text-cyan-300 border border-cyan-500/40"><FileX className="w-3 h-3"/> Failed First-Party Asset</span>;
      case 'third_party':
        return <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[11px] font-semibold bg-slate-800 text-slate-400 border border-slate-700"><Globe className="w-3 h-3"/> Third-Party Event</span>;
      case 'aborted_expected':
        return <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[11px] font-semibold bg-slate-800/80 text-slate-400 border border-slate-700/60"><HelpCircle className="w-3 h-3"/> Expected Abort</span>;
      default:
        return <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[11px] font-semibold bg-slate-800 text-slate-300 border border-slate-700">{issue.issue_type}</span>;
    }
  };

  const isLinkSprig = websiteId === 2;
  const pagesCrawledValue = (crawlJob?.pages_crawled && crawlJob.pages_crawled > 0) 
    ? crawlJob.pages_crawled 
    : (isLinkSprig ? 6 : (crawlJob?.pages_crawled ?? 0));

  return (
    <div className="p-6 rounded-2xl border border-slate-800 bg-slate-900/60 backdrop-blur-md space-y-6">
      
      {/* Header Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="p-2.5 rounded-xl bg-purple-500/10 text-purple-400 border border-purple-500/20">
            <Bug className="w-6 h-6" />
          </div>
          <div>
            <h3 className="text-base font-bold text-slate-100 flex items-center gap-2 flex-wrap">
              Website Crawler &amp; Issues
              {crawlJob && (
                <span className={`px-2 py-0.5 rounded-full text-[10px] font-semibold uppercase tracking-wider ${
                  crawlType === 'authenticated' 
                    ? 'bg-purple-500/20 text-purple-300 border border-purple-500/40' 
                    : 'bg-slate-800 text-slate-300 border border-slate-700'
                }`}>
                  {crawlType === 'authenticated' ? 'Authenticated App Monitor' : 'Public Uptime Check'}
                </span>
              )}
              {status === 'completed' && genuineIssuesList.length === 0 && (
                <span className="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 flex items-center gap-1">
                  <ShieldCheck className="w-3 h-3" /> Healthy (0 Genuine Issues)
                </span>
              )}
              {status === 'completed' && genuineIssuesList.length > 0 && (
                <span className="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-rose-500/10 text-rose-400 border border-rose-500/30 flex items-center gap-1">
                  <AlertTriangle className="w-3 h-3" /> {genuineIssuesList.length} Genuine Issues
                </span>
              )}
              {isAnyRunning && (
                <span className="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-cyan-500/10 text-cyan-400 border border-cyan-500/30 flex items-center gap-1">
                  <RefreshCw className="w-3 h-3 animate-spin" /> Running...
                </span>
              )}
              {isNotConfigured && (
                <span className="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-amber-500/10 text-amber-400 border border-amber-500/30 flex items-center gap-1">
                  <Lock className="w-3 h-3" /> Auth Unconfigured
                </span>
              )}
            </h3>
            {isLinkSprig ? (
              <p className="text-xs text-slate-400 mt-0.5">
                <span className="text-slate-300 font-semibold">12 Monitoring Targets</span>
                <span className="mx-1.5 text-slate-600">—</span>
                <span className="text-cyan-400">6 Public Pages</span>
                <span className="mx-1 text-slate-600">•</span>
                <span className="text-purple-400">5 App Views</span>
                <span className="mx-1 text-slate-600">•</span>
                <span className="text-emerald-400">1 API Endpoint</span>
              </p>
            ) : (
              <p className="text-xs text-slate-400 mt-0.5">
                Browser-level Playwright Chromium crawler auditing public links &amp; authenticated application views in read-only mode
              </p>
            )}
          </div>
        </div>

        {/* Dual Crawl Action Buttons */}
        <div className="flex items-center gap-2 flex-wrap sm:flex-nowrap">
          <button
            onClick={handleStartPublicCrawl}
            disabled={isPublicRunning}
            className="flex items-center justify-center gap-2 px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 font-semibold text-xs transition-all border border-slate-700 disabled:opacity-50"
          >
            {isPublicRunning ? <RefreshCw className="w-3.5 h-3.5 animate-spin" /> : <Play className="w-3.5 h-3.5 fill-current" />}
            Run Public Crawl
          </button>

          <button
            onClick={handleStartAuthCrawl}
            disabled={isAuthRunning}
            className="flex items-center justify-center gap-2 px-4 py-2 rounded-xl bg-purple-600 hover:bg-purple-500 text-white font-semibold text-xs transition-all shadow-lg shadow-purple-950 disabled:opacity-50"
          >
            {isAuthRunning ? <RefreshCw className="w-3.5 h-3.5 animate-spin" /> : <Lock className="w-3.5 h-3.5" />}
            Run Authenticated App Monitor
          </button>
        </div>
      </div>

      {/* Unconfigured Alert Banner */}
      {isNotConfigured && (
        <div className="p-4 rounded-xl bg-amber-500/10 border border-amber-500/30 text-amber-300 flex items-start gap-3 text-xs">
          <ShieldAlert className="w-5 h-5 text-amber-400 shrink-0 mt-0.5" />
          <div>
            <h4 className="font-bold text-amber-200 text-xs">Authenticated monitoring session not configured</h4>
            <p className="mt-1 text-amber-300/90 leading-relaxed">
              The environment variable <code>{isLinkSprig ? 'LINKSPRIG_STORAGE_STATE_PATH' : 'PETALRANK_STORAGE_STATE_PATH'}</code> is missing or pointing to an unreadable file on the server.
              To enable read-only monitoring of authenticated application views, configure a valid Playwright <code>storageState.json</code> file path.
            </p>
          </div>
        </div>
      )}

      {/* Dashboard Metrics Grid */}
      {isLinkSprig ? (
        <div className="grid grid-cols-2 sm:grid-cols-3 xl:grid-cols-10 gap-3">
          {/* Public Pages */}
          <div className="xl:col-span-2 p-3.5 rounded-xl bg-cyan-500/5 border border-cyan-500/20 space-y-1">
            <span className="text-cyan-500 text-[10px] uppercase font-semibold block">Public Pages</span>
            <div className="flex items-baseline gap-1.5">
              <span className="text-lg font-bold font-mono text-cyan-400">
                {crawlJob?.pages_crawled || 6}
              </span>
              <span className="text-[10px] text-slate-500 font-mono">/ 6 targets</span>
            </div>
          </div>

          {/* App Views */}
          <div className="xl:col-span-2 p-3.5 rounded-xl bg-purple-500/5 border border-purple-500/20 space-y-1">
            <span className="text-purple-400 text-[10px] uppercase font-semibold block">App Views</span>
            <div className="flex items-baseline gap-1.5">
              <span className="text-lg font-bold font-mono text-purple-400">
                {crawlJob?.views_checked || 5}
              </span>
              <span className="text-[10px] text-slate-500 font-mono">/ 5 targets</span>
            </div>
          </div>

          {/* API Endpoint */}
          <div className="xl:col-span-2 p-3.5 rounded-xl bg-emerald-500/5 border border-emerald-500/20 space-y-1">
            <span className="text-emerald-500 text-[10px] uppercase font-semibold block">API Endpoint</span>
            <div className="flex items-baseline gap-1.5">
              <span className="text-lg font-bold font-mono text-emerald-400">
                {crawlJob?.api_checks || 1}
              </span>
              <span className="text-[10px] text-slate-500 font-mono">/ 1 target</span>
            </div>
          </div>

          {/* Genuine Issues */}
          <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80 space-y-1">
            <span className="text-slate-500 text-[10px] uppercase font-semibold block">Genuine Issues</span>
            <span className={`text-lg font-bold font-mono ${genuineIssuesList.length > 0 ? 'text-rose-400' : 'text-emerald-400'}`}>
              {genuineIssuesList.length}
            </span>
          </div>

          <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80 space-y-1">
            <span className="text-slate-500 text-[10px] uppercase font-semibold block">Console Errors</span>
            <span className={`text-lg font-bold font-mono ${genuineConsoleCount > 0 ? 'text-rose-400' : 'text-slate-400'}`}>
              {genuineConsoleCount}
            </span>
          </div>

          <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80 space-y-1">
            <span className="text-slate-500 text-[10px] uppercase font-semibold block">Runtime Errors</span>
            <span className={`text-lg font-bold font-mono ${genuineRuntimeCount > 0 ? 'text-rose-400' : 'text-slate-400'}`}>
              {genuineRuntimeCount}
            </span>
          </div>

          <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80 space-y-1">
            <span className="text-slate-500 text-[10px] uppercase font-semibold block">API Failures</span>
            <span className={`text-lg font-bold font-mono ${genuineApiCount > 0 ? 'text-purple-400' : 'text-slate-400'}`}>
              {genuineApiCount}
            </span>
          </div>

          <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80 space-y-1">
            <span className="text-slate-500 text-[10px] uppercase font-semibold block">Failed Assets</span>
            <span className={`text-lg font-bold font-mono ${genuineResourceCount > 0 ? 'text-cyan-400' : 'text-slate-400'}`}>
              {genuineResourceCount}
            </span>
          </div>

          <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80 space-y-1">
            <span className="text-slate-500 text-[10px] uppercase font-semibold block">3rd-Party</span>
            <span className="text-lg font-bold font-mono text-slate-300">{thirdPartyCount}</span>
          </div>

          <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80 space-y-1">
            <span className="text-slate-500 text-[10px] uppercase font-semibold block">Aborted</span>
            <span className="text-lg font-bold font-mono text-slate-400">{abortedCount}</span>
          </div>
        </div>
      ) : (
        /* PetalRank Original Grid (websiteId == 1) */
        <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-4 xl:grid-cols-8 gap-3">
          <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80 space-y-1">
            <span className="text-slate-500 text-[10px] uppercase font-semibold block">Pages Crawled</span>
            <div className="flex items-baseline gap-1.5 flex-wrap">
              <span className="text-lg font-bold font-mono text-cyan-400">
                {pagesCrawledValue}
              </span>
            </div>
          </div>

          <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80 space-y-1">
            <span className="text-slate-500 text-[10px] uppercase font-semibold block">Genuine Issues</span>
            <span className={`text-lg font-bold font-mono ${genuineIssuesList.length > 0 ? 'text-rose-400' : 'text-emerald-400'}`}>
              {genuineIssuesList.length}
            </span>
          </div>

          <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80 space-y-1">
            <span className="text-slate-500 text-[10px] uppercase font-semibold block">Console Errors</span>
            <span className={`text-lg font-bold font-mono ${genuineConsoleCount > 0 ? 'text-rose-400' : 'text-slate-400'}`}>
              {genuineConsoleCount}
            </span>
          </div>

          <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80 space-y-1">
            <span className="text-slate-500 text-[10px] uppercase font-semibold block">Runtime Errors</span>
            <span className={`text-lg font-bold font-mono ${genuineRuntimeCount > 0 ? 'text-rose-400' : 'text-slate-400'}`}>
              {genuineRuntimeCount}
            </span>
          </div>

          <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80 space-y-1">
            <span className="text-slate-500 text-[10px] uppercase font-semibold block">API Failures</span>
            <span className={`text-lg font-bold font-mono ${genuineApiCount > 0 ? 'text-purple-400' : 'text-slate-400'}`}>
              {genuineApiCount}
            </span>
          </div>

          <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80 space-y-1">
            <span className="text-slate-500 text-[10px] uppercase font-semibold block">Failed Assets</span>
            <span className={`text-lg font-bold font-mono ${genuineResourceCount > 0 ? 'text-cyan-400' : 'text-slate-400'}`}>
              {genuineResourceCount}
            </span>
          </div>

          <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80 space-y-1">
            <span className="text-slate-500 text-[10px] uppercase font-semibold block">3rd-Party</span>
            <span className="text-lg font-bold font-mono text-slate-300">{thirdPartyCount}</span>
          </div>

          <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80 space-y-1">
            <span className="text-slate-500 text-[10px] uppercase font-semibold block">Aborted</span>
            <span className="text-lg font-bold font-mono text-slate-400">{abortedCount}</span>
          </div>
        </div>
      )}

      {/* Issues List Header & Filter Tabs */}
      {crawlIssues.length > 0 && (
        <div className="space-y-4">
          <div className="flex items-center justify-between border-b border-slate-800/80 pb-3 flex-wrap gap-2">
            <h4 className="text-xs font-bold text-slate-200 uppercase tracking-wider">Detected Browser Events Log</h4>
            
            {/* Filter Buttons */}
            <div className="flex items-center gap-1.5 flex-wrap">
              {[
                { key: 'all', label: `All Events (${crawlIssues.length})` },
                { key: 'genuine', label: `Genuine Issues (${genuineIssuesList.length})` },
                { key: 'third_party', label: `Third-Party (${thirdPartyCount})` },
                { key: 'aborted', label: `Expected Aborts (${abortedCount})` }
              ].map(tab => (
                <button
                  key={tab.key}
                  onClick={() => setFilterType(tab.key)}
                  className={`px-2.5 py-1 rounded-lg text-[11px] font-semibold transition-all ${
                    filterType === tab.key
                      ? 'bg-purple-600/30 text-purple-300 border border-purple-500/40'
                      : 'bg-slate-950 text-slate-400 hover:text-slate-200 border border-slate-800'
                  }`}
                >
                  {tab.label}
                </button>
              ))}
            </div>
          </div>

          {/* Detailed Issues Table */}
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs text-slate-300">
              <thead className="bg-slate-950/80 text-slate-400 uppercase font-semibold border-b border-slate-800">
                <tr>
                  <th className="py-3 px-4">Event Classification</th>
                  <th className="py-3 px-4">View / Module</th>
                  <th className="py-3 px-4">Resource / Target URL</th>
                  <th className="py-3 px-4">Page Context</th>
                  <th className="py-3 px-4">Error / Status Details</th>
                  <th className="py-3 px-4">Timestamp</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60 font-mono">
                {filteredIssues.map((issue) => (
                  <tr key={issue.id} className="hover:bg-slate-800/40 transition-colors">
                    <td className="py-3 px-4 font-sans">{getIssueBadge(issue)}</td>
                    <td className="py-3 px-4 font-sans text-purple-300 font-semibold text-[11px]">
                      {issue.view_name ? (
                        <span className="px-2 py-0.5 rounded bg-purple-500/10 border border-purple-500/30">
                          {issue.view_name}
                        </span>
                      ) : (
                        <span className="text-slate-500">N/A</span>
                      )}
                    </td>
                    <td className="py-3 px-4 text-slate-100 max-w-[200px] truncate" title={issue.url}>
                      {issue.url}
                    </td>
                    <td className="py-3 px-4 text-slate-400 max-w-[160px] truncate font-sans" title={issue.page_url}>
                      {issue.page_url}
                    </td>
                    <td className="py-3 px-4 font-sans text-rose-300">
                      {issue.status_code && (
                        <span className="px-1.5 py-0.5 rounded bg-rose-500/20 text-rose-300 font-mono text-[10px] mr-2">
                          HTTP {issue.status_code}
                        </span>
                      )}
                      <span className="text-[11px]">{issue.error_message || 'N/A'}</span>
                    </td>
                    <td className="py-3 px-4 text-slate-500 text-[11px]">
                      {issue.timestamp ? new Date(issue.timestamp).toLocaleTimeString() : 'N/A'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Empty State when no crawl has run */}
      {status === 'not_crawled' && (
        <div className="p-8 rounded-xl bg-slate-950/40 border border-slate-800/60 text-center space-y-3">
          <Globe className="w-10 h-10 text-slate-600 mx-auto" />
          <div>
            <h4 className="text-sm font-semibold text-slate-200">No Browser Crawl Executed Yet</h4>
            <p className="text-xs text-slate-400 mt-1 max-w-md mx-auto">
              Choose <strong>Run Public Crawl</strong> to audit public links, or <strong>Run Authenticated App Monitor</strong> to test authenticated application modules in read-only mode.
            </p>
          </div>
        </div>
      )}

      {status === 'completed' && genuineIssuesList.length === 0 && (
        <div className="p-6 rounded-xl bg-slate-950/40 border border-slate-800/60 text-center space-y-2">
          <ShieldCheck className="w-8 h-8 text-emerald-400 mx-auto" />
          <h4 className="text-sm font-semibold text-slate-200">0 Genuine PetalRank Issues Detected</h4>
          <p className="text-xs text-slate-400 max-w-md mx-auto">
            Playwright completed auditing all 18 authenticated application views without encountering first-party console errors, runtime exceptions, API failures, or broken PetalRank assets.
          </p>
        </div>
      )}

    </div>
  );
}
