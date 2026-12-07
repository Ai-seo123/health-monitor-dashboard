import React, { useState, useEffect, useCallback } from 'react';

const API_BASE_URL = (typeof import.meta !== 'undefined' && import.meta.env?.VITE_API_BASE_URL)
  || (typeof process !== 'undefined' && process.env?.REACT_APP_API_BASE_URL)
  || '';

export default function ApiCreditsWidget({ hideMongoDB = false, hideDesktopClients = false, hideTaskQueue = false }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [error, setError] = useState(null);
  const [lastUpdated, setLastUpdated] = useState(null);

  const fetchCredits = useCallback(async (isManual = false) => {
    if (isManual) setIsRefreshing(true);
    setError(null);

    try {
      const response = await fetch(`${API_BASE_URL}/api/admin/health/api-credits`, {
        method: 'GET',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
      });

      if (!response.ok) {
        throw new Error(`HTTP error! Status: ${response.status}`);
      }

      const resJson = await response.json();
      if (!resJson.success) {
        throw new Error(resJson.message || 'Failed to fetch API metrics');
      }

      setData(resJson.data);
      setLastUpdated(new Date().toLocaleTimeString());
    } catch (err) {
      console.error('Failed to load API credits:', err);
      setError(err.message || 'Unable to connect to server');
    } finally {
      setLoading(false);
      setIsRefreshing(false);
    }
  }, []);

  useEffect(() => {
    fetchCredits();
    const interval = setInterval(() => fetchCredits(), 60000);
    return () => clearInterval(interval);
  }, [fetchCredits]);

  if (loading) {
    return (
      <div style={styles.container}>
        <div style={{ color: '#64748b', fontSize: '14px' }}>Loading system usage & credits...</div>
      </div>
    );
  }

  const gemini = data?.providers?.gemini || {};
  const emailService = data?.providers?.email_service || {};
  const mongodb = data?.providers?.mongodb || {};
  const internal = data?.internal_quotas || {};

  return (
    <div style={styles.container}>
      {/* Header */}
      <div style={styles.header}>
        <div>
          <h3 style={styles.title}>API Usage & Quotas</h3>
          {lastUpdated && <span style={styles.timestamp}>Last updated: {lastUpdated}</span>}
        </div>
        <button
          onClick={() => fetchCredits(true)}
          disabled={isRefreshing}
          style={styles.refreshBtn}
        >
          {isRefreshing ? 'Refreshing...' : '↻ Refresh'}
        </button>
      </div>

      {error && <div style={styles.errorBanner}>{error}</div>}

      {/* Grid of Metric Cards */}
      <div style={styles.grid}>
        {/* 1. Google Gemini AI Usage */}
        <div style={styles.card}>
          <div style={styles.cardLabel}>Gemini AI Generations</div>
          <div style={styles.cardValue}>
            {internal.ai_messages_today ?? 0} <span style={styles.unit}>calls today</span>
          </div>
          <div style={styles.cardSubtext}>
            Model: <span style={{ color: '#cbd5e1', fontWeight: 500 }}>{gemini.model || 'gemini-2.0-flash'}</span>
          </div>
        </div>

        {/* 2. Email Verifications Quota */}
        <div style={styles.card}>
          <div style={styles.cardLabel}>Email Verifications</div>
          <div style={styles.cardValue}>
            {internal.email_verifications_today ?? 0} <span style={styles.unit}>checked today</span>
          </div>
          <div style={styles.cardSubtext}>Daily limit: 25 / user</div>
        </div>

        {/* 3. Transactional Email Service */}
        <div style={styles.card}>
          <div style={styles.cardLabel}>Email Delivery (Resend)</div>
          <div style={{ ...styles.cardValue, ...(emailService.status === 'healthy' ? styles.success : styles.danger) }}>
            {emailService.status === 'healthy' ? 'Active' : 'Not Configured'}
          </div>
          <div style={styles.cardSubtext}>
            Driver: {emailService.primary_driver || 'None'}
          </div>
        </div>

        {/* 4. Active Desktop Workers — hidden for products that don't use desktop clients (e.g. LinkSprig) */}
        {!hideDesktopClients && (
        <div style={styles.card}>
          <div style={styles.cardLabel}>Online Desktop Clients</div>
          <div style={{ ...styles.cardValue, color: '#38bdf8' }}>
            {internal.online_desktop_clients ?? 0}
          </div>
          <div style={styles.cardSubtext}>
            Registered Users: {internal.total_registered_users ?? 0}
          </div>
        </div>
        )}

        {/* 5. MongoDB Database Status — hidden for products that don't use MongoDB (e.g. LinkSprig) */}
        {!hideMongoDB && (
        <div style={styles.card}>
          <div style={styles.cardLabel}>MongoDB Cluster</div>
          <div style={{ ...styles.cardValue, ...(mongodb.status === 'healthy' ? styles.success : styles.danger) }}>
            {mongodb.status === 'healthy' ? 'Connected' : 'Degraded'}
          </div>
          <div style={styles.cardSubtext}>
            {mongodb.data_size_mb ? `${mongodb.data_size_mb} MB stored` : 'Online'}
          </div>
        </div>
        )}

        {/* 6. Active Task Queues — hidden for products that don't use task queues (e.g. LinkSprig) */}
        {!hideTaskQueue && (
        <div style={styles.card}>
          <div style={styles.cardLabel}>Task Queue</div>
          <div style={styles.cardValue}>
            {internal.queued_tasks ?? 0} <span style={styles.unit}>queued</span>
          </div>
          <div style={styles.cardSubtext}>
            Processing: {internal.processing_tasks ?? 0} tasks
          </div>
        </div>
        )}
      </div>
    </div>
  );
}

