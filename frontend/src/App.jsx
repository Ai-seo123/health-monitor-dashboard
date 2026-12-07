import React, { useState, useEffect, useCallback } from 'react';
import Header from './components/Header';
import WebsiteCard from './components/WebsiteCard';
import ServicesHealthGrid from './components/ServicesHealthGrid';
import ApiCreditsWidget from './components/ApiCreditsWidget';
import ResponseTimeChart from './components/ResponseTimeChart';
import StatusHistoryTimeline from './components/StatusHistoryTimeline';
import RecentErrorsLog from './components/RecentErrorsLog';
import EditWebsiteModal from './components/EditWebsiteModal';
import WebsiteCrawlerCard from './components/WebsiteCrawlerCard';
import { AlertTriangle, Server, CheckCircle2, ShieldCheck, Activity } from 'lucide-react';

export default function App() {
  const [activeTab, setActiveTab] = useState('petalrank'); // 'petalrank' or 'linksprig'
  const [systemHealth, setSystemHealth] = useState(null);
  const [websites, setWebsites] = useState([]);
  const [overviewData, setOverviewData] = useState(null);
  const [histories, setHistories] = useState({});
  const [chartHours, setChartHours] = useState(24);
  const [loading, setLoading] = useState(true);
  const [checkingSiteId, setCheckingSiteId] = useState(null);
  const [checkingServiceId, setCheckingServiceId] = useState(null);
  const [errorMsg, setErrorMsg] = useState(null);
  const [isConfigOpen, setIsConfigOpen] = useState(false);

  // Active website object based on tab selection
  const activeSite = websites.find(s => s.name.toLowerCase() === activeTab) || websites[0] || null;
  const activeSiteId = activeSite ? activeSite.id : (activeTab === 'linksprig' ? 2 : 1);

  // Fetch all dashboard & tab data
  const fetchData = useCallback(async () => {
    try {
      setLoading(true);
      setErrorMsg(null);

      // Fetch system health & websites list
      const [healthRes, sitesRes] = await Promise.all([
        fetch('/api/health'),
        fetch('/api/websites')
      ]);

      if (!healthRes.ok || !sitesRes.ok) {
        throw new Error('Failed to connect to monitoring backend service');
      }

      const healthData = await healthRes.json();
      const sitesData = await sitesRes.json();

      setSystemHealth(healthData);
      setWebsites(sitesData);

      // Determine active site ID
      const targetSite = sitesData.find(s => s.name.toLowerCase() === activeTab) || sitesData[0];
      const targetSiteId = targetSite ? targetSite.id : (activeTab === 'linksprig' ? 2 : 1);

      // Fetch overview data for the selected tab website
      const [overviewRes, historyRes] = await Promise.all([
        fetch(`/api/websites/${targetSiteId}/overview`),
        fetch(`/api/websites/${targetSiteId}/history?hours=24`)
      ]);

      if (overviewRes.ok) {
        const overviewJson = await overviewRes.json();
        setOverviewData(overviewJson);
      }

      if (historyRes.ok) {
        const histJson = await historyRes.json();
        setHistories({ [targetSiteId]: histJson.history || [] });
        setChartHours(24);
      }
    } catch (err) {
      console.error('Fetch error:', err);
      setErrorMsg(err.message || 'Error communicating with server');
    } finally {
      setLoading(false);
    }
  }, [activeTab]);

  // Initial load & 30-second interval refresh
  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 30000);
    return () => clearInterval(interval);
  }, [fetchData]);

  // Manual Check Now trigger for website HTTP
  const handleManualCheck = async (websiteId) => {
    try {
      setCheckingSiteId(websiteId);
      const res = await fetch(`/api/websites/${websiteId}/check`, {
        method: 'POST'
      });
      if (!res.ok) {
        throw new Error('Health check trigger failed');
      }
      await fetchData();
    } catch (err) {
      console.error('Manual check failed:', err);
      setErrorMsg('Manual health check failed to run');
    } finally {
      setCheckingSiteId(null);
    }
  };

  // Manual Check trigger for single Service
  const handleCheckService = async (serviceId) => {
    try {
      setCheckingServiceId(serviceId);
      const res = await fetch(`/api/websites/${activeSiteId}/services/${serviceId}/check`, {
        method: 'POST'
      });
      if (!res.ok) {
        throw new Error('Service check failed');
      }
      await fetchData();
    } catch (err) {
      console.error('Service check failed:', err);
      setErrorMsg('Service check failed to run');
    } finally {
      setCheckingServiceId(null);
    }
  };

  // Trigger Website Crawler
  const handleTriggerCrawl = async (websiteId, crawlType = 'public') => {
    try {
      const res = await fetch(`/api/websites/${websiteId}/crawl`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ crawl_type: crawlType })
      });
      if (!res.ok) {
        throw new Error('Failed to launch website crawler');
      }
      await fetchData();
    } catch (err) {
      console.error('Trigger crawl error:', err);
      setErrorMsg('Failed to launch website crawler');
    }
  };

  // Save Configured Websites
  const handleSaveConfig = async (formData) => {
    for (const item of formData) {
      await fetch(`/api/websites/${item.id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name: item.name, url: item.url })
      });
    }
    await fetchData();
  };

  // Active website metrics
  const siteSummary = overviewData?.website || activeSite;
  const servicesList = overviewData?.services || [];
  const usageList = overviewData?.usage || [];
  const credentialsList = overviewData?.credentials || [];
  const apiConnectionsList = overviewData?.api_connections || [];
  const recentErrorsList = overviewData?.recent_errors || [];
  const latestCrawlJob = overviewData?.latest_crawl || null;
  const crawlIssuesList = overviewData?.crawl_issues || [];

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans">
      
      {/* Dashboard Top Navigation Header with Tab Switcher */}
      <Header
        systemHealth={systemHealth}
        loading={loading}
        activeTab={activeTab}
        onTabChange={(tab) => {
          setActiveTab(tab);
          setOverviewData(null);
        }}
        onRefresh={fetchData}
        onOpenConfig={() => setIsConfigOpen(true)}
      />

      {/* Main Content Area */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
        
        {/* Error Banner if API fails */}
        {errorMsg && (
          <div className="p-4 rounded-2xl bg-rose-500/10 border border-rose-500/30 text-rose-300 text-sm flex items-center justify-between shadow-lg">
            <div className="flex items-center gap-2">
              <AlertTriangle className="w-5 h-5 text-rose-400 shrink-0" />
              <span>{errorMsg}</span>
            </div>
            <button 
              onClick={fetchData} 
              className="text-xs font-semibold px-3 py-1 rounded-lg bg-rose-500/20 hover:bg-rose-500/30 transition-colors"
            >
              Retry Connection
            </button>
          </div>
        )}

        {/* Application Status Banner */}
        <div className="p-6 rounded-2xl border border-slate-800 bg-gradient-to-r from-slate-900/90 via-slate-900/60 to-slate-950 backdrop-blur-md space-y-4">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
            <div>
              <div className="flex items-center gap-2">
                <span className={`w-3 h-3 rounded-full ${activeTab === 'petalrank' ? 'bg-cyan-400 shadow-lg shadow-cyan-500/50' : 'bg-purple-400 shadow-lg shadow-purple-500/50'}`}></span>
                <h2 className="text-xl font-bold uppercase tracking-wide text-white">
                  {activeTab === 'petalrank' ? 'PetalRank Dashboard' : 'LinkSprig Dashboard'}
                </h2>
              </div>
              <p className="text-xs text-slate-400 mt-1">
                Isolated application telemetry & safe read-only monitoring workspace
              </p>
            </div>

            {/* Quick Status Stats */}
            <div className="flex items-center gap-4 flex-wrap text-xs">
              <div className="px-3.5 py-2 rounded-xl bg-slate-950 border border-slate-800 flex items-center gap-2">
                <Server className="w-4 h-4 text-cyan-400" />
                <span className="text-slate-400">Site Status:</span>
                <span className={`font-bold font-mono ${siteSummary?.latest_check?.is_up ? 'text-emerald-400' : 'text-rose-400'}`}>
                  {siteSummary?.latest_check?.is_up ? 'ONLINE (200 OK)' : 'OFFLINE'}
                </span>
              </div>

              <div className="px-3.5 py-2 rounded-xl bg-slate-950 border border-slate-800 flex items-center gap-2">
                <Activity className="w-4 h-4 text-purple-400" />
                <span className="text-slate-400">Uptime (24h):</span>
                <span className="font-bold font-mono text-emerald-400">
                  {siteSummary?.uptime_percentage != null ? `${siteSummary.uptime_percentage}%` : '100%'}
                </span>
              </div>

              <div className="px-3.5 py-2 rounded-xl bg-slate-950 border border-slate-800 flex items-center gap-2">
                <ShieldCheck className="w-4 h-4 text-emerald-400" />
                <span className="text-slate-400">Services Monitored:</span>
                <span className="font-bold font-mono text-cyan-400">{servicesList.length} Endpoints</span>
              </div>
            </div>
          </div>
        </div>

        {/* Website Card Section */}
        <section className="space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-bold text-slate-100">Live Website Status</h3>
            <span className="text-xs text-slate-400">Auto-refreshing every 30 seconds</span>
          </div>

          {!activeSite && loading ? (
            <div className="h-64 rounded-2xl bg-slate-900/50 border border-slate-800 animate-pulse"></div>
          ) : activeSite ? (
            <div className="max-w-2xl">
              <WebsiteCard
                site={activeSite}
                checking={checkingSiteId === activeSite.id}
                onManualCheck={handleManualCheck}
              />
            </div>
          ) : null}
        </section>

        {/* API Connections & Balance Section */}
        <section>
          <ServicesHealthGrid
            services={servicesList}
            credentials={credentialsList}
            usage={usageList}
            apiConnections={apiConnectionsList}
            onCheckService={handleCheckService}
            checkingServiceId={checkingServiceId}
          />
        </section>

        {/* LinkSprig API Usages & Credits Widget — hidden from UI; backend logic preserved */}
        {/* {activeTab === 'linksprig' && (
          <section>
            <ApiCreditsWidget hideMongoDB={true} hideDesktopClients={true} hideTaskQueue={true} />
          </section>
        )} */}

        {/* Website Crawler & Issues Section */}
        <section>
          <WebsiteCrawlerCard
            websiteId={activeSiteId}
            crawlJob={latestCrawlJob}
            crawlIssues={crawlIssuesList}
            onTriggerCrawl={handleTriggerCrawl}
          />
        </section>

        {/* 24-Hour Latency Recharts Graph */}
        <section>
          <ResponseTimeChart
            histories={histories}
            websites={activeSite ? [activeSite] : []}
            chartHours={chartHours}
            onHoursChange={async (h) => {
              setChartHours(h);
              const siteId = activeSite ? activeSite.id : activeSiteId;
              try {
                const res = await fetch(`/api/websites/${siteId}/history?hours=${h}`);
                if (res.ok) {
                  const json = await res.json();
                  setHistories({ [siteId]: json.history || [] });
                }
              } catch (e) {
                console.error('History fetch error:', e);
              }
            }}
          />
        </section>

        {/* Status History Timeline */}
        <section>
          <StatusHistoryTimeline histories={histories} websites={activeSite ? [activeSite] : []} />
        </section>

        {/* Failure & Incident Log */}
        <section>
          <RecentErrorsLog websites={activeSite ? [{ ...activeSite, recent_errors: recentErrorsList }] : []} />
        </section>

      </main>

      {/* Footer */}
      <footer className="border-t border-slate-800/80 bg-slate-950 py-6 text-center text-xs text-slate-500">
        Website Health Monitor • Enterprise Dual-Tab Telemetry • Flask, SQLite, React & Recharts
      </footer>

      {/* Configuration Modal */}
      <EditWebsiteModal
        isOpen={isConfigOpen}
        onClose={() => setIsConfigOpen(false)}
        websites={websites}
        onSave={handleSaveConfig}
      />

    </div>
  );
}
