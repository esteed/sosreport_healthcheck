"""
Network Parser Module

Analyzes network configuration from SOS reports including interfaces,
IP addresses, routing tables, DNS settings, and bonding/teaming configuration.
"""

import re
from pathlib import Path
from typing import Dict, List, Optional


class NetworkParser:
    """Parser for network-related information in SOS reports."""

    def __init__(self, sosreport_path: str):
        """
        Initialize the network parser.

        Args:
            sosreport_path: Path to the SOS report directory
        """
        self.sosreport_path = Path(sosreport_path)
        self.data = {
            'interfaces': [],
            'ip_addresses': [],
            'routes': [],
            'dns': {
                'nameservers': [],
                'search_domains': []
            },
            'bonding': [],
            'teaming': [],
            'firewall': {
                'enabled': False,
                'rules': []
            }
        }

    def parse(self) -> Dict:
        """
        Main parsing function for network information.

        Returns:
            Dictionary containing all parsed network information
        """
        self.parse_ip_addr()
        self.parse_ip_route()
        self.parse_resolv_conf()
        self.parse_network_scripts()
        self.parse_bonding()
        self.parse_teaming()
        self.parse_firewall()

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

    def parse_ip_addr(self):
        """Parse IP address information from ip addr command."""
        # Try to find ip addr output
        ip_addr_file = self._find_file('sos_commands/networking/ip*addr*')
        if not ip_addr_file:
            # Try the symlink in root
            content = self._read_file('ip_addr')
        else:
            try:
                with open(ip_addr_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
            except Exception as e:
                print(f"Warning: Could not read {ip_addr_file}: {e}")
                return

        if not content:
            return

        # Parse ip addr output
        current_interface = None
        for line in content.split('\n'):
            line = line.strip()

            # Match interface line: "2: eth0: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500"
            iface_match = re.match(r'^\d+:\s+(\S+):\s+<([^>]+)>(.*)$', line)
            if iface_match:
                iface_name = iface_match.group(1).rstrip(':')
                flags = iface_match.group(2)
                rest = iface_match.group(3)

                # Extract MTU
                mtu_match = re.search(r'mtu\s+(\d+)', rest)
                mtu = mtu_match.group(1) if mtu_match else None

                current_interface = {
                    'name': iface_name,
                    'flags': flags.split(','),
                    'state': 'UP' if 'UP' in flags else 'DOWN',
                    'mtu': mtu,
                    'ip_addresses': [],
                    'mac_address': None
                }
                self.data['interfaces'].append(current_interface)

            # Match link/ether line for MAC address
            elif 'link/ether' in line and current_interface:
                mac_match = re.search(r'link/ether\s+([0-9a-fA-F:]+)', line)
                if mac_match:
                    current_interface['mac_address'] = mac_match.group(1)

            # Match inet line for IPv4 address
            elif 'inet ' in line and current_interface:
                inet_match = re.search(r'inet\s+([\d.]+/\d+)', line)
                if inet_match:
                    ip_info = {
                        'address': inet_match.group(1),
                        'type': 'ipv4',
                        'interface': current_interface['name']
                    }
                    current_interface['ip_addresses'].append(inet_match.group(1))
                    self.data['ip_addresses'].append(ip_info)

            # Match inet6 line for IPv6 address
            elif 'inet6' in line and current_interface:
                inet6_match = re.search(r'inet6\s+([0-9a-fA-F:]+/\d+)', line)
                if inet6_match:
                    ip_info = {
                        'address': inet6_match.group(1),
                        'type': 'ipv6',
                        'interface': current_interface['name']
                    }
                    current_interface['ip_addresses'].append(inet6_match.group(1))
                    self.data['ip_addresses'].append(ip_info)

    def parse_ip_route(self):
        """Parse routing table information."""
        # Try to find ip route output
        ip_route_file = self._find_file('sos_commands/networking/ip*route*')
        if not ip_route_file:
            content = self._read_file('ip_route')
        else:
            try:
                with open(ip_route_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
            except Exception as e:
                print(f"Warning: Could not read {ip_route_file}: {e}")
                return

        if not content:
            return

        for line in content.split('\n'):
            line = line.strip()
            if not line or line.startswith('local') or line.startswith('broadcast'):
                continue

            # Parse route line
            parts = line.split()
            if not parts:
                continue

            route = {
                'destination': parts[0] if parts[0] != 'default' else '0.0.0.0/0',
                'raw_line': line
            }

            # Extract gateway
            if 'via' in parts:
                via_index = parts.index('via')
                if via_index + 1 < len(parts):
                    route['gateway'] = parts[via_index + 1]

            # Extract interface
            if 'dev' in parts:
                dev_index = parts.index('dev')
                if dev_index + 1 < len(parts):
                    route['interface'] = parts[dev_index + 1]

            # Extract metric
            if 'metric' in parts:
                metric_index = parts.index('metric')
                if metric_index + 1 < len(parts):
                    route['metric'] = parts[metric_index + 1]

            self.data['routes'].append(route)

    def parse_resolv_conf(self):
        """Parse DNS configuration from /etc/resolv.conf."""
        content = self._read_file('etc', 'resolv.conf')
        if not content:
            return

        for line in content.split('\n'):
            line = line.strip()
            if not line or line.startswith('#'):
                continue

            if line.startswith('nameserver'):
                parts = line.split()
                if len(parts) >= 2:
                    self.data['dns']['nameservers'].append(parts[1])

            elif line.startswith('search') or line.startswith('domain'):
                parts = line.split()
                if len(parts) >= 2:
                    self.data['dns']['search_domains'].extend(parts[1:])

    def parse_network_scripts(self):
        """Parse network interface configuration scripts."""
        # Look for ifcfg files
        ifcfg_dir = self.sosreport_path / 'etc' / 'sysconfig' / 'network-scripts'
        if not ifcfg_dir.exists():
            return

        for ifcfg_file in ifcfg_dir.glob('ifcfg-*'):
            # Skip ifcfg-lo (loopback)
            if 'ifcfg-lo' in ifcfg_file.name:
                continue

            content = None
            try:
                with open(ifcfg_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
            except Exception as e:
                print(f"Warning: Could not read {ifcfg_file}: {e}")
                continue

            if not content:
                continue

            # Parse ifcfg file
            iface_name = ifcfg_file.name.replace('ifcfg-', '')
            config = {
                'name': iface_name,
                'config_file': str(ifcfg_file),
                'settings': {}
            }

            for line in content.split('\n'):
                line = line.strip()
                if not line or line.startswith('#'):
                    continue

                if '=' in line:
                    key, value = line.split('=', 1)
                    # Remove quotes
                    value = value.strip('"').strip("'")
                    config['settings'][key] = value

            # Find or update existing interface
            existing = next((i for i in self.data['interfaces'] if i['name'] == iface_name), None)
            if existing:
                existing['config'] = config['settings']
            else:
                # Create new interface entry
                iface = {
                    'name': iface_name,
                    'config': config['settings'],
                    'state': 'UNKNOWN',
                    'ip_addresses': []
                }
                self.data['interfaces'].append(iface)

    def parse_bonding(self):
        """Parse bonding configuration."""
        # Check for bonding information
        bond_files = list(self.sosreport_path.glob('proc/net/bonding/bond*'))

        for bond_file in bond_files:
            try:
                with open(bond_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
            except Exception as e:
                print(f"Warning: Could not read {bond_file}: {e}")
                continue

            bond_name = bond_file.name
            bond_info = {
                'name': bond_name,
                'mode': None,
                'slaves': [],
                'status': None,
                'raw_output': content
            }

            for line in content.split('\n'):
                line = line.strip()

                # Extract bonding mode
                if 'Bonding Mode:' in line:
                    bond_info['mode'] = line.split(':', 1)[1].strip()

                # Extract slave interfaces
                elif line.startswith('Slave Interface:'):
                    slave = line.split(':', 1)[1].strip()
                    bond_info['slaves'].append(slave)

                # Extract MII status
                elif 'MII Status:' in line:
                    bond_info['status'] = line.split(':', 1)[1].strip()

            self.data['bonding'].append(bond_info)

    def parse_teaming(self):
        """Parse network teaming configuration."""
        # Look for teamd configuration
        teamd_files = list(self.sosreport_path.glob('sos_commands/networking/teamdctl*'))

        for team_file in teamd_files:
            try:
                with open(team_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
            except Exception as e:
                print(f"Warning: Could not read {team_file}: {e}")
                continue

            # Extract team name from filename
            team_match = re.search(r'teamdctl[_\s]+(\S+)', team_file.name)
            team_name = team_match.group(1) if team_match else 'unknown'

            team_info = {
                'name': team_name,
                'raw_output': content
            }

            self.data['teaming'].append(team_info)

    def parse_firewall(self):
        """Parse firewall configuration."""
        # Check firewalld status
        firewalld_state = self._read_file('sos_commands', 'firewalld', 'firewall-cmd_--state')
        if firewalld_state and 'running' in firewalld_state.lower():
            self.data['firewall']['enabled'] = True
            self.data['firewall']['type'] = 'firewalld'

        # Get firewall rules
        firewall_rules = self._find_file('sos_commands/firewalld/firewall-cmd_--list-all*')
        if firewall_rules:
            try:
                with open(firewall_rules, 'r', encoding='utf-8', errors='ignore') as f:
                    self.data['firewall']['rules_output'] = f.read()
            except Exception as e:
                print(f"Warning: Could not read {firewall_rules}: {e}")

        # Also check iptables
        iptables_file = self._find_file('sos_commands/firewall_tables/iptables*')
        if iptables_file:
            try:
                with open(iptables_file, 'r', encoding='utf-8', errors='ignore') as f:
                    self.data['firewall']['iptables_output'] = f.read()
            except Exception as e:
                print(f"Warning: Could not read {iptables_file}: {e}")