const styles = {
  container: {
    padding: '24px',
    borderRadius: '16px',
    border: '1px solid #1e293b',
    backgroundColor: 'rgba(15, 23, 42, 0.6)',
    backdropFilter: 'blur(12px)',
    display: 'flex',
    flexDirection: 'column',
    gap: '20px',
  },
  header: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    borderBottom: '1px solid rgba(30, 41, 59, 0.8)',
    paddingBottom: '16px',
    flexWrap: 'wrap',
    gap: '12px',
  },
  title: {
    fontSize: '16px',
    fontWeight: '700',
    color: '#f8fafc',
    margin: 0,
  },
  timestamp: {
    fontSize: '12px',
    color: '#94a3b8',
    marginTop: '4px',
    display: 'block',
  },
  refreshBtn: {
    padding: '6px 14px',
    borderRadius: '8px',
    backgroundColor: '#1e293b',
    color: '#cbd5e1',
    fontSize: '12px',
    fontWeight: '600',
    border: 'none',
    cursor: 'pointer',
    transition: 'background-color 0.2s',
  },
  errorBanner: {
    padding: '14px',
    borderRadius: '12px',
    backgroundColor: 'rgba(244, 63, 94, 0.1)',
    border: '1px solid rgba(244, 63, 94, 0.3)',
    color: '#fca5a5',
    fontSize: '12px',
    fontFamily: 'monospace',
  },
  grid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))',
    gap: '14px',
  },
  card: {
    padding: '16px',
    borderRadius: '12px',
    backgroundColor: 'rgba(2, 6, 23, 0.6)',
    border: '1px solid rgba(30, 41, 59, 0.8)',
    display: 'flex',
    flexDirection: 'column',
    justifyContent: 'space-between',
    gap: '8px',
  },
  cardLabel: {
    fontSize: '12px',
    fontWeight: '600',
    color: '#94a3b8',
    textTransform: 'uppercase',
    letterSpacing: '0.05em',
  },
  cardValue: {
    fontSize: '18px',
    fontWeight: '700',
    fontFamily: 'monospace',
    color: '#38bdf8',
  },
  unit: {
    fontSize: '12px',
    fontWeight: '400',
    color: '#64748b',
  },
  cardSubtext: {
    fontSize: '12px',
    color: '#94a3b8',
    fontFamily: 'monospace',
  },
  success: {
    color: '#34d399',
  },
  danger: {
    color: '#f87171',
  },
};
