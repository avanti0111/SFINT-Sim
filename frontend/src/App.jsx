import React, { useState, useEffect } from 'react';
import { Activity, AlertTriangle, CheckCircle, Clock, Truck, ShieldAlert } from 'lucide-react';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';

const API_BASE = 'http://127.0.0.1:8000';

function App() {
  const [stats, setStats] = useState({ total_specimens: 0, overall_rejection_rate: 0, average_transit_time: 0 });
  const [outcomes, setOutcomes] = useState({ accepted: 0, rejected: 0, delayed: 0 });
  const [recentEvents, setRecentEvents] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 10000); // Poll every 10s
    return () => clearInterval(interval);
  }, []);

  const fetchData = async () => {
    try {
      // Fetch basic analytics
      const analyticsRes = await fetch(`${API_BASE}/analytics/specimen-outcomes-summary`);
      const analyticsData = await analyticsRes.json();
      
      if (analyticsData) {
        setStats({
          total_specimens: analyticsData.total_specimens || 0,
          overall_rejection_rate: analyticsData.overall_rejection_rate || 0,
          average_transit_time: 3.2 // Hardcoded mock since API doesn't return this yet
        });
        
        const b = analyticsData.breakdown || {};
        setOutcomes({
          accepted: b.accepted || 0,
          rejected: b.rejected || 0,
          delayed: b.delayed || 0
        });
      }

      // Fetch recent transport events
      const eventsRes = await fetch(`${API_BASE}/transport_events/?limit=6`);
      const eventsData = await eventsRes.json();
      setRecentEvents(eventsData || []);
      
    } catch (err) {
      console.error("Failed to fetch API data", err);
    } finally {
      setLoading(false);
    }
  };

  const outcomeData = [
    { name: 'Accepted', value: outcomes.accepted, color: '#34d399' },
    { name: 'Rejected', value: outcomes.rejected, color: '#fb7185' },
    { name: 'Delayed', value: outcomes.delayed, color: '#fbbf24' }
  ];

  if (loading) return <div style={{padding: '50px', textAlign: 'center'}}>Loading Simulation Data...</div>;

  return (
    <div className="dashboard-container">
      <header className="dashboard-header">
        <h1>SFINT Simulator</h1>
        <p>Live Monitoring of Biological Specimen Logistics</p>
      </header>

      <div className="stats-grid">
        <div className="glass-panel stat-card">
          <div className="stat-card-header">
            <h3>Total Specimens</h3>
            <Activity className="icon" size={24} />
          </div>
          <p className="value">{stats.total_specimens.toLocaleString()}</p>
        </div>

        <div className="glass-panel stat-card">
          <div className="stat-card-header">
            <h3>Rejection Rate</h3>
            <AlertTriangle className="icon" size={24} style={{color: 'var(--danger-color)'}} />
          </div>
          <p className="value">{(stats.overall_rejection_rate * 100).toFixed(1)}%</p>
        </div>

        <div className="glass-panel stat-card">
          <div className="stat-card-header">
            <h3>Avg Transit Time</h3>
            <Clock className="icon" size={24} style={{color: 'var(--warning-color)'}} />
          </div>
          <p className="value">{stats.average_transit_time} hrs</p>
        </div>
      </div>

      <div className="chart-section">
        <div className="glass-panel">
          <h2 className="section-title">Outcome Distribution</h2>
          <div style={{ height: '300px' }}>
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={outcomeData}
                  cx="50%"
                  cy="50%"
                  innerRadius={80}
                  outerRadius={110}
                  paddingAngle={5}
                  dataKey="value"
                >
                  {outcomeData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} stroke="none" />
                  ))}
                </Pie>
                <Tooltip 
                  contentStyle={{ background: 'rgba(15, 23, 42, 0.9)', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '8px' }}
                  itemStyle={{ color: '#fff' }}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="glass-panel">
          <h2 className="section-title">Recent Events</h2>
          <div className="event-list">
            {recentEvents.map((evt, i) => (
              <div key={i} className="event-item">
                <div className="event-info">
                  <h4>Specimen {evt.specimen_id?.substring(0,8)}...</h4>
                  <p>Route {evt.route_id} • {new Date(evt.timestamp).toLocaleTimeString()}</p>
                </div>
                <span className={`status-badge ${evt.event_type}`}>
                  {evt.event_type}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
