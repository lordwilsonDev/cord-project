"""Real-time web dashboard for monitoring CORD swarms."""

import asyncio
import json
from typing import Dict, List, Optional, Any
from datetime import datetime
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse


class DashboardHandler(BaseHTTPRequestHandler):
    """HTTP handler for the dashboard."""
    
    dashboard_instance = None
    
    def do_GET(self):
        """Handle GET requests."""
        parsed_path = urllib.parse.urlparse(self.path)
        
        if parsed_path.path == '/':
            self.serve_html()
        elif parsed_path.path == '/api/metrics':
            self.serve_metrics()
        elif parsed_path.path == '/api/swarms':
            self.serve_swarms()
        elif parsed_path.path == '/api/agents':
            self.serve_agents()
        else:
            self.send_error(404)
            
    def serve_html(self):
        """Serve the dashboard HTML."""
        html = self.get_dashboard_html()
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        self.wfile.write(html.encode())
        
    def serve_metrics(self):
        """Serve metrics as JSON."""
        if self.dashboard_instance and self.dashboard_instance.metrics_collector:
            data = self.dashboard_instance.metrics_collector.get_summary()
        else:
            data = {"error": "No metrics available"}
            
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
        
    def serve_swarms(self):
        """Serve swarm status as JSON."""
        if self.dashboard_instance:
            data = self.dashboard_instance.get_swarm_status()
        else:
            data = []
            
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
        
    def serve_agents(self):
        """Serve agent status as JSON."""
        if self.dashboard_instance:
            data = self.dashboard_instance.get_agent_status()
        else:
            data = []
            
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
        
    def get_dashboard_html(self) -> str:
        """Generate the dashboard HTML."""
        return """
<!DOCTYPE html>
<html>
<head>
    <title>CORD Dashboard</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #0a0e27;
            color: #e0e0e0;
            padding: 20px;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        }
        h1 { font-size: 2.5em; margin-bottom: 10px; }
        .subtitle { opacity: 0.9; font-size: 1.1em; }
        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .card {
            background: #1a1f3a;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.2);
            border: 1px solid #2a2f4a;
        }
        .card h2 {
            color: #667eea;
            margin-bottom: 15px;
            font-size: 1.3em;
        }
        .metric {
            display: flex;
            justify-content: space-between;
            padding: 10px 0;
            border-bottom: 1px solid #2a2f4a;
        }
        .metric:last-child { border-bottom: none; }
        .metric-label { color: #a0a0a0; }
        .metric-value {
            font-weight: bold;
            color: #4ade80;
            font-size: 1.1em;
        }
        .status-active { color: #4ade80; }
        .status-error { color: #f87171; }
        .status-idle { color: #fbbf24; }
        .agent-list, .swarm-list {
            max-height: 400px;
            overflow-y: auto;
        }
        .agent-item, .swarm-item {
            padding: 15px;
            margin: 10px 0;
            background: #0f1425;
            border-radius: 5px;
            border-left: 3px solid #667eea;
        }
        .refresh-indicator {
            position: fixed;
            top: 20px;
            right: 20px;
            background: #667eea;
            padding: 10px 20px;
            border-radius: 20px;
            font-size: 0.9em;
        }
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
        .loading { animation: pulse 2s infinite; }
    </style>
</head>
<body>
    <div class="refresh-indicator" id="refresh">● Live</div>
    
    <div class="header">
        <h1>🔮 CORD Dashboard</h1>
        <div class="subtitle">Coordination of Resilient Decentralized Intelligence</div>
    </div>
    
    <div class="grid">
        <div class="card">
            <h2>📊 System Metrics</h2>
            <div id="metrics">
                <div class="metric loading">
                    <span class="metric-label">Loading...</span>
                    <span class="metric-value">—</span>
                </div>
            </div>
        </div>
        
        <div class="card">
            <h2>🤖 Active Agents</h2>
            <div id="agents" class="agent-list">
                <div class="loading">Loading agents...</div>
            </div>
        </div>
        
        <div class="card">
            <h2>🌐 Running Swarms</h2>
            <div id="swarms" class="swarm-list">
                <div class="loading">Loading swarms...</div>
            </div>
        </div>
    </div>
    
    <script>
        async function fetchData(endpoint) {
            try {
                const response = await fetch(endpoint);
                return await response.json();
            } catch (error) {
                console.error('Fetch error:', error);
                return null;
            }
        }
        
        function formatNumber(num) {
            if (num >= 1000000) return (num / 1000000).toFixed(2) + 'M';
            if (num >= 1000) return (num / 1000).toFixed(2) + 'K';
            return num.toFixed(2);
        }
        
        function formatDuration(seconds) {
            if (seconds < 60) return seconds.toFixed(1) + 's';
            if (seconds < 3600) return (seconds / 60).toFixed(1) + 'm';
            return (seconds / 3600).toFixed(1) + 'h';
        }
        
        async function updateMetrics() {
            const data = await fetchData('/api/metrics');
            if (!data) return;
            
            const metricsHtml = `
                <div class="metric">
                    <span class="metric-label">Uptime</span>
                    <span class="metric-value">${formatDuration(data.uptime_seconds || 0)}</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Total Executions</span>
                    <span class="metric-value">${formatNumber(data.counters['cord_swarm_executions_total'] || 0)}</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Agent Calls</span>
                    <span class="metric-value">${formatNumber(data.counters['cord_agent_calls_total'] || 0)}</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Messages Sent</span>
                    <span class="metric-value">${formatNumber(data.counters['cord_messages_sent_total'] || 0)}</span>
                </div>
            `;
            document.getElementById('metrics').innerHTML = metricsHtml;
        }
        
        async function updateAgents() {
            const data = await fetchData('/api/agents');
            if (!data || data.length === 0) {
                document.getElementById('agents').innerHTML = '<div style="color: #a0a0a0;">No active agents</div>';
                return;
            }
            
            const agentsHtml = data.map(agent => `
                <div class="agent-item">
                    <div style="font-weight: bold; margin-bottom: 5px;">${agent.name}</div>
                    <div style="font-size: 0.9em; color: #a0a0a0;">
                        Status: <span class="status-${agent.status}">${agent.status}</span> |
                        Calls: ${agent.calls || 0}
                    </div>
                </div>
            `).join('');
            document.getElementById('agents').innerHTML = agentsHtml;
        }
        
        async function updateSwarms() {
            const data = await fetchData('/api/swarms');
            if (!data || data.length === 0) {
                document.getElementById('swarms').innerHTML = '<div style="color: #a0a0a0;">No running swarms</div>';
                return;
            }
            
            const swarmsHtml = data.map(swarm => `
                <div class="swarm-item">
                    <div style="font-weight: bold; margin-bottom: 5px;">${swarm.name}</div>
                    <div style="font-size: 0.9em; color: #a0a0a0;">
                        Status: <span class="status-${swarm.status}">${swarm.status}</span> |
                        Agents: ${swarm.agent_count || 0}
                    </div>
                </div>
            `).join('');
            document.getElementById('swarms').innerHTML = swarmsHtml;
        }
        
        async function updateAll() {
            const refresh = document.getElementById('refresh');
            refresh.style.opacity = '0.5';
            
            await Promise.all([
                updateMetrics(),
                updateAgents(),
                updateSwarms()
            ]);
            
            refresh.style.opacity = '1';
        }
        
        // Initial update
        updateAll();
        
        // Update every 2 seconds
        setInterval(updateAll, 2000);
    </script>
</body>
</html>
        """
    
    def log_message(self, format, *args):
        """Suppress default logging."""
        pass


