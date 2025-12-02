"""
Remediation Recommendation Engine

Analyzes SOS report data and generates prioritized remediation recommendations.
Provides automated fix suggestions for detected issues.
"""

from typing import Dict, List, Tuple


class RecommendationEngine:
    """Generates remediation recommendations from parsed SOS report data."""

    def __init__(self, data: Dict):
        """
        Initialize the recommendation engine.

        Args:
            data: Parsed SOS report data
        """
        self.data = data
        self.recommendations = {
            'critical': [],
            'medium': [],
            'info': []
        }

    def generate_recommendations(self) -> Dict[str, List[Dict]]:
        """
        Generate all recommendations by analyzing the data.

        Returns:
            Dictionary with critical, medium, and info recommendations
        """
        # Analyze different aspects of the system
        self._analyze_health_checks()
        self._analyze_security()
        self._analyze_auditd()
        self._analyze_raid()
        self._analyze_logs()
        self._analyze_storage()
        self._analyze_network()
        self._analyze_performance()

        return self.recommendations

    def _add_recommendation(self, priority: str, category: str, issue: str,
                          remediation: str, impact: str = None):
        """Add a recommendation to the appropriate priority list."""
        rec = {
            'category': category,
            'issue': issue,
            'remediation': remediation,
            'impact': impact
        }
        self.recommendations[priority].append(rec)

    def _analyze_health_checks(self):
        """Analyze health check data for issues."""
        health_data = self.data.get('health_check', {})

        # Firewall issues
        firewall = health_data.get('firewall', {})
        if not firewall.get('enabled', False):
            self._add_recommendation(
                'critical',
                'Firewall',
                'No active firewall detected',
                'Enable and configure firewalld: systemctl enable --now firewalld; firewall-cmd --set-default-zone=public',
                'System is vulnerable to network attacks without firewall protection'
            )
        else:
            for issue in firewall.get('issues', []):
                severity = issue.get('severity', 'info')
                if severity == 'high':
                    priority = 'critical'
                elif severity == 'medium':
                    priority = 'medium'
                else:
                    priority = 'info'

                self._add_recommendation(
                    priority,
                    'Firewall',
                    issue.get('message', 'Firewall configuration issue'),
                    'Review firewall configuration and adjust rules to secure the system',
                    'Improper firewall configuration may expose services unnecessarily'
                )

        # GRUB issues
        grub = health_data.get('grub', {})
        for issue in grub.get('issues', []):
            severity = issue.get('severity', 'info')
            message = issue.get('message', '')

            if severity == 'high':
                priority = 'critical'
                if 'selinux' in message.lower():
                    remediation = 'Remove selinux=0 from kernel parameters in /etc/default/grub and run grub2-mkconfig'
                else:
                    remediation = 'Review /etc/default/grub and correct the configuration, then run grub2-mkconfig'
            elif severity == 'medium':
                priority = 'medium'
                if 'recovery' in message.lower():
                    remediation = 'Set GRUB_DISABLE_RECOVERY=false in /etc/default/grub and run grub2-mkconfig'
                else:
                    remediation = 'Review GRUB configuration for optimization opportunities'
            else:
                priority = 'info'
                remediation = f'Review kernel parameter: {message}'

            self._add_recommendation(
                priority,
                'Bootloader',
                message,
                remediation,
                'Boot configuration affects system security and recovery options'
            )

        # Samba issues
        samba = health_data.get('samba', {})
        for issue in samba.get('issues', []):
            severity = issue.get('severity', 'info')
            message = issue.get('message', '')

            if severity == 'high' or severity == 'medium':
                priority = 'medium'
                if 'weak crypto' in message.lower() or 'ntlm' in message.lower():
                    remediation = 'Disable NTLM authentication in /etc/samba/smb.conf: ntlm auth = no; then restart smbd'
                elif 'password server' in message.lower():
                    remediation = 'Remove "password server" parameter from /etc/samba/smb.conf when using security=ads'
                elif 'guest' in message.lower():
                    remediation = 'Disable guest access in share configurations: guest ok = no'
                else:
                    remediation = 'Review and correct Samba configuration in /etc/samba/smb.conf'
            else:
                priority = 'info'
                remediation = 'Review Samba configuration for potential improvements'

            self._add_recommendation(
                priority,
                'File Sharing',
                message,
                remediation,
                'Weak Samba configuration can expose file shares to security risks'
            )

        # Printing issues
        printing = health_data.get('printing', {})
        for issue in printing.get('issues', []):
            severity = issue.get('severity', 'info')
            message = issue.get('message', '')

            if severity == 'medium':
                self._add_recommendation(
                    'medium',
                    'Printing',
                    message,
                    'Configure CUPS to listen only on localhost in /etc/cups/cupsd.conf: Listen localhost:631',
                    'Exposed print services may allow unauthorized print job submission'
                )

    def _analyze_security(self):
        """Analyze security configuration."""
        security_data = self.data.get('security', {})

        # SELinux
        selinux = security_data.get('selinux', {})
        if selinux:
            status = selinux.get('status', '').lower()
            mode = selinux.get('mode', '').lower()

            if status == 'disabled':
                self._add_recommendation(
                    'critical',
                    'SELinux',
                    'SELinux is disabled',
                    'Enable SELinux: edit /etc/selinux/config, set SELINUX=enforcing, then reboot',
                    'SELinux provides mandatory access control; disabling it significantly reduces system security'
                )
            elif mode == 'permissive':
                self._add_recommendation(
                    'medium',
                    'SELinux',
                    'SELinux is in permissive mode',
                    'Set SELinux to enforcing mode: setenforce 1; edit /etc/selinux/config to make permanent',
                    'Permissive mode logs violations but does not enforce policy'
                )

        # SSH Security
        ssh_issues = security_data.get('ssh_issues', [])
        for issue in ssh_issues:
            self._add_recommendation(
                'medium',
                'SSH',
                issue,
                'Review and harden SSH configuration in /etc/ssh/sshd_config, then restart sshd',
                'Weak SSH configuration can allow unauthorized access'
            )

    def _analyze_auditd(self):
        """Analyze auditd security events."""
        auditd_data = self.data.get('auditd', {})
        events = auditd_data.get('security_events', [])

        for event in events:
            concern = event.get('concern_level', 'low')
            event_type = event.get('type', 'Unknown')
            count = event.get('count', 0)

            if concern == 'high' and count > 0:
                if 'failed login' in event_type.lower() or 'authentication' in event_type.lower():
                    self._add_recommendation(
                        'critical',
                        'Security Events',
                        f'{count} failed authentication attempts detected',
                        'Investigate failed login sources; consider implementing fail2ban or PAM rate limiting',
                        'High volume of failed logins may indicate brute-force attack'
                    )
                elif 'privilege' in event_type.lower():
                    self._add_recommendation(
                        'critical',
                        'Security Events',
                        f'{count} unauthorized privilege escalation attempts',
                        'Review sudo logs and user permissions; investigate unauthorized escalation attempts',
                        'Unauthorized privilege escalation attempts indicate potential security breach'
                    )
            elif concern == 'medium' and count > 10:
                self._add_recommendation(
                    'medium',
                    'Security Events',
                    f'{count} {event_type} events detected',
                    'Review audit logs for patterns and investigate source of events',
                    'Elevated security events may indicate configuration issues or attacks'
                )

    def _analyze_raid(self):
        """Analyze RAID health."""
        storage_data = self.data.get('storage', {})
        raid = storage_data.get('raid', {})

        # Software RAID
        mdraid = raid.get('mdraid', [])
        for device in mdraid:
            health = device.get('health', 'unknown').lower()
            device_name = device.get('device', 'unknown')
            health_reason = device.get('health_reason', '')

            if health == 'failed':
                self._add_recommendation(
                    'critical',
                    'RAID',
                    f'RAID array {device_name} has failed: {health_reason}',
                    f'IMMEDIATE ACTION: Array is in failed state. Replace failed drives and rebuild array using mdadm',
                    'Data loss risk - failed RAID array cannot protect against additional drive failures'
                )
            elif health == 'degraded':
                self._add_recommendation(
                    'critical',
                    'RAID',
                    f'RAID array {device_name} is degraded: {health_reason}',
                    f'Replace failed component(s) immediately: identify failed drive with mdadm --detail {device_name}; replace and rebuild',
                    'Degraded RAID array has no redundancy - single additional failure will cause data loss'
                )
            elif health == 'rebuilding':
                rebuild_pct = device.get('rebuild_percent', 'unknown')
                self._add_recommendation(
                    'info',
                    'RAID',
                    f'RAID array {device_name} is rebuilding ({rebuild_pct})',
                    'Monitor rebuild progress with: watch cat /proc/mdstat',
                    'Array is recovering - avoid heavy I/O during rebuild'
                )

    def _analyze_logs(self):
        """Analyze system logs for critical issues."""
        logs_data = self.data.get('logs', {})

        # Check for critical errors in messages
        messages = logs_data.get('messages', {})
        critical_errors = messages.get('critical', [])
        errors = messages.get('errors', [])

        # OOM kills
        oom_count = sum(1 for e in critical_errors if isinstance(e, dict) and 'out of memory' in e.get('line', '').lower())
        if oom_count > 0:
            self._add_recommendation(
                'critical',
                'Memory',
                f'{oom_count} Out of Memory events detected',
                'Add more RAM or reduce memory consumption; review top memory consumers; check for memory leaks',
                'OOM kills indicate insufficient memory for workload'
            )

        # Kernel panics
        panic_count = sum(1 for e in critical_errors if isinstance(e, dict) and 'panic' in e.get('line', '').lower())
        if panic_count > 0:
            self._add_recommendation(
                'critical',
                'Stability',
                f'{panic_count} kernel panic(s) detected',
                'Review crash dumps with crash utility; update kernel if bug is identified; check hardware',
                'Kernel panics indicate serious system instability'
            )

        # Filesystem errors
        fs_errors = [e for e in errors if isinstance(e, dict) and any(fs in e.get('line', '').lower() for fs in ['ext4-fs', 'xfs', 'filesystem error'])]
        if len(fs_errors) > 0:
            self._add_recommendation(
                'critical',
                'Filesystem',
                f'{len(fs_errors)} filesystem error(s) detected',
                'Boot into rescue mode and run fsck on affected filesystems; check disk health with smartctl',
                'Filesystem errors can lead to data corruption and loss'
            )

        # I/O errors
        io_errors = [e for e in errors if isinstance(e, dict) and 'i/o error' in e.get('line', '').lower()]
        if len(io_errors) > 5:
            self._add_recommendation(
                'critical',
                'Storage Hardware',
                f'{len(io_errors)} I/O errors detected',
                'Check disk health immediately with smartctl -a /dev/sdX; replace failing drives',
                'I/O errors often indicate failing storage hardware'
            )

    def _analyze_storage(self):
        """Analyze storage configuration."""
        storage_data = self.data.get('storage', {})

        # Disk usage warnings
        disk_usage = storage_data.get('disk_usage', [])
        for disk in disk_usage:
            try:
                use_pct = disk.get('use_percent', '0%').rstrip('%')
                use_pct_int = int(use_pct)
                mount_point = disk.get('mount_point', 'unknown')

                if use_pct_int >= 95:
                    self._add_recommendation(
                        'critical',
                        'Disk Space',
                        f'Filesystem {mount_point} is {use_pct}% full',
                        f'Free up space immediately: clean logs, remove old files, extend filesystem if possible',
                        'Critical disk space shortage can cause system failures'
                    )
                elif use_pct_int >= 90:
                    self._add_recommendation(
                        'medium',
                        'Disk Space',
                        f'Filesystem {mount_point} is {use_pct}% full',
                        f'Plan to free up space or extend filesystem soon',
                        'High disk usage may impact system performance'
                    )
                elif use_pct_int >= 75:
                    self._add_recommendation(
                        'info',
                        'Disk Space',
                        f'Filesystem {mount_point} is {use_pct}% full',
                        f'Monitor disk usage and plan for cleanup or expansion',
                        'Disk usage is approaching recommended thresholds'
                    )
            except (ValueError, AttributeError):
                pass

    def _analyze_network(self):
        """Analyze network configuration."""
        network_data = self.data.get('network', {})

        # Check for interface issues
        interfaces = network_data.get('interfaces', [])
        down_interfaces = [iface for iface in interfaces if iface.get('state', '').upper() != 'UP']

        if down_interfaces:
            for iface in down_interfaces:
                name = iface.get('name', 'unknown')
                # Ignore loopback and common virtual interfaces
                if name in ['lo'] or name.startswith('virbr') or name.startswith('docker'):
                    continue

                # Check if interface has IP addresses configured (suggests it should be up)
                ip_addresses = iface.get('ip_addresses', [])

                if ip_addresses and len(ip_addresses) > 0:
                    # Interface has IPs but is down - this is more serious
                    self._add_recommendation(
                        'medium',
                        'Network',
                        f'Network interface {name} is down but has IP addresses configured',
                        f'Investigate why interface is down. Bring it up if needed: ip link set {name} up; systemctl restart NetworkManager',
                        'Configured interface being down may indicate network connectivity issues'
                    )
                else:
                    # Interface is down with no IPs - less critical
                    self._add_recommendation(
                        'info',
                        'Network',
                        f'Network interface {name} is inactive',
                        f'If this interface should be active, configure and bring it up: ip link set {name} up',
                        'Inactive interfaces may indicate unused hardware or configuration issues'
                    )

    def _analyze_performance(self):
        """Analyze performance metrics."""
        perf_data = self.data.get('performance', {})

        # Load average
        load_avg = perf_data.get('load_average', {})
        load_15 = load_avg.get('15min', 0)

        # Get CPU count
        system_data = self.data.get('system', {})
        cpu = system_data.get('cpu', {})
        cpu_count = cpu.get('count', 1)

        try:
            load_15_float = float(load_15)
            cpu_count_int = int(cpu_count)

            if load_15_float > cpu_count_int * 2:
                self._add_recommendation(
                    'medium',
                    'Performance',
                    f'High load average detected: {load_15} (15-min) on {cpu_count} CPUs',
                    'Review top processes and optimize resource usage; consider adding more CPU capacity',
                    'Sustained high load indicates CPU saturation'
                )
        except (ValueError, TypeError):
            pass

    def generate_health_summary(self) -> Tuple[str, int]:
        """
        Generate overall system health summary and score.

        Returns:
            Tuple of (health_summary_text, health_score)
            health_score: 0-100 (100 = perfect health)
        """
        # Calculate health score based on issues
        critical_count = len(self.recommendations['critical'])
        medium_count = len(self.recommendations['medium'])
        info_count = len(self.recommendations['info'])

        # Scoring: Start at 100, deduct points for issues
        health_score = 100
        health_score -= (critical_count * 15)  # -15 per critical
        health_score -= (medium_count * 5)     # -5 per medium
        health_score -= (info_count * 1)       # -1 per info
        health_score = max(0, health_score)    # Don't go below 0

        # Generate text summary
        system_data = self.data.get('system', {})
        hostname = system_data.get('hostname', 'this system')
        os_info = system_data.get('os_info', {})
        os_name = os_info.get('pretty_name', os_info.get('name', 'Unknown OS'))

        if health_score >= 90:
            health_status = 'excellent condition'
        elif health_score >= 75:
            health_status = 'good condition with minor issues'
        elif health_score >= 60:
            health_status = 'fair condition requiring attention'
        elif health_score >= 40:
            health_status = 'concerning condition with multiple issues'
        else:
            health_status = 'critical condition requiring immediate action'

        summary = f"System {hostname} running {os_name} is in {health_status}. "

        if critical_count > 0:
            summary += f"There are {critical_count} critical issue(s) requiring immediate attention. "

        if medium_count > 0:
            summary += f"Additionally, {medium_count} medium priority issue(s) should be addressed soon. "

        if info_count > 0:
            summary += f"There are also {info_count} informational item(s) for review. "

        if health_score >= 90:
            summary += "The system is operating well with minimal concerns."
        elif health_score >= 75:
            summary += "Overall, the system is stable but some improvements are recommended."
        elif health_score >= 60:
            summary += "The system requires attention to prevent potential issues."
        else:
            summary += "Immediate action is required to address critical issues."

        return (summary, health_score)
