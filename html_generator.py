"""
HTML Report Generator Module

Generates interactive HTML reports from parsed SOS report data.
Creates a navigable interface with sections for system info, storage, and more.
"""

from typing import Dict
from datetime import datetime
import base64
from pathlib import Path
import sys
import os

# Add utils to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'utils'))
from formatting import format_kb_human_readable, format_bytes_human_readable


class HTMLReportGenerator:
    """Generates HTML reports from parsed SOS report data."""

    def __init__(self, data: Dict, output_path: str):
        """
        Initialize the HTML report generator.

        Args:
            data: Parsed SOS report data
            output_path: Path where the HTML report will be saved
        """
        self.data = data
        self.output_path = output_path
        self.branding_image_data = self._load_branding_image()

    def generate(self):
        """Generate the complete HTML report."""
        html = self._generate_html()

        with open(self.output_path, 'w', encoding='utf-8') as f:
            f.write(html)

    def _load_branding_image(self) -> str:
        """Load and encode the branding image as base64."""
        # Try to find branding image relative to this script
        script_dir = Path(__file__).parent
        branding_path = script_dir / 'branding' / 'NewVaske.png'

        if branding_path.exists():
            try:
                with open(branding_path, 'rb') as f:
                    image_data = base64.b64encode(f.read()).decode('utf-8')
                    return f'data:image/png;base64,{image_data}'
            except Exception as e:
                print(f"Warning: Could not load branding image: {e}")

        return ''

    def _generate_html(self) -> str:
        """Generate the complete HTML document."""
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SOS Report Analysis</title>
    <style>
        {self._get_css()}
    </style>
</head>
<body>
    <div class="container">
        <nav class="sidebar">
            {self._generate_navigation()}
        </nav>
        <main class="content">
            {self._generate_header()}
            {self._generate_executive_summary()}
            {self._generate_recommendations_section()}
            <div class="section-divider">
                <h2>Detailed System Analysis</h2>
                <p>The following sections contain detailed technical information about the system configuration and state.</p>
            </div>
            {self._generate_system_section()}
            {self._generate_hardware_section()}
            {self._generate_storage_section()}
            {self._generate_network_section()}
            {self._generate_performance_section()}
            {self._generate_security_section()}
            {self._generate_auditd_section()}
            {self._generate_health_check_section()}
            {self._generate_logs_section()}
            {self._generate_packages_section()}
        </main>
    </div>
    <script>
        {self._get_javascript()}
    </script>
