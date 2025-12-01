"""
System Parser Module

Analyzes general system information from SOS reports including OS version,
kernel, CPU, memory, and hostname.
"""

import re
from pathlib import Path
from typing import Dict, Optional


class SystemParser:
    """Parser for general system information in SOS reports."""

    def __init__(self, sosreport_path: str):
        """
        Initialize the system parser.

        Args:
            sosreport_path: Path to the SOS report directory
        """
        self.sosreport_path = Path(sosreport_path)
        self.data = {
            'hostname': None,
            'os_info': {},
            'kernel': {},
            'cpu': {},
            'memory': {},
            'uptime': None
        }

    def parse(self) -> Dict:
        """
        Main parsing function for system information.

        Returns:
            Dictionary containing all parsed system information
        """
        self.parse_hostname()
        self.parse_os_release()
        self.parse_uname()
        self.parse_cpuinfo()
        self.parse_meminfo()
        self.parse_uptime()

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

    def parse_hostname(self):
        """Parse hostname from various sources."""
        # Try /etc/hostname first
        content = self._read_file('etc', 'hostname')
        if content:
            self.data['hostname'] = content.strip()
            return

        # Try hostname command output
        content = self._read_file('sos_commands', 'general', 'hostname')
        if content:
            self.data['hostname'] = content.strip()
            return

        # Try to extract from uname
        content = self._read_file('sos_commands', 'kernel', 'uname_-a')
        if content:
            parts = content.split()
            if len(parts) > 1:
                self.data['hostname'] = parts[1]

    def parse_os_release(self):
        """Parse OS release information."""
        # Try /etc/os-release (modern systems)
        content = self._read_file('etc', 'os-release')
        if content:
            for line in content.split('\n'):
                line = line.strip()
                if '=' in line and not line.startswith('#'):
                    key, value = line.split('=', 1)
                    # Remove quotes from value
                    value = value.strip('"').strip("'")
                    self.data['os_info'][key.lower()] = value
            return

        # Try /etc/redhat-release for RHEL-based systems
        content = self._read_file('etc', 'redhat-release')
        if content:
            self.data['os_info']['pretty_name'] = content.strip()
            return

        # Try /etc/oracle-release for Oracle Linux
        content = self._read_file('etc', 'oracle-release')
        if content:
            self.data['os_info']['pretty_name'] = content.strip()

    def parse_uname(self):
        """Parse kernel information from uname."""
        content = self._read_file('sos_commands', 'kernel', 'uname_-a')
        if not content:
            content = self._read_file('proc', 'version')

        if content:
            self.data['kernel']['full'] = content.strip()

            # Try to parse kernel version
            match = re.search(r'(\d+\.\d+\.\d+[-\w.]*)', content)
            if match:
                self.data['kernel']['version'] = match.group(1)

        # Also check /proc/cmdline for boot parameters
        cmdline = self._read_file('proc', 'cmdline')
        if cmdline:
            self.data['kernel']['cmdline'] = cmdline.strip()

    def parse_cpuinfo(self):
        """Parse CPU information from /proc/cpuinfo."""
        content = self._read_file('proc', 'cpuinfo')
        if not content:
            return

        processors = []
        current_processor = {}

        for line in content.split('\n'):
            line = line.strip()
            if not line:
                if current_processor:
                    processors.append(current_processor)
                    current_processor = {}
                continue

            if ':' in line:
                key, value = line.split(':', 1)
                key = key.strip()
                value = value.strip()
                current_processor[key] = value

        if current_processor:
            processors.append(current_processor)

        self.data['cpu']['count'] = len(processors)
        if processors:
            # Get common info from first processor
            first_cpu = processors[0]
            self.data['cpu']['model'] = first_cpu.get('model name', 'Unknown')
            self.data['cpu']['vendor'] = first_cpu.get('vendor_id', 'Unknown')
            self.data['cpu']['architecture'] = first_cpu.get('architecture', 'Unknown')

            # Count physical CPUs and cores
            physical_ids = set()
            core_ids = set()
            for proc in processors:
                if 'physical id' in proc:
                    physical_ids.add(proc['physical id'])
                if 'core id' in proc:
                    core_ids.add(proc['core id'])

            self.data['cpu']['physical_cpus'] = len(physical_ids) if physical_ids else 1
            self.data['cpu']['cores_per_cpu'] = len(core_ids) if core_ids else self.data['cpu']['count']

    def parse_meminfo(self):
        """Parse memory information from /proc/meminfo."""
        content = self._read_file('proc', 'meminfo')
        if not content:
            return

        for line in content.split('\n'):
            line = line.strip()
            if ':' in line:
                key, value = line.split(':', 1)
                key = key.strip()
                value = value.strip()

                # Store important memory values
                if key in ['MemTotal', 'MemFree', 'MemAvailable', 'SwapTotal', 'SwapFree']:
                    # Parse value and unit
                    parts = value.split()
                    if parts:
                        self.data['memory'][key.lower()] = {
                            'value': parts[0],
                            'unit': parts[1] if len(parts) > 1 else 'kB'
                        }

    def parse_uptime(self):
        """Parse system uptime."""
        content = self._read_file('proc', 'uptime')
        if content:
            # First value is uptime in seconds
            parts = content.split()
            if parts:
                try:
                    uptime_seconds = float(parts[0])
                    # Convert to days, hours, minutes
                    days = int(uptime_seconds // 86400)
                    hours = int((uptime_seconds % 86400) // 3600)
                    minutes = int((uptime_seconds % 3600) // 60)

                    self.data['uptime'] = {
                        'seconds': uptime_seconds,
                        'formatted': f"{days}d {hours}h {minutes}m"
                    }
                except ValueError:
                    pass

        # Also try uptime command output
        content = self._read_file('sos_commands', 'general', 'uptime')
        if content and 'formatted' not in self.data.get('uptime', {}):
            self.data['uptime'] = {'raw': content.strip()}
