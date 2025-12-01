"""
Auditd Parser Module

Analyzes auditd logs and configuration from SOS reports to identify
security-relevant events and concerning patterns.
"""

import re
from pathlib import Path
from typing import Dict, List, Optional
from collections import defaultdict


class AuditdParser:
    """Parser for auditd logs and configuration in SOS reports."""

    def __init__(self, sosreport_path: str):
        """
        Initialize the auditd parser.

        Args:
            sosreport_path: Path to the SOS report directory
        """
        self.sosreport_path = Path(sosreport_path)
        self.data = {
            'enabled': False,
            'configuration': {},
            'concerning_events': [],
            'failed_logins': [],
            'privilege_escalations': [],
            'file_access_denials': [],
            'policy_violations': [],
            'selinux_denials': [],
            'user_modifications': [],
            'summary': {
                'total_events': 0,
                'event_types': defaultdict(int),
                'concern_level': 'low'  # low, medium, high
            }
        }

    def parse(self) -> Dict:
        """
        Main parsing function for auditd information.

        Returns:
            Dictionary containing all parsed auditd information
        """
        self.check_auditd_status()
        self.parse_audit_config()
        self.parse_audit_logs()
        self.analyze_concerning_patterns()
        self.determine_concern_level()

        return self.data

    def _read_file(self, *path_components: str) -> Optional[str]:
        """
        Safely read a file from the SOS report.

        Args:
            path_components: Path components to join

        Returns:
            File contents as string, or None if file doesn't exist
        """
        filepath = self.sosreport_path.joinpath(*path_components)
        if filepath.exists() and filepath.is_file():
            try:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    return f.read()
            except Exception as e:
                print(f"Warning: Could not read {filepath}: {e}")
        return None

    def _find_file(self, pattern: str) -> Optional[Path]:
        """
        Find a file matching a glob pattern.

        Args:
            pattern: Glob pattern relative to sosreport_path

        Returns:
            First matching file path, or None if not found
        """
        matches = list(self.sosreport_path.glob(pattern))
        return matches[0] if matches else None

    def check_auditd_status(self):
        """Check if auditd is enabled and running."""
        # Check service status
        auditd_status = self._find_file('sos_commands/auditd/*')
        if auditd_status:
            self.data['enabled'] = True

        # Check auditctl status
        auditctl_status = self._find_file('sos_commands/auditd/auditctl*')
        if auditctl_status:
            try:
                with open(auditctl_status, 'r', encoding='utf-8', errors='ignore') as f:
                    self.data['auditctl_status'] = f.read()[:500]
            except Exception as e:
                print(f"Warning: Could not read {auditctl_status}: {e}")

    def parse_audit_config(self):
        """Parse audit configuration files."""
        # Parse /etc/audit/auditd.conf
        config_content = self._read_file('etc', 'audit', 'auditd.conf')
        if config_content:
            for line in config_content.split('\n'):
                line = line.strip()
                if not line or line.startswith('#'):
                    continue

                if '=' in line:
                    key, value = line.split('=', 1)
                    self.data['configuration'][key.strip()] = value.strip()

    def parse_audit_logs(self):
        """Parse audit logs for security-relevant events."""
        # Look for ausearch output files
        ausearch_files = list(self.sosreport_path.glob('sos_commands/auditd/ausearch*'))

        for ausearch_file in ausearch_files:
            try:
                with open(ausearch_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    self._analyze_audit_events(content, ausearch_file.name)
            except Exception as e:
                print(f"Warning: Could not read {ausearch_file}: {e}")

        # Also check audit.log if available
        audit_log = self._read_file('var', 'log', 'audit', 'audit.log')
        if audit_log:
            # Limit to last 1000 lines for performance
            lines = audit_log.split('\n')[-1000:]
            self._analyze_audit_events('\n'.join(lines), 'audit.log')

    def _analyze_audit_events(self, content: str, source: str):
        """Analyze audit events for concerning patterns."""
        for line in content.split('\n'):
            if not line.strip():
                continue

            self.data['summary']['total_events'] += 1

            # Parse failed login attempts
            if 'USER_LOGIN' in line or 'USER_AUTH' in line:
                if 'failed' in line.lower() or 'res=failed' in line:
                    event = {
                        'line': line,
                        'source': source,
                        'reason': 'Failed authentication attempt detected',
                        'severity': 'medium'
                    }
                    self.data['failed_logins'].append(event)
                    self.data['summary']['event_types']['failed_login'] += 1

            # Parse privilege escalations
            if 'USER_ROLE_CHANGE' in line or 'USER_CMD' in line:
                if 'sudo' in line.lower() or 'su' in line.lower():
                    # Check for failed privilege escalation
                    if 'res=failed' in line or 'denied' in line.lower():
                        event = {
                            'line': line,
                            'source': source,
                            'reason': 'Failed privilege escalation attempt - possible unauthorized access attempt',
                            'severity': 'high'
                        }
                        self.data['privilege_escalations'].append(event)
                        self.data['summary']['event_types']['privilege_escalation'] += 1

            # Parse file access denials
            if 'SYSCALL' in line and ('EACCES' in line or 'EPERM' in line):
                event = {
                    'line': line,
                    'source': source,
                    'reason': 'Permission denied on system call - possible unauthorized file access attempt',
                    'severity': 'medium'
                }
                self.data['file_access_denials'].append(event)
                self.data['summary']['event_types']['access_denial'] += 1

            # Parse SELinux denials
            if 'AVC' in line and 'denied' in line:
                event = {
                    'line': line,
                    'source': source,
                    'reason': 'SELinux Access Vector Cache denial - security policy violation',
                    'severity': 'medium'
                }
                self.data['selinux_denials'].append(event)
                self.data['summary']['event_types']['selinux_denial'] += 1

            # Parse user modifications
            if any(keyword in line for keyword in ['USER_MGMT', 'ADD_USER', 'DEL_USER', 'USER_CHAUTHTOK']):
                event = {
                    'line': line,
                    'source': source,
                    'reason': 'User account modification detected',
                    'severity': 'low'
                }
                self.data['user_modifications'].append(event)
                self.data['summary']['event_types']['user_modification'] += 1

            # Parse anomalous events
            if any(keyword in line for keyword in ['ANOMALY', 'ANOM_', 'INTEGRITY_']):
                event = {
                    'line': line,
                    'source': source,
                    'reason': 'System anomaly or integrity issue detected',
                    'severity': 'high'
                }
                self.data['concerning_events'].append(event)
                self.data['summary']['event_types']['anomaly'] += 1

    def analyze_concerning_patterns(self):
        """Analyze patterns to identify particularly concerning issues."""
        # Check for repeated failed logins from same source
        if len(self.data['failed_logins']) > 10:
            event = {
                'line': f"Multiple failed login attempts detected: {len(self.data['failed_logins'])} occurrences",
                'source': 'pattern_analysis',
                'reason': 'Possible brute-force authentication attack',
                'severity': 'high'
            }
            self.data['policy_violations'].append(event)

        # Check for privilege escalation failures
        if len(self.data['privilege_escalations']) > 0:
            event = {
                'line': f"Failed privilege escalation attempts: {len(self.data['privilege_escalations'])} occurrences",
                'source': 'pattern_analysis',
                'reason': 'Unauthorized attempts to gain elevated privileges',
                'severity': 'high'
            }
            self.data['policy_violations'].append(event)

        # Check for excessive SELinux denials
        if len(self.data['selinux_denials']) > 20:
            event = {
                'line': f"Excessive SELinux denials: {len(self.data['selinux_denials'])} occurrences",
                'source': 'pattern_analysis',
                'reason': 'Possible misconfiguration or policy violation pattern',
                'severity': 'medium'
            }
            self.data['policy_violations'].append(event)

    def determine_concern_level(self):
        """Determine overall concern level based on findings."""
        high_severity_count = (
            len(self.data['privilege_escalations']) +
            len(self.data['concerning_events']) +
            len([v for v in self.data['policy_violations'] if v.get('severity') == 'high'])
        )

        medium_severity_count = (
            len(self.data['failed_logins']) +
            len(self.data['file_access_denials']) +
            len(self.data['selinux_denials'])
        )

        if high_severity_count > 5:
            self.data['summary']['concern_level'] = 'high'
        elif high_severity_count > 0 or medium_severity_count > 20:
            self.data['summary']['concern_level'] = 'medium'
        else:
            self.data['summary']['concern_level'] = 'low'

        # Store counts for summary
        self.data['summary']['high_severity_events'] = high_severity_count
        self.data['summary']['medium_severity_events'] = medium_severity_count