</body>
</html>"""

    def _get_css(self) -> str:
        """Generate CSS styles for the report."""
        return """
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            line-height: 1.6;
            color: #333;
            background: #f5f5f5;
        }

        .container {
            display: flex;
            min-height: 100vh;
        }

        .sidebar {
            width: 250px;
            background: #2c3e50;
            color: white;
            padding: 20px;
            position: sticky;
            top: 0;
            height: 100vh;
            overflow-y: auto;
            display: flex;
            flex-direction: column;
        }

        .sidebar h2 {
            margin-bottom: 20px;
            font-size: 1.2em;
            border-bottom: 2px solid #3498db;
            padding-bottom: 10px;
        }

        .sidebar ul {
            list-style: none;
            flex: 1;
        }

        .sidebar li {
            margin: 10px 0;
        }

        .sidebar a {
            color: #ecf0f1;
            text-decoration: none;
            display: block;
            padding: 8px 12px;
            border-radius: 4px;
            transition: background 0.3s;
        }

        .sidebar a:hover {
            background: #34495e;
        }

        .nav-branding {
            margin-top: 20px;
            padding-top: 20px;
            border-top: 1px solid #34495e;
            text-align: center;
        }

        .nav-logo {
            max-width: 150px;
            width: 100%;
            height: auto;
            opacity: 0.9;
            transition: opacity 0.3s;
        }

        .nav-logo:hover {
            opacity: 1;
        }

        .content {
            flex: 1;
            padding: 40px;
            max-width: 1200px;
        }

        .header {
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }

        .header h1 {
            color: #2c3e50;
            margin-bottom: 10px;
        }

        .header .metadata {
            color: #7f8c8d;
            font-size: 0.9em;
        }

        .section {
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }

        .section h2 {
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
            margin-bottom: 20px;
        }

        .section h3 {
            color: #34495e;
            margin-top: 25px;
            margin-bottom: 15px;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            margin: 15px 0;
        }

        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }

        th {
            background: #3498db;
            color: white;
            font-weight: 600;
        }

        tr:hover {
            background: #f8f9fa;
        }

        .badge {
            display: inline-block;
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 0.85em;
            font-weight: 600;
        }

        .badge-success {
            background: #27ae60;
            color: white;
        }

        .badge-warning {
            background: #f39c12;
            color: white;
        }

        .badge-danger {
            background: #e74c3c;
            color: white;
        }

        .badge-info {
            background: #3498db;
            color: white;
        }

        .info-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }

        .info-card {
            background: #f8f9fa;
            padding: 15px;
            border-radius: 6px;
            border-left: 4px solid #3498db;
        }

        .info-card label {
            display: block;
            color: #7f8c8d;
            font-size: 0.9em;
            margin-bottom: 5px;
        }

        .info-card value {
            display: block;
            color: #2c3e50;
            font-weight: 600;
            font-size: 1.1em;
        }

        code {
            background: #f4f4f4;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
        }

        .device-link {
            color: #3498db;
            text-decoration: none;
            font-weight: 500;
        }

        .device-link:hover {
            text-decoration: underline;
        }

        pre {
            background: #f4f4f4;
            padding: 15px;
            border-radius: 6px;
            overflow-x: auto;
            font-size: 0.9em;
        }

        .no-data {
            color: #7f8c8d;
            font-style: italic;
            padding: 20px;
            text-align: center;
        }

        .log-entry {
            margin: 10px 0;
            border-left: 3px solid #3498db;
            background: #f8f9fa;
            border-radius: 4px;
            overflow: hidden;
        }

        .log-entry.critical {
            border-left-color: #e74c3c;
        }

        .log-entry.error {
            border-left-color: #f39c12;
        }

        .log-entry.warning {
            border-left-color: #f1c40f;
        }

        .log-header {
            padding: 10px 15px;
            cursor: pointer;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .log-header:hover {
            background: #ecf0f1;
        }

        .log-line {
            font-family: 'Courier New', monospace;
            font-size: 0.85em;
            flex: 1;
            word-break: break-all;
        }

        .log-toggle {
            color: #3498db;
            font-size: 0.9em;
            margin-left: 10px;
        }

        .log-explanation {
            padding: 10px 15px;
            background: white;
            border-top: 1px solid #ddd;
            font-size: 0.9em;
            color: #555;
            display: none;
        }

        .log-explanation.show {
            display: block;
        }

        .concern-level {
            display: inline-block;
            padding: 6px 12px;
            border-radius: 6px;
            font-weight: 600;
            font-size: 1.1em;
        }

        .concern-high {
            background: #e74c3c;
            color: white;
        }

        .concern-medium {
            background: #f39c12;
            color: white;
        }

        .concern-low {
            background: #27ae60;
            color: white;
        }

        .health-status {
            display: flex;
            align-items: center;
            gap: 10px;
        }

        .health-reason {
            font-size: 0.85em;
            color: #7f8c8d;
            margin-top: 5px;
        }

        .section-divider {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 30px;
            border-radius: 8px;
            margin: 40px 0;
            text-align: center;
            color: white;
        }

        .section-divider h2 {
            color: white;
            border: none;
            margin: 0;
            font-size: 1.8em;
        }

        .section-divider p {
            margin: 10px 0 0 0;
            font-size: 1.1em;
            opacity: 0.9;
        }

        .health-score-container {
            text-align: center;
            margin: 30px 0;
        }

        .health-score-circle {
            width: 150px;
            height: 150px;
            border-radius: 50%;
            margin: 0 auto 20px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 3em;
            font-weight: bold;
            color: white;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }

        .health-score-excellent {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }

        .health-score-good {
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        }

        .health-score-fair {
            background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
        }

        .health-score-poor {
            background: linear-gradient(135deg, #ff6b6b 0%, #c92a2a 100%);
        }

        .health-summary-text {
            font-size: 1.1em;
            line-height: 1.8;
            color: #2c3e50;
            text-align: left;
            max-width: 900px;
            margin: 0 auto 30px;
            padding: 20px;
            background: #f8f9fa;
            border-left: 4px solid #3498db;
            border-radius: 4px;
        }

        .recommendation-card {
            background: white;
            border-left: 5px solid #3498db;
            padding: 20px;
            margin: 15px 0;
            border-radius: 4px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        }

        .recommendation-card.critical {
            border-left-color: #e74c3c;
            background: #fff5f5;
        }

        .recommendation-card.medium {
            border-left-color: #f39c12;
            background: #fffbf5;
        }

        .recommendation-card.info {
            border-left-color: #3498db;
            background: #f8f9fa;
        }

        .recommendation-header {
            display: flex;
            align-items: center;
            gap: 15px;
            margin-bottom: 12px;
        }

        .recommendation-priority {
            padding: 6px 14px;
            border-radius: 20px;
            font-weight: 600;
            font-size: 0.85em;
            text-transform: uppercase;
        }

        .priority-critical {
            background: #e74c3c;
            color: white;
        }

        .priority-medium {
            background: #f39c12;
            color: white;
        }

        .priority-info {
            background: #3498db;
            color: white;
        }

        .recommendation-category {
            font-weight: 600;
            color: #2c3e50;
            font-size: 0.9em;
        }

        .recommendation-issue {
            font-size: 1.05em;
            color: #2c3e50;
            margin-bottom: 10px;
            font-weight: 500;
        }

        .recommendation-remediation {
            background: #ecf0f1;
            padding: 12px;
            border-radius: 4px;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
            margin: 10px 0;
            color: #2c3e50;
        }

        .recommendation-impact {
            font-size: 0.9em;
            color: #7f8c8d;
            font-style: italic;
            margin-top: 8px;
        }

        .recommendation-summary {
            margin: 30px 0;
        }

        .recommendation-summary h3 {
            color: #2c3e50;
            margin-bottom: 15px;
        }

        .recommendation-list {
            list-style: none;
            padding: 0;
        }

        .recommendation-list li {
            padding: 10px 15px;
            margin: 8px 0;
            background: #f8f9fa;
            border-left: 4px solid #3498db;
            border-radius: 4px;
        }

        .recommendation-list li.critical {
            border-left-color: #e74c3c;
            background: #fff5f5;
        }

        .recommendation-list li.medium {
            border-left-color: #f39c12;
            background: #fffbf5;
        }
        """

    def _get_javascript(self) -> str:
        """Generate JavaScript for interactive features."""
        return """
        // Smooth scrolling for navigation links
        document.querySelectorAll('a[href^="#"]').forEach(anchor => {
            anchor.addEventListener('click', function (e) {
                e.preventDefault();
                const target = document.querySelector(this.getAttribute('href'));
                if (target) {
                    target.scrollIntoView({
                        behavior: 'smooth',
                        block: 'start'
                    });
                }
            });
        });

        // Highlight active navigation item
        window.addEventListener('scroll', function() {
            const sections = document.querySelectorAll('.section');
            const navLinks = document.querySelectorAll('.sidebar a');

            let current = '';
            sections.forEach(section => {
                const sectionTop = section.offsetTop;
                if (scrollY >= sectionTop - 100) {
                    current = section.getAttribute('id');
                }
            });

            navLinks.forEach(link => {
                link.style.background = '';
                if (link.getAttribute('href') === '#' + current) {
                    link.style.background = '#34495e';
                }
            });
        });

        // Toggle log entry explanations
        document.querySelectorAll('.log-header').forEach(header => {
            header.addEventListener('click', function() {
                const explanation = this.nextElementSibling;
                const toggle = this.querySelector('.log-toggle');

                if (explanation && explanation.classList.contains('log-explanation')) {
                    explanation.classList.toggle('show');
                    if (toggle) {
                        toggle.textContent = explanation.classList.contains('show') ? '▼' : '▶';
                    }
                }
            });
        });
        """

    def _generate_navigation(self) -> str:
        """Generate the navigation sidebar."""
        # Get system hostname for navigation header
        system_data = self.data.get('system', {})
        hostname_full = system_data.get('hostname', 'SYSTEM')

        # Extract short hostname (first part before first dot)
        hostname_short = hostname_full.split('.')[0].upper()

        nav_items = [
            ('summary', 'Executive Summary'),
            ('recommendations', 'Recommendations'),
            ('system', 'System Information'),
            ('hardware', 'Hardware Details'),
            ('storage', 'Storage Configuration'),
            ('network', 'Network Configuration'),
            ('performance', 'Performance Metrics'),
            ('security', 'Security Configuration'),
            ('auditd', 'Auditd Security'),
            ('health_check', 'Health Checks'),
            ('logs', 'Log Analysis'),
            ('packages', 'Package Information'),
        ]

        nav_html = f'<h2>{hostname_short}</h2><ul>'
        for item_id, item_name in nav_items:
            nav_html += f'<li><a href="#{item_id}">{item_name}</a></li>'
        nav_html += '</ul>'

        # Add branding logo at bottom of navigation
        if self.branding_image_data:
            nav_html += f'''
        <div class="nav-branding">
            <img src="{self.branding_image_data}" alt="Branding" class="nav-logo" />
        </div>
        '''

        return nav_html

    def _generate_header(self) -> str:
        """Generate the report header."""
        metadata = self.data.get('metadata', {})
        sosreport_path = metadata.get('sosreport_path', 'Unknown')
        analysis_date = metadata.get('analysis_date', datetime.now().isoformat())

        # Format the date nicely
        try:
            dt = datetime.fromisoformat(analysis_date)
            formatted_date = dt.strftime('%Y-%m-%d %H:%M:%S')
        except:
            formatted_date = analysis_date

        system_data = self.data.get('system', {})
        hostname = system_data.get('hostname', 'Unknown')

        return f"""
        <div class="header">
            <h1>SOS Report Analysis</h1>
            <div class="metadata">
                <p><strong>Hostname:</strong> {hostname}</p>
                <p><strong>Report Path:</strong> <code>{sosreport_path}</code></p>
                <p><strong>Analysis Date:</strong> {formatted_date}</p>
            </div>
        </div>
        """

    def _generate_executive_summary(self) -> str:
        """Generate executive summary section with health assessment and key recommendations."""
        system_data = self.data.get('system', {})
        storage_data = self.data.get('storage', {})

        # Get health summary and score
        health_summary = self.data.get('health_summary', 'No health assessment available')
        health_score = self.data.get('health_score', 50)

        # Determine health score class
        if health_score >= 90:
            score_class = 'excellent'
        elif health_score >= 75:
            score_class = 'good'
        elif health_score >= 60:
            score_class = 'fair'
        else:
            score_class = 'poor'

        # Get basic system info
        os_info = system_data.get('os_info', {})
        os_name = os_info.get('pretty_name', os_info.get('name', 'Unknown'))

        kernel = system_data.get('kernel', {})
        kernel_version = kernel.get('version', kernel.get('full', 'Unknown'))

        cpu = system_data.get('cpu', {})
        cpu_count = cpu.get('count', 'Unknown')

        memory = system_data.get('memory', {})
        mem_total = memory.get('memtotal', {})
        if mem_total and isinstance(mem_total, dict):
            mem_value = mem_total.get('value', 0)
            mem_unit = mem_total.get('unit', '').lower()
            # Convert to human-readable format
            if mem_unit == 'kb':
                mem_total_str = format_kb_human_readable(mem_value)
            else:
                mem_total_str = f"{mem_value} {mem_unit}"
        else:
            mem_total_str = 'Unknown'

        filesystems = storage_data.get('filesystems', [])
        fs_count = len(filesystems)

        # Get recommendations
        recommendations = self.data.get('recommendations', {})
        critical_recs = recommendations.get('critical', [])
        medium_recs = recommendations.get('medium', [])
        info_recs = recommendations.get('info', [])

        # Build recommendation summary list
        rec_summary_html = ''

        if critical_recs:
            rec_summary_html += '<h3>Critical Recommendations (Immediate Action Required)</h3><ul class="recommendation-list">'
            for rec in critical_recs[:10]:  # Show top 10
                category = rec.get('category', 'System')
                issue = rec.get('issue', '')
                rec_summary_html += f'<li class="critical"><strong>[{category}]</strong> {issue}</li>'
            if len(critical_recs) > 10:
                rec_summary_html += f'<li class="critical"><em>... and {len(critical_recs) - 10} more critical issues</em></li>'
            rec_summary_html += '</ul>'

        if medium_recs:
            rec_summary_html += '<h3>Medium Priority Recommendations</h3><ul class="recommendation-list">'
            for rec in medium_recs[:10]:  # Show top 10
                category = rec.get('category', 'System')
                issue = rec.get('issue', '')
                rec_summary_html += f'<li class="medium"><strong>[{category}]</strong> {issue}</li>'
            if len(medium_recs) > 10:
                rec_summary_html += f'<li class="medium"><em>... and {len(medium_recs) - 10} more medium priority issues</em></li>'
            rec_summary_html += '</ul>'

        if info_recs:
            info_count = len(info_recs)
            rec_summary_html += f'<h3>Informational Items</h3><p>{info_count} informational item(s) for review. See the Recommendations section for details.</p>'

        return f"""
        <section id="summary" class="section">
            <h2>Executive Summary</h2>

            <div class="health-score-container">
                <div class="health-score-circle health-score-{score_class}">
                    {health_score}
                </div>
                <h3>System Health Score</h3>
            </div>

            <div class="health-summary-text">
                {health_summary}
            </div>

            <div class="info-grid">
                <div class="info-card">
                    <label>Operating System</label>
                    <value>{os_name}</value>
                </div>
                <div class="info-card">
                    <label>Kernel Version</label>
                    <value>{kernel_version}</value>
                </div>
                <div class="info-card">
                    <label>CPU Cores</label>
                    <value>{cpu_count}</value>
                </div>
                <div class="info-card">
                    <label>Total Memory</label>
                    <value>{mem_total_str}</value>
                </div>
                <div class="info-card">
                    <label>Configured Filesystems</label>
                    <value>{fs_count}</value>
                </div>
            </div>

            <div class="recommendation-summary">
                {rec_summary_html}
            </div>
        </section>
        """

    def _generate_recommendations_section(self) -> str:
        """Generate detailed recommendations section."""
        recommendations = self.data.get('recommendations', {})
        critical_recs = recommendations.get('critical', [])
        medium_recs = recommendations.get('medium', [])
        info_recs = recommendations.get('info', [])

        html = '<section id="recommendations" class="section"><h2>Detailed Recommendations</h2>'

        if not critical_recs and not medium_recs and not info_recs:
            html += '<p class="no-data">No recommendations available. System analysis did not identify any issues.</p>'
        else:
            total_count = len(critical_recs) + len(medium_recs) + len(info_recs)
            html += f'<p>This section provides detailed remediation guidance for the {total_count} identified issue(s). Each recommendation includes the specific problem, remediation steps, and potential impact.</p>'

            # Critical Recommendations
            if critical_recs:
                html += f'<h3>Critical Priority ({len(critical_recs)} issue(s))</h3>'
                html += '<p style="color: #e74c3c; font-weight: 600;">These issues require immediate attention to prevent system failures, security breaches, or data loss.</p>'

                for rec in critical_recs:
                    category = rec.get('category', 'System')
                    issue = rec.get('issue', '')
                    remediation = rec.get('remediation', 'No remediation steps provided')
                    impact = rec.get('impact', '')

                    html += f'''
                    <div class="recommendation-card critical">
                        <div class="recommendation-header">
                            <span class="recommendation-priority priority-critical">CRITICAL</span>
                            <span class="recommendation-category">{category}</span>
                        </div>
                        <div class="recommendation-issue">{issue}</div>
                        <div class="recommendation-remediation">
                            <strong>Remediation:</strong><br>
                            {remediation}
                        </div>
                        {f'<div class="recommendation-impact"><strong>Impact:</strong> {impact}</div>' if impact else ''}
                    </div>
                    '''

            # Medium Priority Recommendations
            if medium_recs:
                html += f'<h3>Medium Priority ({len(medium_recs)} issue(s))</h3>'
                html += '<p style="color: #f39c12; font-weight: 600;">These issues should be addressed soon to maintain optimal system health and security.</p>'

                for rec in medium_recs:
                    category = rec.get('category', 'System')
                    issue = rec.get('issue', '')
                    remediation = rec.get('remediation', 'No remediation steps provided')
                    impact = rec.get('impact', '')

                    html += f'''
                    <div class="recommendation-card medium">
                        <div class="recommendation-header">
                            <span class="recommendation-priority priority-medium">MEDIUM</span>
                            <span class="recommendation-category">{category}</span>
                        </div>
                        <div class="recommendation-issue">{issue}</div>
                        <div class="recommendation-remediation">
                            <strong>Remediation:</strong><br>
                            {remediation}
                        </div>
                        {f'<div class="recommendation-impact"><strong>Impact:</strong> {impact}</div>' if impact else ''}
                    </div>
                    '''

            # Informational Recommendations
            if info_recs:
                html += f'<h3>Informational ({len(info_recs)} item(s))</h3>'
                html += '<p style="color: #3498db; font-weight: 600;">These items are provided for your information and may not require immediate action.</p>'

                for rec in info_recs:
                    category = rec.get('category', 'System')
                    issue = rec.get('issue', '')
                    remediation = rec.get('remediation', 'No action required')
                    impact = rec.get('impact', '')

                    html += f'''
                    <div class="recommendation-card info">
                        <div class="recommendation-header">
                            <span class="recommendation-priority priority-info">INFO</span>
                            <span class="recommendation-category">{category}</span>
                        </div>
                        <div class="recommendation-issue">{issue}</div>
                        <div class="recommendation-remediation">
                            <strong>Information:</strong><br>
                            {remediation}
                        </div>
                        {f'<div class="recommendation-impact"><strong>Context:</strong> {impact}</div>' if impact else ''}
                    </div>
                    '''

        html += '</section>'
        return html

    def _generate_system_section(self) -> str:
        """Generate system information section."""
        system_data = self.data.get('system', {})

        html = '<section id="system" class="section"><h2>System Information</h2>'

        # OS Information
        html += '<h3>Operating System</h3>'
        os_info = system_data.get('os_info', {})
        if os_info:
            html += '<table><tr><th>Property</th><th>Value</th></tr>'
            for key, value in os_info.items():
                html += f'<tr><td>{key.replace("_", " ").title()}</td><td>{value}</td></tr>'
            html += '</table>'
        else:
            html += '<p class="no-data">No OS information available</p>'

        # CPU Information
        html += '<h3>CPU</h3>'
        cpu = system_data.get('cpu', {})
        if cpu:
            html += '<table><tr><th>Property</th><th>Value</th></tr>'
            for key, value in cpu.items():
                html += f'<tr><td>{key.replace("_", " ").title()}</td><td>{value}</td></tr>'
            html += '</table>'
        else:
            html += '<p class="no-data">No CPU information available</p>'

        # Memory Information
        html += '<h3>Memory</h3>'
        memory = system_data.get('memory', {})
        if memory:
            html += '<table><tr><th>Property</th><th>Value</th></tr>'
            for key, value in memory.items():
                if isinstance(value, dict):
                    mem_value = value.get('value', 0)
                    mem_unit = value.get('unit', '').lower()
                    # Convert to human-readable format
                    if mem_unit == 'kb':
                        val_str = format_kb_human_readable(mem_value)
                    else:
                        val_str = f"{mem_value} {mem_unit}"
                else:
                    val_str = str(value)
                html += f'<tr><td>{key.replace("_", " ").title()}</td><td>{val_str}</td></tr>'
            html += '</table>'
        else:
            html += '<p class="no-data">No memory information available</p>'

        html += '</section>'
        return html

    def _generate_hardware_section(self) -> str:
        """Generate detailed hardware information section."""
        hardware_data = self.data.get('hardware', {})
        if not hardware_data or not hardware_data.get('system'):
            return ''

        html = '<section id="hardware" class="section"><h2>Hardware Details</h2>'

        # System Information
        system = hardware_data.get('system', {})
        if system.get('manufacturer') or system.get('product_name'):
            html += '<h3>System</h3>'
            html += '<div class="info-grid">'
            if system.get('manufacturer'):
                html += f'<div class="info-card"><label>Manufacturer</label><value>{system["manufacturer"]}</value></div>'
            if system.get('product_name'):
                html += f'<div class="info-card"><label>Product Name</label><value>{system["product_name"]}</value></div>'
            if system.get('serial_number'):
                html += f'<div class="info-card"><label>Serial Number</label><value>{system["serial_number"]}</value></div>'
            if system.get('uuid'):
                html += f'<div class="info-card"><label>UUID</label><value><code style="font-size: 0.8em;">{system["uuid"]}</code></value></div>'
            html += '</div>'

        # BIOS Information
        bios = hardware_data.get('bios', {})
        if bios.get('vendor') or bios.get('version'):
            html += '<h3>BIOS</h3>'
            html += '<div class="info-grid">'
            if bios.get('vendor'):
                html += f'<div class="info-card"><label>Vendor</label><value>{bios["vendor"]}</value></div>'
            if bios.get('version'):
                html += f'<div class="info-card"><label>Version</label><value>{bios["version"]}</value></div>'
            if bios.get('release_date'):
                html += f'<div class="info-card"><label>Release Date</label><value>{bios["release_date"]}</value></div>'
            html += '</div>'

        # Processor Information
        processors = hardware_data.get('processors', [])
        if processors:
            html += '<h3>Processors</h3>'
            html += '<table><tr><th>Socket</th><th>Model</th><th>Cores</th><th>Threads</th><th>Speed</th><th>Status</th></tr>'
            for proc in processors:
                socket = proc.get('socket', 'N/A')
                model = proc.get('model', 'N/A')
                cores = proc.get('cores', 'N/A')
                threads = proc.get('threads', 'N/A')
                speed = proc.get('current_speed', proc.get('max_speed', 'N/A'))
                status = proc.get('status', 'N/A')

                status_badge = '<span class="badge badge-success">OK</span>' if 'Populated' in status else '<span class="badge badge-info">' + status + '</span>'

                html += f'<tr><td>{socket}</td><td>{model}</td><td>{cores}</td><td>{threads}</td><td>{speed}</td><td>{status_badge}</td></tr>'
            html += '</table>'

        # Memory Information
        memory = hardware_data.get('memory', {})
        if memory.get('devices'):
            html += f'<h3>Memory ({memory.get("populated_slots", 0)} of {memory.get("total_slots", 0)} slots populated)</h3>'
            html += '<table><tr><th>Locator</th><th>Size</th><th>Type</th><th>Speed</th><th>Manufacturer</th></tr>'

            # Show only populated slots
            for mem in memory['devices']:
                if mem.get('size') and mem['size'] != 'No Module Installed':
                    locator = mem.get('locator', 'N/A')
                    size = mem.get('size', 'N/A')
                    mem_type = mem.get('type', 'N/A')
                    speed = mem.get('speed', 'N/A')
                    manufacturer = mem.get('manufacturer', 'N/A')

                    html += f'<tr><td>{locator}</td><td><strong>{size}</strong></td><td><span class="badge badge-info">{mem_type}</span></td><td>{speed}</td><td>{manufacturer}</td></tr>'
            html += '</table>'

        # Storage Controllers
        controllers = hardware_data.get('storage_controllers', [])
        if controllers:
            html += '<h3>Storage Controllers</h3>'
            html += '<table><tr><th>Description</th><th>Vendor</th><th>Product</th><th>Bus Info</th></tr>'
            for ctrl in controllers:
                description = ctrl.get('description', ctrl.get('type', 'N/A'))
                vendor = ctrl.get('vendor', 'N/A')
                product = ctrl.get('product', 'N/A')
                bus_info = ctrl.get('bus_info', 'N/A')

                html += f'<tr><td>{description}</td><td>{vendor}</td><td>{product}</td><td><code>{bus_info}</code></td></tr>'
            html += '</table>'

        html += '</section>'
        return html

    def _generate_storage_section(self) -> str:
        """Generate storage configuration section."""
        storage_data = self.data.get('storage', {})

        html = '<section id="storage" class="section"><h2>Storage Configuration</h2>'

        # Filesystems
        html += self._generate_filesystems_table(storage_data)

        # Disk Usage
        html += self._generate_disk_usage_table(storage_data)

        # LVM Configuration
        html += self._generate_lvm_section(storage_data)

        # ZFS Configuration
        html += self._generate_zfs_section(storage_data)

        # RAID Configuration
        html += self._generate_raid_subsection()

        # Block Devices
        html += self._generate_block_devices_table(storage_data)

        html += '</section>'
        return html

    def _generate_filesystems_table(self, storage_data: Dict) -> str:
        """Generate filesystems table."""
        filesystems = storage_data.get('filesystems', [])

        html = '<h3>Filesystems (fstab)</h3>'

        if filesystems:
            html += '''<table>
                <tr>
                    <th>Device</th>
                    <th>Mount Point</th>
                    <th>Type</th>
                    <th>Options</th>
                    <th>Status</th>
                </tr>'''

            for fs in filesystems:
                device = fs.get('device', 'N/A')
                mount_point = fs.get('mount_point', 'N/A')
                fs_type = fs.get('type', 'N/A')
                options = fs.get('options', 'N/A')
                is_mounted = fs.get('is_mounted', False)

                status_badge = '<span class="badge badge-success">Mounted</span>' if is_mounted else '<span class="badge badge-warning">Not Mounted</span>'

                html += f'''<tr>
                    <td><code>{device}</code></td>
                    <td><code>{mount_point}</code></td>
                    <td><span class="badge badge-info">{fs_type}</span></td>
                    <td>{options}</td>
                    <td>{status_badge}</td>
                </tr>'''

            html += '</table>'
        else:
            html += '<p class="no-data">No filesystem information available</p>'

        return html

    def _generate_disk_usage_table(self, storage_data: Dict) -> str:
        """Generate disk usage table."""
        disk_usage = storage_data.get('disk_usage', [])

        html = '<h3>Disk Usage</h3>'

        if disk_usage:
            html += '''<table>
                <tr>
                    <th>Filesystem</th>
                    <th>Size</th>
                    <th>Used</th>
                    <th>Available</th>
                    <th>Use %</th>
                    <th>Mount Point</th>
                </tr>'''

            for usage in disk_usage:
                filesystem = usage.get('filesystem', 'N/A')
                size = usage.get('size', 'N/A')
                used = usage.get('used', 'N/A')
                available = usage.get('available', 'N/A')
                use_percent = usage.get('use_percent', '0%')
                mount_point = usage.get('mount_point', 'N/A')

                # Color code usage percentage
                try:
                    usage_num = int(use_percent.rstrip('%'))
                    if usage_num >= 90:
                        percent_class = 'badge-danger'
                    elif usage_num >= 75:
                        percent_class = 'badge-warning'
                    else:
                        percent_class = 'badge-success'
                except:
                    percent_class = 'badge-info'

                html += f'''<tr>
                    <td><code>{filesystem}</code></td>
                    <td>{size}</td>
                    <td>{used}</td>
                    <td>{available}</td>
                    <td><span class="badge {percent_class}">{use_percent}</span></td>
                    <td><code>{mount_point}</code></td>
                </tr>'''

            html += '</table>'
        else:
            html += '<p class="no-data">No disk usage information available</p>'

        return html

    def _generate_lvm_section(self, storage_data: Dict) -> str:
        """Generate LVM configuration section."""
        lvm_data = storage_data.get('lvm', {})

        html = '<h3>LVM Configuration</h3>'

        # Physical Volumes
        pvs = lvm_data.get('physical_volumes', [])
        if pvs:
            html += '<h4>Physical Volumes</h4><table><tr><th>PV Name</th><th>VG Name</th><th>Size</th></tr>'
            for pv in pvs:
                pv_name = pv.get('pv_name', 'N/A')
                vg_name = pv.get('vg_name', 'N/A')
                size = pv.get('size', 'N/A')
                html += f'<tr><td><code>{pv_name}</code></td><td><span class="badge badge-info">{vg_name}</span></td><td>{size}</td></tr>'
            html += '</table>'

        # Volume Groups
        vgs = lvm_data.get('volume_groups', [])
        if vgs:
            html += '<h4>Volume Groups</h4><table><tr><th>VG Name</th></tr>'
            for vg in vgs:
                vg_name = vg.get('vg_name', 'N/A')
                html += f'<tr><td><code>{vg_name}</code></td></tr>'
            html += '</table>'

        # Logical Volumes
        lvs = lvm_data.get('logical_volumes', [])
        if lvs:
            html += '<h4>Logical Volumes</h4><table><tr><th>LV Name</th><th>VG Name</th><th>Size</th><th>Device Path</th><th>Physical Device</th></tr>'
            for lv in lvs:
                lv_name = lv.get('lv_name', 'N/A')
                vg_name = lv.get('vg_name', 'N/A')
                size = lv.get('size', 'N/A')
                device_paths = lv.get('device_paths', [])
                device_path = device_paths[0] if device_paths else 'N/A'
                devices = lv.get('devices', 'N/A')
                html += f'<tr><td><code>{lv_name}</code></td><td><span class="badge badge-info">{vg_name}</span></td><td>{size}</td><td><code>{device_path}</code></td><td><code>{devices}</code></td></tr>'
            html += '</table>'

        if not pvs and not vgs and not lvs:
            html += '<p class="no-data">No LVM configuration found</p>'

        return html

    def _generate_zfs_section(self, storage_data: Dict) -> str:
        """Generate ZFS configuration section."""
        zfs_data = storage_data.get('zfs', {})

        html = '<h3>ZFS Configuration</h3>'

        # ZFS Pools
        pools = zfs_data.get('pools', [])
        if pools:
            html += '<h4>ZFS Pools</h4>'
            for pool in pools:
                pool_name = pool.get('name', 'N/A')
                html += f'<h5>Pool: {pool_name}</h5>'
                raw_output = pool.get('raw_output', '')
                if raw_output:
                    html += f'<pre>{raw_output}</pre>'

        # ZFS Datasets
        datasets = zfs_data.get('datasets', [])
        if datasets:
            html += '<h4>ZFS Datasets</h4><table><tr><th>Dataset Name</th></tr>'
            for dataset in datasets:
                dataset_name = dataset.get('name', 'N/A')
                html += f'<tr><td><code>{dataset_name}</code></td></tr>'
            html += '</table>'

        if not pools and not datasets:
            html += '<p class="no-data">No ZFS configuration found</p>'

        return html

    def _generate_raid_subsection(self) -> str:
        """Generate RAID configuration subsection with health status."""
        raid_data = self.data.get('raid', {})
        if not raid_data:
            return ''

        html = '<h3>RAID Configuration</h3>'

        # Software RAID (mdadm)
        md_devices = raid_data.get('software_raid', {}).get('md_devices', [])
        if md_devices:
            html += '<h4>Software RAID (MD Devices)</h4>'
            html += '<table><tr><th>Device</th><th>Level</th><th>State</th><th>Health</th><th>Components</th></tr>'

            for md in md_devices:
                device = md.get('device', 'N/A')
                level = md.get('level', 'N/A')
                state = md.get('state', 'N/A')
                health = md.get('health', 'unknown')
                health_reason = md.get('health_reason', '')
                components = md.get('components', [])
                component_status = md.get('component_status', '')

                # Color-code health status
                if health == 'healthy':
                    health_badge = '<span class="badge badge-success">HEALTHY</span>'
                elif health == 'degraded':
                    health_badge = '<span class="badge badge-warning">DEGRADED</span>'
                elif health == 'failed':
                    health_badge = '<span class="badge badge-danger">FAILED</span>'
                elif health in ['rebuilding', 'resyncing']:
                    health_badge = f'<span class="badge badge-info">{health.upper()}</span>'
                else:
                    health_badge = f'<span class="badge badge-info">{health.upper()}</span>'

                # Build health status cell with reason
                health_cell = f'<div class="health-status">{health_badge}'
                if health_reason:
                    health_cell += f'</div><div class="health-reason">{self._escape_html(health_reason)}</div>'
                else:
                    health_cell += '</div>'

                # Format components
                components_str = ' '.join(components) if components else 'N/A'
                if component_status:
                    components_str += f' [{component_status}]'

                html += f'''<tr>
                    <td><code>{device}</code></td>
                    <td><span class="badge badge-info">{level}</span></td>
                    <td>{state}</td>
                    <td>{health_cell}</td>
                    <td><code style="font-size: 0.85em;">{components_str}</code></td>
                </tr>'''

            html += '</table>'

        # Hardware RAID Controllers
        controllers = raid_data.get('controllers', [])
        if controllers:
            html += '<h4>Hardware RAID Controllers</h4>'
            html += '<table><tr><th>Type</th><th>Model</th><th>Firmware</th></tr>'
            for ctrl in controllers:
                ctrl_type = ctrl.get('type', 'N/A')
                model = ctrl.get('model', 'N/A')
                firmware = ctrl.get('firmware', 'N/A')
                html += f'<tr><td><span class="badge badge-info">{ctrl_type}</span></td><td>{model}</td><td>{firmware}</td></tr>'
            html += '</table>'

        if not md_devices and not controllers:
            html += '<p class="no-data">No RAID configuration found</p>'

        return html

    def _generate_block_devices_table(self, storage_data: Dict) -> str:
        """Generate block devices table."""
        block_devices = storage_data.get('block_devices', [])

        html = '<h3>Block Devices</h3>'
        html += '<p style="font-size: 0.9em; color: #7f8c8d;">Device hierarchy showing the relationship between physical devices, partitions, and logical volumes.</p>'

        if block_devices:
            html += '<table><tr><th>Device</th><th>Type</th><th>Size</th><th>Mount Point</th></tr>'
            for device in block_devices:
                device_name = device.get('name', 'N/A')
                device_type = device.get('type', 'N/A')
                size = device.get('size', 'N/A')
                mountpoint = device.get('mountpoint', '')
                indent = device.get('indent_level', 0)

                # Add indentation to show hierarchy
                display_name = '&nbsp;' * (indent // 2) + device_name

                # Color code by type
                type_badge = f'<span class="badge badge-info">{device_type}</span>'
                if device_type == 'disk':
                    type_badge = f'<span class="badge badge-success">{device_type}</span>'
                elif device_type == 'lvm':
                    type_badge = f'<span class="badge badge-warning">{device_type}</span>'
                elif device_type == 'part':
                    type_badge = f'<span class="badge badge-info">{device_type}</span>'

                html += f'<tr><td><code>{display_name}</code></td><td>{type_badge}</td><td>{size}</td><td><code>{mountpoint}</code></td></tr>'
            html += '</table>'
        else:
            html += '<p class="no-data">No block device information available</p>'

        return html

    def _generate_network_section(self) -> str:
        """Generate network configuration section."""
        network_data = self.data.get('network', {})
        if not network_data or not network_data.get('interfaces'):
            return ''

        html = '<section id="network" class="section"><h2>Network Configuration</h2>'

        interfaces = network_data.get('interfaces', [])
        if interfaces:
            html += '<h3>Network Interfaces</h3><table><tr><th>Interface</th><th>State</th><th>IP Addresses</th><th>MAC Address</th></tr>'
            for iface in interfaces:
                state_class = 'badge-success' if iface.get('state') == 'UP' else 'badge-warning'
                html += f'''<tr>
                    <td><code>{iface.get('name', 'N/A')}</code></td>
                    <td><span class="badge {state_class}">{iface.get('state', 'N/A')}</span></td>
                    <td>{', '.join(iface.get('ip_addresses', [])) or 'N/A'}</td>
                    <td><code>{iface.get('mac_address', 'N/A')}</code></td>
                </tr>'''
            html += '</table>'

        html += '</section>'
        return html

    def _generate_performance_section(self) -> str:
        """Generate performance metrics section."""
        performance_data = self.data.get('performance', {})
        if not performance_data:
            return ''

        html = '<section id="performance" class="section"><h2>Performance Metrics</h2>'

        load_avg = performance_data.get('load_average', {})
        if load_avg:
            html += '<h3>Load Average</h3><div class="info-grid">'
            html += f'<div class="info-card"><label>1 minute</label><value>{load_avg.get("1min", "N/A")}</value></div>'
            html += f'<div class="info-card"><label>5 minutes</label><value>{load_avg.get("5min", "N/A")}</value></div>'
            html += f'<div class="info-card"><label>15 minutes</label><value>{load_avg.get("15min", "N/A")}</value></div>'
            if 'running_processes' in load_avg and 'total_processes' in load_avg:
                html += f'<div class="info-card"><label>Running/Total Processes</label><value>{load_avg["running_processes"]}/{load_avg["total_processes"]}</value></div>'
            html += '</div>'

        # Add vmstat data
        vmstat = performance_data.get('vmstat', {})
        if vmstat:
            html += '<h3>Virtual Memory Statistics (vmstat)</h3>'
            html += '<div class="info-grid">'
            if 'procs_running' in vmstat:
                html += f'<div class="info-card"><label>Processes Running</label><value>{vmstat["procs_running"]}</value></div>'
            if 'procs_blocked' in vmstat:
                html += f'<div class="info-card"><label>Processes Blocked</label><value>{vmstat["procs_blocked"]}</value></div>'
            if 'memory_free' in vmstat:
                mem_free_readable = format_kb_human_readable(vmstat["memory_free"])
                html += f'<div class="info-card"><label>Free Memory</label><value>{mem_free_readable}</value></div>'
            if 'memory_cache' in vmstat:
                mem_cache_readable = format_kb_human_readable(vmstat["memory_cache"])
                html += f'<div class="info-card"><label>Cache</label><value>{mem_cache_readable}</value></div>'
            if 'swap_si' in vmstat:
                html += f'<div class="info-card"><label>Swap In (KB/s)</label><value>{vmstat["swap_si"]}</value></div>'
            if 'swap_so' in vmstat:
                html += f'<div class="info-card"><label>Swap Out (KB/s)</label><value>{vmstat["swap_so"]}</value></div>'
            if 'cpu_us' in vmstat:
                html += f'<div class="info-card"><label>CPU User %</label><value>{vmstat["cpu_us"]}</value></div>'
            if 'cpu_sy' in vmstat:
                html += f'<div class="info-card"><label>CPU System %</label><value>{vmstat["cpu_sy"]}</value></div>'
            if 'cpu_id' in vmstat:
                html += f'<div class="info-card"><label>CPU Idle %</label><value>{vmstat["cpu_id"]}</value></div>'
            if 'cpu_wa' in vmstat:
                html += f'<div class="info-card"><label>CPU Wait %</label><value>{vmstat["cpu_wa"]}</value></div>'
            html += '</div>'

        # Add SAR data info
        sar_data = performance_data.get('sar_data', {})
        if sar_data.get('available'):
            html += '<h3>System Activity Reporter (SAR)</h3>'
            html += '<p>SAR data is available in this SOS report. The following SAR files were detected:</p>'
            html += '<ul>'
            for sar_file in sar_data.get('files', [])[:10]:
                html += f'<li><code>{sar_file}</code></li>'
            html += '</ul>'
            if len(sar_data.get('files', [])) > 10:
                html += f'<p><em>... and {len(sar_data.get("files", [])) - 10} more SAR files</em></p>'

        top_processes = performance_data.get('top_processes', [])
        if top_processes:
            html += '<h3>Top Processes</h3><table><tr><th>PID</th><th>User</th><th>CPU%</th><th>MEM%</th></tr>'
            for proc in top_processes[:10]:
                html += f'<tr><td>{proc.get("pid", "N/A")}</td><td>{proc.get("user", "N/A")}</td><td>{proc.get("cpu", "N/A")}</td><td>{proc.get("mem", "N/A")}</td></tr>'
            html += '</table>'

        html += '</section>'
        return html

    def _generate_security_section(self) -> str:
        """Generate security configuration section."""
        security_data = self.data.get('security', {})
        if not security_data:
            return ''

        html = '<section id="security" class="section"><h2>Security Configuration</h2>'

        selinux = security_data.get('selinux', {})
        if selinux:
            html += '<h3>SELinux</h3><div class="info-grid">'
            enabled_class = 'badge-success' if selinux.get('enabled') else 'badge-warning'
            html += f'<div class="info-card"><label>Status</label><value><span class="badge {enabled_class}">{"Enabled" if selinux.get("enabled") else "Disabled"}</span></value></div>'
            html += f'<div class="info-card"><label>Mode</label><value>{selinux.get("mode", "N/A")}</value></div>'
            html += '</div>'

        ssh = security_data.get('ssh', {})
        if ssh.get('issues'):
            html += '<h3>SSH Security Issues</h3><ul>'
            for issue in ssh['issues']:
                html += f'<li><span class="badge badge-warning">{issue}</span></li>'
            html += '</ul>'

        html += '</section>'
        return html

    def _generate_logs_section(self) -> str:
        """Generate log analysis section with explanations."""
        logs_data = self.data.get('logs', {})
        if not logs_data:
            return ''

        html = '<section id="logs" class="section"><h2>Log Analysis</h2>'

        summary = logs_data.get('summary', {})
        if summary:
            html += '<div class="info-grid">'
            html += f'<div class="info-card"><label>Critical Events</label><value><span class="badge badge-danger">{summary.get("total_critical", 0)}</span></value></div>'
            html += f'<div class="info-card"><label>Errors</label><value><span class="badge badge-warning">{summary.get("total_errors", 0)}</span></value></div>'
            html += f'<div class="info-card"><label>Warnings</label><value>{summary.get("total_warnings", 0)}</value></div>'
            html += '</div>'

        # Critical Events
        messages_critical = logs_data.get('messages', {}).get('critical', [])
        journal_critical = logs_data.get('journal', {}).get('critical', [])
        kernel_panics = logs_data.get('kernel', {}).get('panics', [])
        kernel_oom = logs_data.get('kernel', {}).get('oom_kills', [])

        all_critical = messages_critical + journal_critical + kernel_panics + kernel_oom
        if all_critical:
            html += '<h3>Critical Events</h3>'
            html += '<p style="font-size: 0.9em; color: #7f8c8d;">Similar entries are grouped together. Click on any group to expand and see individual entries.</p>'

            # Group similar entries
            grouped = self._group_log_entries(all_critical)

            for group in grouped[:15]:  # Show top 15 groups
                count = group['count']
                sample = group['sample_entry']

                if not sample:
                    continue

                line = sample.get('line', '')
                explanation = sample.get('explanation', '')
                source = sample.get('source', 'unknown')

                # Group header with count badge
                html += f'<div class="log-entry critical">'
                html += f'<div class="log-header">'
                html += f'<span class="log-line">'
                if count > 1:
                    html += f'<span class="badge badge-danger">{count}x</span> '
                html += f'{self._escape_html(line[:150])}'
                if len(line) > 150:
                    html += '...'
                html += '</span>'
                html += '<span class="log-toggle">▶</span>'
                html += '</div>'

                # Explanation section
                html += f'<div class="log-explanation">'
                if explanation:
                    html += f'<strong>Explanation:</strong> {self._escape_html(explanation)}<br>'
                html += f'<strong>Source:</strong> {source}<br>'
                html += f'<strong>Occurrences:</strong> {count}<br>'

                # Show first few individual entries if there are multiple
                if count > 1:
                    html += f'<br><strong>Sample entries:</strong><ul>'
                    for entry in group['entries'][:3]:
                        entry_line = entry.get('line', '')
                        html += f'<li><code style="font-size: 0.8em;">{self._escape_html(entry_line[:200])}</code></li>'
                    if count > 3:
                        html += f'<li><em>... and {count - 3} more similar entries</em></li>'
                    html += '</ul>'

                html += '</div>'
                html += '</div>'

            if len(grouped) > 15:
                html += f'<p style="color: #7f8c8d; font-style: italic;">... and {len(grouped) - 15} more event type(s)</p>'

        # Errors
        messages_errors = logs_data.get('messages', {}).get('errors', [])
        journal_errors = logs_data.get('journal', {}).get('errors', [])
        kernel_errors = logs_data.get('kernel', {}).get('errors', [])

        all_errors = messages_errors + journal_errors + kernel_errors
        if all_errors:
            html += '<h3>Errors</h3>'
            html += '<p style="font-size: 0.9em; color: #7f8c8d;">Similar entries are grouped together. Click on any group to expand.</p>'

            # Group similar entries
            grouped = self._group_log_entries(all_errors)

            for group in grouped[:20]:  # Show top 20 error groups
                count = group['count']
                sample = group['sample_entry']

                if not sample:
                    continue

                line = sample.get('line', '')
                explanation = sample.get('explanation', '')
                source = sample.get('source', 'unknown')

                html += f'<div class="log-entry error">'
                html += f'<div class="log-header">'
                html += f'<span class="log-line">'
                if count > 1:
                    html += f'<span class="badge badge-warning">{count}x</span> '
                html += f'{self._escape_html(line[:150])}'
                if len(line) > 150:
                    html += '...'
                html += '</span>'
                html += '<span class="log-toggle">▶</span>'
                html += '</div>'

                html += f'<div class="log-explanation">'
                if explanation:
                    html += f'<strong>Explanation:</strong> {self._escape_html(explanation)}<br>'
                html += f'<strong>Source:</strong> {source}<br>'
                html += f'<strong>Occurrences:</strong> {count}'

                if count > 1 and count <= 5:
                    html += f'<br><br><strong>All entries:</strong><ul>'
                    for entry in group['entries']:
                        entry_line = entry.get('line', '')
                        html += f'<li><code style="font-size: 0.8em;">{self._escape_html(entry_line[:200])}</code></li>'
                    html += '</ul>'

                html += '</div>'
                html += '</div>'

            if len(grouped) > 20:
                html += f'<p style="color: #7f8c8d; font-style: italic;">... and {len(grouped) - 20} more error type(s)</p>'

        # Warnings
        messages_warnings = logs_data.get('messages', {}).get('warnings', [])
        journal_warnings = logs_data.get('journal', {}).get('warnings', [])

        all_warnings = messages_warnings + journal_warnings
        if all_warnings:
            html += '<h3>Warnings</h3>'
            html += '<p style="font-size: 0.9em; color: #7f8c8d;">Similar entries are grouped together. Click on any group to expand.</p>'

            # Group similar entries
            grouped = self._group_log_entries(all_warnings)

            for group in grouped[:20]:  # Show top 20 warning groups
                count = group['count']
                sample = group['sample_entry']

                if not sample:
                    continue

                line = sample.get('line', '')
                explanation = sample.get('explanation', '')
                source = sample.get('source', 'unknown')

                html += f'<div class="log-entry warning">'
                html += f'<div class="log-header">'
                html += f'<span class="log-line">'
                if count > 1:
                    html += f'<span class="badge badge-info">{count}x</span> '
                html += f'{self._escape_html(line[:150])}'
                if len(line) > 150:
                    html += '...'
                html += '</span>'
                html += '<span class="log-toggle">▶</span>'
                html += '</div>'

                html += f'<div class="log-explanation">'
                if explanation:
                    html += f'<strong>Explanation:</strong> {self._escape_html(explanation)}<br>'
                html += f'<strong>Source:</strong> {source}<br>'
                html += f'<strong>Occurrences:</strong> {count}'
                html += '</div>'
                html += '</div>'

            if len(grouped) > 20:
                html += f'<p style="color: #7f8c8d; font-style: italic;">... and {len(grouped) - 20} more warning type(s)</p>'

        html += '</section>'
        return html

    def _escape_html(self, text: str) -> str:
        """Escape HTML special characters."""
        return (str(text)
                .replace('&', '&amp;')
                .replace('<', '&lt;')
                .replace('>', '&gt;')
                .replace('"', '&quot;')
                .replace("'", '&#39;'))

    def _group_log_entries(self, entries):
        """
        Group similar log entries together by their type/pattern.

        Args:
            entries: List of log entry dictionaries

        Returns:
            List of grouped entries with counts
        """
        from collections import defaultdict
        import re

        groups = defaultdict(list)

        for entry in entries:
            if isinstance(entry, dict):
                line = entry.get('line', '')
                explanation = entry.get('explanation', '')

                # Create a signature for grouping - remove timestamps, numbers, etc.
                signature = re.sub(r'\d{4}-\d{2}-\d{2}', 'DATE', line)
                signature = re.sub(r'\d{2}:\d{2}:\d{2}', 'TIME', signature)
                signature = re.sub(r'\b\d+\b', 'NUM', signature)
                signature = re.sub(r'0x[0-9a-fA-F]+', 'ADDR', signature)

                # Group by explanation (type of error) if available
                group_key = explanation if explanation else signature[:100]
                groups[group_key].append(entry)
            else:
                # Plain string entry
                groups['uncategorized'].append({'line': str(entry), 'explanation': ''})

        # Convert to list of grouped entries
        result = []
        for group_key, group_entries in groups.items():
            result.append({
                'type': group_key,
                'count': len(group_entries),
                'entries': group_entries,
                'sample_entry': group_entries[0] if group_entries else None
            })

        # Sort by count (most frequent first)
        result.sort(key=lambda x: x['count'], reverse=True)

        return result

    def _generate_auditd_section(self) -> str:
        """Generate auditd security analysis section."""
        auditd_data = self.data.get('auditd', {})
        if not auditd_data or not auditd_data.get('enabled'):
            return ''

        html = '<section id="auditd" class="section"><h2>Auditd Security Analysis</h2>'

        # Summary with concern level
        summary = auditd_data.get('summary', {})
        concern_level = summary.get('concern_level', 'low')

        concern_class = f'concern-{concern_level}'
        concern_text = concern_level.upper()

        html += '<div class="info-grid">'
        html += f'<div class="info-card"><label>Overall Concern Level</label><value><span class="concern-level {concern_class}">{concern_text}</span></value></div>'
        html += f'<div class="info-card"><label>Total Events Analyzed</label><value>{summary.get("total_events", 0)}</value></div>'
        html += f'<div class="info-card"><label>High Severity Events</label><value><span class="badge badge-danger">{summary.get("high_severity_events", 0)}</span></value></div>'
        html += f'<div class="info-card"><label>Medium Severity Events</label><value><span class="badge badge-warning">{summary.get("medium_severity_events", 0)}</span></value></div>'
        html += '</div>'

        # Policy Violations
        policy_violations = auditd_data.get('policy_violations', [])
        if policy_violations:
            html += '<h3>Policy Violations &amp; Patterns</h3>'
            for violation in policy_violations:
                severity = violation.get('severity', 'medium')
                severity_class = 'badge-danger' if severity == 'high' else 'badge-warning'
                html += f'<div class="log-entry {severity}">'
                html += f'<div class="log-header">'
                html += f'<span class="log-line"><span class="badge {severity_class}">{severity.upper()}</span> {self._escape_html(violation.get("line", ""))}</span>'
                html += '<span class="log-toggle">▶</span>'
                html += '</div>'
                html += f'<div class="log-explanation">'
                html += f'<strong>Explanation:</strong> {self._escape_html(violation.get("reason", ""))}<br>'
                html += f'<strong>Source:</strong> {violation.get("source", "unknown")}'
                html += '</div>'
                html += '</div>'

        # Failed Privilege Escalations
        privilege_escalations = auditd_data.get('privilege_escalations', [])
        if privilege_escalations:
            html += f'<h3>Failed Privilege Escalations ({len(privilege_escalations)})</h3>'
            html += '<p style="font-size: 0.9em; color: #7f8c8d;">Unauthorized attempts to gain elevated privileges - Click to view details</p>'
            for event in privilege_escalations[:10]:
                html += f'<div class="log-entry error">'
                html += f'<div class="log-header">'
                html += f'<span class="log-line">{self._escape_html(event.get("line", ""))}</span>'
                html += '<span class="log-toggle">▶</span>'
                html += '</div>'
                html += f'<div class="log-explanation">'
                html += f'<strong>Explanation:</strong> {self._escape_html(event.get("reason", ""))}<br>'
                html += f'<strong>Severity:</strong> <span class="badge badge-danger">{event.get("severity", "high").upper()}</span><br>'
                html += f'<strong>Source:</strong> {event.get("source", "unknown")}'
                html += '</div>'
                html += '</div>'

        # Failed Logins
        failed_logins = auditd_data.get('failed_logins', [])
        if failed_logins:
            html += f'<h3>Failed Authentication Attempts ({len(failed_logins)})</h3>'
            html += '<p style="font-size: 0.9em; color: #7f8c8d;">Click to view details</p>'
            for event in failed_logins[:15]:
                html += f'<div class="log-entry warning">'
                html += f'<div class="log-header">'
                html += f'<span class="log-line">{self._escape_html(event.get("line", ""))}</span>'
                html += '<span class="log-toggle">▶</span>'
                html += '</div>'
                html += f'<div class="log-explanation">'
                html += f'<strong>Explanation:</strong> {self._escape_html(event.get("reason", ""))}<br>'
                html += f'<strong>Source:</strong> {event.get("source", "unknown")}'
                html += '</div>'
                html += '</div>'

        # SELinux Denials
        selinux_denials = auditd_data.get('selinux_denials', [])
        if selinux_denials:
            html += f'<h3>SELinux Access Denials ({len(selinux_denials)})</h3>'
            html += '<p style="font-size: 0.9em; color: #7f8c8d;">Click to view details</p>'
            for event in selinux_denials[:15]:
                html += f'<div class="log-entry warning">'
                html += f'<div class="log-header">'
                html += f'<span class="log-line">{self._escape_html(event.get("line", ""))}</span>'
                html += '<span class="log-toggle">▶</span>'
                html += '</div>'
                html += f'<div class="log-explanation">'
                html += f'<strong>Explanation:</strong> {self._escape_html(event.get("reason", ""))}<br>'
                html += f'<strong>Source:</strong> {event.get("source", "unknown")}'
                html += '</div>'
                html += '</div>'

        # Configuration
        config = auditd_data.get('configuration', {})
        if config:
            html += '<h3>Auditd Configuration</h3>'
            html += '<table><tr><th>Setting</th><th>Value</th></tr>'
            for key, value in list(config.items())[:10]:
                html += f'<tr><td><code>{key}</code></td><td>{value}</td></tr>'
            html += '</table>'

        html += '</section>'
        return html

    def _generate_health_check_section(self) -> str:
        """Generate health check section (printing, firewall, GRUB, samba)."""
        health_data = self.data.get('health_check', {})
        if not health_data:
            return ''

        html = '<section id="health_check" class="section"><h2>System Health Checks</h2>'

        # Printing Configuration
        printing = health_data.get('printing', {})
        if printing.get('enabled') or printing.get('printers'):
            html += '<h3>Printing (CUPS)</h3>'
            html += '<div class="info-grid">'
            status_class = 'badge-success' if printing.get('status') == 'active' else 'badge-warning'
            html += f'<div class="info-card"><label>Status</label><value><span class="badge {status_class}">{printing.get("status", "unknown").upper()}</span></value></div>'
            html += f'<div class="info-card"><label>Printers Configured</label><value>{len(printing.get("printers", []))}</value></div>'
            html += '</div>'

            # List printers
            printers = printing.get('printers', [])
            if printers:
                html += '<h4>Configured Printers</h4>'
                html += '<table><tr><th>Printer Name</th><th>Device</th></tr>'
                for printer in printers:
                    html += f'<tr><td><code>{printer.get("name", "N/A")}</code></td><td>{printer.get("device", "N/A")}</td></tr>'
                html += '</table>'

            # Issues
            issues = printing.get('issues', [])
            if issues:
                html += '<h4>Issues</h4>'
                for issue in issues:
                    severity = issue.get('severity', 'info')
                    severity_class = 'badge-danger' if severity == 'high' else ('badge-warning' if severity == 'medium' else 'badge-info')
                    html += f'<div class="log-entry {severity}">'
                    html += f'<div class="log-header">'
                    html += f'<span class="log-line"><span class="badge {severity_class}">{severity.upper()}</span> {self._escape_html(issue.get("message", ""))}</span>'
                    html += '<span class="log-toggle">▶</span>'
                    html += '</div>'
                    html += f'<div class="log-explanation">{self._escape_html(issue.get("details", ""))}</div>'
                    html += '</div>'

        # Firewall Configuration
        firewall = health_data.get('firewall', {})
        html += '<h3>Firewall</h3>'
        html += '<div class="info-grid">'

        if firewall.get('enabled'):
            html += f'<div class="info-card"><label>Type</label><value><span class="badge badge-info">{firewall.get("type", "unknown").upper()}</span></value></div>'
            html += f'<div class="info-card"><label>Status</label><value><span class="badge badge-success">ENABLED</span></value></div>'

            zones = firewall.get('zones', [])
            if zones:
                html += f'<div class="info-card"><label>Active Zones</label><value>{len([z for z in zones if z.get("active")])}</value></div>'
        else:
            html += '<div class="info-card"><label>Status</label><value><span class="badge badge-danger">NO FIREWALL</span></value></div>'

        html += '</div>'

        # Firewall zones
        zones = firewall.get('zones', [])
        if zones:
            html += '<h4>Firewall Zones</h4>'
            html += '<table><tr><th>Zone</th><th>Status</th><th>Services</th><th>Ports</th></tr>'
            for zone in zones:
                zone_name = zone.get('name', 'N/A')
                status_badges = []
                if zone.get('active'):
                    status_badges.append('<span class="badge badge-success">Active</span>')
                if zone.get('default'):
                    status_badges.append('<span class="badge badge-info">Default</span>')
                status = ' '.join(status_badges) if status_badges else 'Inactive'

                services = ', '.join(zone.get('services', [])) or 'None'
                ports = ', '.join(zone.get('ports', [])) or 'None'

                html += f'<tr><td><strong>{zone_name}</strong></td><td>{status}</td><td>{services}</td><td>{ports}</td></tr>'
            html += '</table>'

        # Firewall issues
        firewall_issues = firewall.get('issues', [])
        if firewall_issues:
            html += '<h4>Firewall Issues</h4>'
            for issue in firewall_issues:
                severity = issue.get('severity', 'info')
                severity_class = 'badge-danger' if severity == 'high' else ('badge-warning' if severity == 'medium' else 'badge-info')
                html += f'<div class="log-entry {severity}">'
                html += f'<div class="log-header">'
                html += f'<span class="log-line"><span class="badge {severity_class}">{severity.upper()}</span> {self._escape_html(issue.get("message", ""))}</span>'
                html += '<span class="log-toggle">▶</span>'
                html += '</div>'
                html += f'<div class="log-explanation">{self._escape_html(issue.get("details", ""))}</div>'
                html += '</div>'

        # GRUB Configuration
        grub = health_data.get('grub', {})
        if grub.get('configuration'):
            html += '<h3>GRUB Bootloader</h3>'

            config = grub.get('configuration', {})
            if config:
                html += '<h4>Configuration</h4>'
                html += '<table><tr><th>Setting</th><th>Value</th></tr>'
                for key, value in list(config.items())[:10]:
                    # Truncate very long values
                    if len(value) > 100:
                        value = value[:100] + '...'
                    html += f'<tr><td><code>{key}</code></td><td>{self._escape_html(value)}</td></tr>'
                html += '</table>'

            # Kernel parameters
            params = grub.get('kernel_parameters', [])
            if params:
                html += f'<h4>Kernel Parameters ({len(params)})</h4>'
                html += '<p style="font-size: 0.9em;"><code>' + ' '.join(params) + '</code></p>'

            # Warnings and issues
            warnings = grub.get('warnings', [])
            issues = grub.get('issues', [])
            all_grub_items = issues + warnings

            if all_grub_items:
                html += '<h4>Configuration Warnings &amp; Issues</h4>'
                for item in all_grub_items:
                    severity = item.get('severity', 'info')
                    severity_class = 'badge-danger' if severity == 'high' else ('badge-warning' if severity == 'medium' else 'badge-info')
                    html += f'<div class="log-entry {severity}">'
                    html += f'<div class="log-header">'
                    html += f'<span class="log-line"><span class="badge {severity_class}">{severity.upper()}</span> {self._escape_html(item.get("message", ""))}</span>'
                    html += '<span class="log-toggle">▶</span>'
                    html += '</div>'
                    html += f'<div class="log-explanation">{self._escape_html(item.get("details", ""))}</div>'
                    html += '</div>'

        # Samba Configuration
        samba = health_data.get('samba', {})
        if samba.get('enabled'):
            html += '<h3>Samba / SMB</h3>'
            html += '<div class="info-grid">'
            html += f'<div class="info-card"><label>Status</label><value><span class="badge badge-success">ENABLED</span></value></div>'
            html += f'<div class="info-card"><label>Role</label><value>{samba.get("role", "unknown")}</value></div>'
            html += f'<div class="info-card"><label>Shares</label><value>{len(samba.get("shares", []))}</value></div>'
            html += '</div>'

            # List shares
            shares = samba.get('shares', [])
            if shares:
                html += '<h4>Configured Shares</h4>'
                html += '<table><tr><th>Share Name</th><th>Path</th><th>Access</th><th>Valid Users</th></tr>'
                for share in shares:
                    share_name = share.get('name', 'N/A')
                    path = share.get('path', 'N/A')
                    read_only = share.get('read_only', True)
                    access = '<span class="badge badge-warning">Read-Only</span>' if read_only else '<span class="badge badge-success">Read-Write</span>'
                    users = ', '.join(share.get('valid_users', [])) or 'All'

                    html += f'<tr><td><strong>{share_name}</strong></td><td><code>{path}</code></td><td>{access}</td><td>{users}</td></tr>'

                    # Show share-specific issues
                    share_issues = share.get('issues', [])
                    if share_issues:
                        html += '<tr><td colspan="4">'
                        for issue in share_issues:
                            severity_class = 'badge-warning'
                            html += f'<span class="badge {severity_class}">{issue.get("severity", "info").upper()}</span> {self._escape_html(issue.get("message", ""))}: {self._escape_html(issue.get("details", ""))}<br>'
                        html += '</td></tr>'

                html += '</table>'

            # Samba warnings and issues
            samba_warnings = samba.get('warnings', [])
            samba_issues = samba.get('issues', [])
            all_samba_items = samba_issues + samba_warnings

            if all_samba_items:
                html += '<h4>Configuration Warnings &amp; Issues</h4>'
                for item in all_samba_items:
                    severity = item.get('severity', 'info')
                    severity_class = 'badge-danger' if severity == 'high' else ('badge-warning' if severity == 'medium' else 'badge-info')
                    html += f'<div class="log-entry {severity}">'
                    html += f'<div class="log-header">'
                    html += f'<span class="log-line"><span class="badge {severity_class}">{severity.upper()}</span> {self._escape_html(item.get("message", ""))}</span>'
                    html += '<span class="log-toggle">▶</span>'
                    html += '</div>'
                    html += f'<div class="log-explanation">{self._escape_html(item.get("details", ""))}</div>'
                    html += '</div>'

        html += '</section>'
        return html

    def _generate_packages_section(self) -> str:
        """Generate package information section."""
        packages_data = self.data.get('packages', {})
        if not packages_data:
            return ''

        html = '<section id="packages" class="section"><h2>Package Information</h2>'

        html += f'<p>Total packages installed: <strong>{packages_data.get("total_packages", "N/A")}</strong></p>'

        kernel_packages = packages_data.get('kernel_packages', [])
        if kernel_packages:
            html += '<h3>Kernel Packages</h3><table><tr><th>Package</th><th>Status</th></tr>'
            for pkg in kernel_packages[:5]:
                status_badge = '<span class="badge badge-success">Running</span>' if pkg.get('running') else '<span class="badge badge-info">Installed</span>'
                html += f'<tr><td><code>{pkg.get("package", "N/A")}</code></td><td>{status_badge}</td></tr>'
            html += '</table>'

        html += '</section>'
        return html
