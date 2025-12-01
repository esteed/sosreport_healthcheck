"""
Health Check Parser Module

Performs comprehensive system health checks including:
- Printing configuration (CUPS)
- Firewall configuration (firewalld, iptables, nftables)
- GRUB bootloader configuration
- Samba/SMB configuration
"""

import re
from pathlib import Path
from typing import Dict, List, Optional


class HealthCheckParser:
    """Parser for system health checks in SOS reports."""

    def __init__(self, sosreport_path: str):
        """
        Initialize the health check parser.

        Args:
            sosreport_path: Path to the SOS report directory
        """
        self.sosreport_path = Path(sosreport_path)
        self.data = {
            'printing': {
                'enabled': False,
                'printers': [],
                'status': 'unknown',
                'issues': []
            },
            'firewall': {
                'type': 'none',
                'enabled': False,
                'zones': [],
                'rules': [],
                'issues': []
            },
            'grub': {
                'configuration': {},
                'kernel_parameters': [],
                'issues': [],
                'warnings': []
            },
            'samba': {
                'enabled': False,
                'role': 'unknown',
                'shares': [],
                'issues': [],
                'warnings': []
            }
        }

    def parse(self) -> Dict:
        """
        Main parsing function for health checks.

        Returns:
            Dictionary containing all parsed health check information
        """
        self.parse_printing()
        self.parse_firewall()
        self.parse_grub()
        self.parse_samba()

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

    def parse_printing(self):
        """Parse CUPS printing configuration."""
        # Check if cups is enabled
        cups_status = self._read_file('sos_commands', 'cups', 'systemctl_status_cups')
        if cups_status and 'Active: active' in cups_status:
            self.data['printing']['enabled'] = True
            self.data['printing']['status'] = 'active'
        elif cups_status:
            self.data['printing']['status'] = 'inactive'

        # Get printer list
        lpstat_s = self._read_file('sos_commands', 'cups', 'lpstat_-s')
        if lpstat_s:
            for line in lpstat_s.split('\n'):
                if line.startswith('device for'):
                    # Parse: "device for printer_name: ..."
                    match = re.search(r'device for ([^:]+):\s*(.+)', line)
                    if match:
                        self.data['printing']['printers'].append({
                            'name': match.group(1).strip(),
                            'device': match.group(2).strip()
                        })

        # Get full printer status
        lpstat_t = self._read_file('sos_commands', 'cups', 'lpstat_-t')
        if lpstat_t:
            # Check for errors or warnings
            if 'Unable to connect' in lpstat_t or 'Connection refused' in lpstat_t:
                self.data['printing']['issues'].append({
                    'severity': 'warning',
                    'message': 'CUPS scheduler connection issues detected',
                    'details': 'lpstat unable to connect to CUPS scheduler'
                })

        # Parse CUPS configuration
        cups_conf = self._read_file('etc', 'cups', 'cupsd.conf')
        if cups_conf:
            # Check for Listen directives
            listen_addresses = []
            for line in cups_conf.split('\n'):
                line = line.strip()
                if line.startswith('Listen'):
                    listen_addresses.append(line)
                    # Check for insecure listening
                    if 'Listen 0.0.0.0' in line or 'Listen *' in line:
                        self.data['printing']['issues'].append({
                            'severity': 'medium',
                            'message': 'CUPS listening on all interfaces',
                            'details': f'{line} - May expose printing service to network'
                        })

    def parse_firewall(self):
        """Parse firewall configuration (firewalld, iptables, nftables)."""
        # Check firewalld
        firewalld_state = self._read_file('sos_commands', 'firewalld', 'firewall-cmd_--state')
        if firewalld_state and 'running' in firewalld_state.lower():
            self.data['firewall']['type'] = 'firewalld'
            self.data['firewall']['enabled'] = True

            # Parse zones
            zones_output = self._read_file('sos_commands', 'firewalld', 'firewall-cmd_--list-all-zones')
            if zones_output:
                current_zone = None
                for line in zones_output.split('\n'):
                    line = line.strip()
                    if not line:
                        continue

                    # Detect zone header
                    if line.endswith('(active)') or line.endswith('(default)'):
                        zone_name = line.split()[0]
                        current_zone = {
                            'name': zone_name,
                            'active': '(active)' in line,
                            'default': '(default)' in line,
                            'services': [],
                            'ports': [],
                            'rich_rules': []
                        }
                        self.data['firewall']['zones'].append(current_zone)
                    elif current_zone:
                        if line.startswith('services:'):
                            services = line.replace('services:', '').strip()
                            current_zone['services'] = services.split() if services else []
                        elif line.startswith('ports:'):
                            ports = line.replace('ports:', '').strip()
                            current_zone['ports'] = ports.split() if ports else []
                        elif line.startswith('rich rules:'):
                            # Skip the label, rich rules come on following lines
                            pass

            # Check for common issues
            if not self.data['firewall']['zones']:
                self.data['firewall']['issues'].append({
                    'severity': 'warning',
                    'message': 'Firewalld is running but no zones are active',
                    'details': 'This may indicate a configuration issue'
                })

        # Check iptables (fallback if firewalld not running)
        elif self._find_file('sos_commands/firewall_tables/nft_-a_list_ruleset'):
            nft_rules = self._read_file('sos_commands', 'firewall_tables', 'nft_-a_list_ruleset')
            if nft_rules and nft_rules.strip():
                self.data['firewall']['type'] = 'nftables'
                self.data['firewall']['enabled'] = True
                # Parse nftables rules
                for line in nft_rules.split('\n'):
                    line = line.strip()
                    if line and not line.startswith('#'):
                        self.data['firewall']['rules'].append(line)

        # If no firewall detected
        if not self.data['firewall']['enabled']:
            self.data['firewall']['issues'].append({
                'severity': 'high',
                'message': 'No active firewall detected',
                'details': 'System is not protected by firewalld or nftables'
            })

    def parse_grub(self):
        """Parse GRUB bootloader configuration."""
        # Parse /etc/default/grub
        grub_default = self._read_file('etc', 'default', 'grub')
        if grub_default:
            for line in grub_default.split('\n'):
                line = line.strip()
                if not line or line.startswith('#'):
                    continue

                if '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip().strip('"')
                    self.data['grub']['configuration'][key] = value

                    # Parse kernel command line parameters
                    if key == 'GRUB_CMDLINE_LINUX':
                        self.data['grub']['kernel_parameters'] = value.split()

        # Analyze for issues
        config = self.data['grub']['configuration']
        params = self.data['grub']['kernel_parameters']

        # Check timeout
        timeout = config.get('GRUB_TIMEOUT', '5')
        try:
            if int(timeout) == 0:
                self.data['grub']['warnings'].append({
                    'severity': 'low',
                    'message': 'GRUB timeout is set to 0',
                    'details': 'Boot menu will not be displayed, making recovery boot difficult'
                })
        except ValueError:
            pass

        # Check for crashkernel
        if 'crashkernel=auto' not in params and not any('crashkernel=' in p for p in params):
            self.data['grub']['warnings'].append({
                'severity': 'low',
                'message': 'Crash kernel not configured',
                'details': 'System may not capture crash dumps (kdump not configured)'
            })

        # Check for transparent hugepage settings
        if 'transparent_hugepage=never' in params:
            self.data['grub']['warnings'].append({
                'severity': 'info',
                'message': 'Transparent HugePages disabled',
                'details': 'This is recommended for databases but may impact other workloads'
            })

        # Check for NUMA settings
        if 'numa=off' in params:
            self.data['grub']['warnings'].append({
                'severity': 'info',
                'message': 'NUMA disabled via kernel parameter',
                'details': 'Verify this is intentional for your workload'
            })

        # Check if recovery is disabled
        if config.get('GRUB_DISABLE_RECOVERY', '').lower() == 'true':
            self.data['grub']['warnings'].append({
                'severity': 'medium',
                'message': 'GRUB recovery mode is disabled',
                'details': 'Recovery boot entries will not be available'
            })

        # Check for SELinux in enforcing mode
        if any('selinux=0' in p or 'enforcing=0' in p for p in params):
            self.data['grub']['issues'].append({
                'severity': 'high',
                'message': 'SELinux disabled via kernel parameters',
                'details': 'This significantly reduces system security'
            })

    def parse_samba(self):
        """Parse Samba/SMB configuration."""
        # Check if samba/smbd is configured
        testparm = self._read_file('sos_commands', 'samba', 'testparm_-s')
        if testparm and 'Loaded services file OK' in testparm:
            self.data['samba']['enabled'] = True

            # Parse global parameters
            in_global = False
            in_share = False
            current_share = None

            for line in testparm.split('\n'):
                line_stripped = line.strip()

                # Check for warnings from testparm
                if line_stripped.startswith('WARNING:'):
                    self.data['samba']['warnings'].append({
                        'severity': 'medium',
                        'message': 'Samba configuration warning',
                        'details': line_stripped
                    })

                # Check for weak crypto warning
                if 'Weak crypto is allowed' in line:
                    self.data['samba']['issues'].append({
                        'severity': 'medium',
                        'message': 'Weak cryptography allowed',
                        'details': 'NTLM is enabled as compatibility fallback - consider disabling if not needed'
                    })

                # Parse server role
                if line_stripped.startswith('Server role:'):
                    role = line_stripped.replace('Server role:', '').strip()
                    self.data['samba']['role'] = role

                # Parse sections
                if line_stripped == '[global]':
                    in_global = True
                    in_share = False
                    continue
                elif line_stripped.startswith('[') and line_stripped.endswith(']') and line_stripped != '[global]':
                    share_name = line_stripped.strip('[]')
                    current_share = {
                        'name': share_name,
                        'path': None,
                        'read_only': True,
                        'valid_users': [],
                        'issues': []
                    }
                    self.data['samba']['shares'].append(current_share)
                    in_global = False
                    in_share = True
                    continue

                # Parse share parameters
                if in_share and current_share and '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip()

                    if key == 'path':
                        current_share['path'] = value
                    elif key == 'read only':
                        current_share['read_only'] = value.lower() in ['yes', 'true']
                    elif key == 'valid users':
                        current_share['valid_users'] = [u.strip() for u in value.split()]

                    # Check for insecure settings
                    if key == 'guest ok' and value.lower() in ['yes', 'true']:
                        current_share['issues'].append({
                            'severity': 'medium',
                            'message': 'Guest access enabled',
                            'details': f'Share "{current_share["name"]}" allows guest access'
                        })

            # Check for security issues
            if 'security=ads' in testparm and 'password server' in testparm:
                # This warning is already captured by testparm, just flag it
                self.data['samba']['issues'].append({
                    'severity': 'medium',
                    'message': 'Incompatible security settings',
                    'details': 'security=ads should not be combined with password server parameter'
                })

        else:
            # Samba not configured or testparm failed
            self.data['samba']['enabled'] = False