class Dashboard:
    """Real-time monitoring dashboard for CORD swarms."""
    
    def __init__(self, port: int = 8080, metrics_collector=None):
        self.port = port
        self.metrics_collector = metrics_collector
        self.server: Optional[HTTPServer] = None
        self.server_thread: Optional[threading.Thread] = None
        self.swarms: Dict[str, Any] = {}
        self.agents: Dict[str, Any] = {}
        
        # Set the class variable so handlers can access this instance
        DashboardHandler.dashboard_instance = self
        
    def start(self):
        """Start the dashboard server."""
        self.server = HTTPServer(('localhost', self.port), DashboardHandler)
        self.server_thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.server_thread.start()
        print(f"\n🌐 CORD Dashboard running at http://localhost:{self.port}")
        print(f"   Open this URL in your browser to monitor swarms in real-time\n")
        
    def stop(self):
        """Stop the dashboard server."""
        if self.server:
            self.server.shutdown()
            self.server = None
            
    def register_swarm(self, name: str, status: str = "active", agent_count: int = 0):
        """Register a swarm with the dashboard."""
        self.swarms[name] = {
            "name": name,
            "status": status,
            "agent_count": agent_count,
            "started_at": datetime.now().isoformat()
        }
        
    def register_agent(self, name: str, status: str = "active", calls: int = 0):
        """Register an agent with the dashboard."""
        self.agents[name] = {
            "name": name,
            "status": status,
            "calls": calls,
            "last_seen": datetime.now().isoformat()
        }
        
    def update_swarm_status(self, name: str, status: str):
        """Update swarm status."""
        if name in self.swarms:
            self.swarms[name]["status"] = status
            
    def update_agent_status(self, name: str, status: str, calls: Optional[int] = None):
        """Update agent status."""
        if name in self.agents:
            self.agents[name]["status"] = status
            self.agents[name]["last_seen"] = datetime.now().isoformat()
            if calls is not None:
                self.agents[name]["calls"] = calls
                
    def get_swarm_status(self) -> List[Dict[str, Any]]:
        """Get status of all swarms."""
        return list(self.swarms.values())
        
    def get_agent_status(self) -> List[Dict[str, Any]]:
        """Get status of all agents."""
        return list(self.agents.values())
