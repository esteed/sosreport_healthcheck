"""
Security Configuration Parser Module

Analyzes security-related configuration from SOS reports including
SELinux, firewall rules, SSH configuration, and user permissions.
"""

import re
from pathlib import Path
from typing import Dict, List, Optional


class SecurityParser:
    """Parser for security configuration in SOS reports."""

    def __init__(self, sosreport_path: str):
        """
        Initialize the security parser.

        Args:
            sosreport_path: Path to the SOS report directory
        """
        self.sosreport_path = Path(sosreport_path)
        self.data = {
            'selinux': {
                'enabled': False,
                'mode': None,
                'policy': None,
                'denials': []
            },
            'firewall': {
                'type': None,
                'enabled': False,
                'zones': [],
                'rules': []
            },
            'ssh': {
                'config': {},
                'issues': []
            },
            'sudo': {
                'rules': [],
                'users': []
            },
            'pam': {
                'config_files': []
            },
            'users': {
                'privileged': [],
                'no_password': [],
                'locked': []
            }
        }

    def parse(self) -> Dict:
        """
        Main parsing function for security configuration.

        Returns:
            Dictionary containing all parsed security information
        """
        self.parse_selinux()
        self.parse_firewall()
        self.parse_ssh_config()
        self.parse_sudo_config()
        self.parse_passwd_shadow()
        self.parse_pam()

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

    def parse_selinux(self):
        """Parse SELinux configuration and status."""
        # Check SELinux status from sestatus command
        sestatus_file = self._find_file('sos_commands/selinux/sestatus*')

        if sestatus_file:
            try:
                with open(sestatus_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
            except Exception as e:
                print(f"Warning: Could not read {sestatus_file}: {e}")
                content = None

            if content:
                for line in content.split('\n'):
                    if 'SELinux status:' in line:
                        status = line.split(':', 1)[1].strip()
                        self.data['selinux']['enabled'] = status.lower() == 'enabled'
                    elif 'Current mode:' in line:
                        self.data['selinux']['mode'] = line.split(':', 1)[1].strip()
                    elif 'Loaded policy name:' in line or 'Policy from config file:' in line:
                        self.data['selinux']['policy'] = line.split(':', 1)[1].strip()

        # Check /etc/selinux/config
        selinux_config = self._read_file('etc', 'selinux', 'config')
        if selinux_config and not self.data['selinux']['mode']:
            for line in selinux_config.split('\n'):
                if line.startswith('SELINUX=') and not line.strip().startswith('#'):
                    mode = line.split('=', 1)[1].strip()
                    self.data['selinux']['mode'] = mode
                elif line.startswith('SELINUXTYPE=') and not line.strip().startswith('#'):
                    policy = line.split('=', 1)[1].strip()
                    self.data['selinux']['policy'] = policy

        # Check for SELinux denials in audit log
        audit_log = self._find_file('sos_commands/auditd/ausearch*avc*')
        if audit_log:
            try:
                with open(audit_log, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    # Count denial lines
                    denial_lines = [line for line in content.split('\n') if 'denied' in line.lower()]
                    self.data['selinux']['denials'] = denial_lines[:10]  # Limit to first 10
            except Exception as e:
                print(f"Warning: Could not read {audit_log}: {e}")

    def parse_firewall(self):
        """Parse firewall configuration."""
        # Check firewalld
        firewalld_state = self._read_file('sos_commands', 'firewalld', 'firewall-cmd_--state')
        if firewalld_state and 'running' in firewalld_state.lower():
            self.data['firewall']['type'] = 'firewalld'
            self.data['firewall']['enabled'] = True

            # Get active zones
            zones_file = self._find_file('sos_commands/firewalld/firewall-cmd_--get-active-zones*')
            if zones_file:
                try:
                    with open(zones_file, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                        # Parse zones (zone names are on their own lines)
                        for line in content.split('\n'):
                            line = line.strip()
                            if line and not line.startswith('interfaces:') and not line.startswith('sources:'):
                                self.data['firewall']['zones'].append(line)
                except Exception as e:
                    print(f"Warning: Could not read {zones_file}: {e}")

        # Check iptables
        iptables_file = self._find_file('sos_commands/firewall_tables/iptables*')
        if iptables_file and not self.data['firewall']['type']:
            try:
                with open(iptables_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    # Check if there are actual rules
                    rule_count = len([line for line in content.split('\n')
                                     if line.strip() and not line.startswith('#')
                                     and not line.startswith('Chain')])
                    if rule_count > 0:
                        self.data['firewall']['type'] = 'iptables'
                        self.data['firewall']['enabled'] = True
                        self.data['firewall']['rule_count'] = rule_count
            except Exception as e:
                print(f"Warning: Could not read {iptables_file}: {e}")

    def parse_ssh_config(self):
        """Parse SSH server configuration."""
        sshd_config = self._read_file('etc', 'ssh', 'sshd_config')

        if not sshd_config:
            return

        for line in sshd_config.split('\n'):
            line = line.strip()
            if not line or line.startswith('#'):
                continue

            # Parse key configuration directives
            if ' ' in line:
                parts = line.split(None, 1)
                key = parts[0]
                value = parts[1] if len(parts) > 1 else ''

                self.data['ssh']['config'][key] = value

                # Check for security issues
                if key == 'PermitRootLogin' and value.lower() == 'yes':
                    self.data['ssh']['issues'].append('Root login is permitted')
                elif key == 'PasswordAuthentication' and value.lower() == 'yes':
                    self.data['ssh']['issues'].append('Password authentication is enabled')
                elif key == 'PermitEmptyPasswords' and value.lower() == 'yes':
                    self.data['ssh']['issues'].append('Empty passwords are permitted')
                elif key == 'X11Forwarding' and value.lower() == 'yes':
                    self.data['ssh']['issues'].append('X11 forwarding is enabled')

    def parse_sudo_config(self):
        """Parse sudo configuration."""
        # Parse /etc/sudoers
        sudoers = self._read_file('etc', 'sudoers')

        if sudoers:
            for line in sudoers.split('\n'):
                line = line.strip()
                if not line or line.startswith('#'):
                    continue

                # Capture sudo rules (lines with NOPASSWD, ALL, etc.)
                if any(keyword in line for keyword in ['NOPASSWD', 'ALL', '=']):
                    self.data['sudo']['rules'].append(line)

        # Check sudoers.d directory
        sudoers_d_dir = self.sosreport_path / 'etc' / 'sudoers.d'
        if sudoers_d_dir.exists():
            for sudoers_file in sudoers_d_dir.glob('*'):
                if sudoers_file.is_file():
                    try:
                        with open(sudoers_file, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                            for line in content.split('\n'):
                                line = line.strip()
                                if line and not line.startswith('#'):
                                    self.data['sudo']['rules'].append(f"{sudoers_file.name}: {line}")
                    except Exception as e:
                        print(f"Warning: Could not read {sudoers_file}: {e}")

    def parse_passwd_shadow(self):
        """Parse user account information."""
        # Parse /etc/passwd for users with UID 0 or high UIDs
        passwd = self._read_file('etc', 'passwd')

        if passwd:
            for line in passwd.split('\n'):
                if not line.strip():
                    continue

                parts = line.split(':')
                if len(parts) >= 4:
                    username = parts[0]
                    uid = parts[2]

                    # Check for privileged users (UID 0)
                    if uid == '0' and username != 'root':
                        self.data['users']['privileged'].append(username)

        # Parse /etc/shadow for locked accounts (requires root to collect)
        shadow = self._read_file('etc', 'shadow')

        if shadow:
            for line in shadow.split('\n'):
                if not line.strip():
                    continue

                parts = line.split(':')
                if len(parts) >= 2:
                    username = parts[0]
                    password_field = parts[1]

                    # Check for accounts with no password
                    if password_field == '' or password_field == '!!':
                        self.data['users']['no_password'].append(username)

                    # Check for locked accounts
                    if password_field.startswith('!') and password_field != '!!':
                        self.data['users']['locked'].append(username)

    def parse_pam(self):
        """Parse PAM (Pluggable Authentication Modules) configuration."""
        pam_dir = self.sosreport_path / 'etc' / 'pam.d'

        if not pam_dir.exists():
            return

        # List important PAM configuration files
        important_pam_files = ['system-auth', 'password-auth', 'sshd', 'sudo', 'su']

        for pam_file_name in important_pam_files:
            pam_file = pam_dir / pam_file_name
            if pam_file.exists():
                self.data['pam']['config_files'].append({
                    'name': pam_file_name,
                    'exists': True
                })
