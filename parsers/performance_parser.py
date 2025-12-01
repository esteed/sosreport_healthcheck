"""
Performance Metrics Parser Module

Analyzes performance-related information from SOS reports including
load average, I/O statistics, process information, and resource usage.
"""

import re
from pathlib import Path
from typing import Dict, List, Optional


class PerformanceParser:
    """Parser for performance metrics in SOS reports."""

    def __init__(self, sosreport_path: str):
        """
        Initialize the performance parser.

        Args:
            sosreport_path: Path to the SOS report directory
        """
        self.sosreport_path = Path(sosreport_path)
        self.data = {
            'load_average': {},
            'io_stats': [],
            'top_processes': [],
            'vmstat': {},
            'iostat': [],
            'sar_data': {},
            'disk_stats': []
        }

    def parse(self) -> Dict:
        """
        Main parsing function for performance metrics.

        Returns:
            Dictionary containing all parsed performance information
        """
        self.parse_load_average()
        self.parse_vmstat()
        self.parse_iostat()
        self.parse_top()
        self.parse_ps()
        self.parse_sar()
        self.parse_diskstats()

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

    def parse_load_average(self):
        """Parse load average from uptime command."""
        # Try uptime command
        uptime_content = self._read_file('sos_commands', 'host', 'uptime')
        if not uptime_content:
            uptime_content = self._read_file('uptime')

        if uptime_content:
            # Extract load average from uptime output
            # Format: "... load average: 0.00, 0.01, 0.05"
            match = re.search(r'load average:\s+([\d.]+),\s+([\d.]+),\s+([\d.]+)', uptime_content)
            if match:
                self.data['load_average'] = {
                    '1min': float(match.group(1)),
                    '5min': float(match.group(2)),
                    '15min': float(match.group(3))
                }

        # Also check /proc/loadavg
        loadavg_content = self._read_file('proc', 'loadavg')
        if loadavg_content and not self.data['load_average']:
            parts = loadavg_content.strip().split()
            if len(parts) >= 3:
                self.data['load_average'] = {
                    '1min': float(parts[0]),
                    '5min': float(parts[1]),
                    '15min': float(parts[2])
                }
                if len(parts) >= 4:
                    # Parse running/total processes
                    proc_match = re.match(r'(\d+)/(\d+)', parts[3])
                    if proc_match:
                        self.data['load_average']['running_processes'] = int(proc_match.group(1))
                        self.data['load_average']['total_processes'] = int(proc_match.group(2))

    def parse_vmstat(self):
        """Parse vmstat output for memory and CPU statistics."""
        vmstat_file = self._find_file('sos_commands/process/vmstat*')

        if not vmstat_file:
            return

        try:
            with open(vmstat_file, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
        except Exception as e:
            print(f"Warning: Could not read {vmstat_file}: {e}")
            return

        lines = content.split('\n')
        if len(lines) < 3:
            return

        # Get the last data line (most recent snapshot)
        data_line = None
        for line in reversed(lines):
            if line.strip() and not line.startswith('procs') and not line.startswith('r'):
                parts = line.split()
                if parts and parts[0].isdigit():
                    data_line = line
                    break

        if data_line:
            parts = data_line.split()
            if len(parts) >= 16:
                self.data['vmstat'] = {
                    'procs_running': parts[0],
                    'procs_blocked': parts[1],
                    'memory_swpd': parts[2],
                    'memory_free': parts[3],
                    'memory_buff': parts[4],
                    'memory_cache': parts[5],
                    'swap_si': parts[6],
                    'swap_so': parts[7],
                    'io_bi': parts[8],
                    'io_bo': parts[9],
                    'cpu_us': parts[12],
                    'cpu_sy': parts[13],
                    'cpu_id': parts[14],
                    'cpu_wa': parts[15]
                }

    def parse_iostat(self):
        """Parse iostat output for disk I/O statistics."""
        iostat_file = self._find_file('sos_commands/process/iostat*')

        if not iostat_file:
            return

        try:
            with open(iostat_file, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
        except Exception as e:
            print(f"Warning: Could not read {iostat_file}: {e}")
            return

        # Parse device statistics
        in_device_section = False
        for line in content.split('\n'):
            line = line.strip()

            if 'Device' in line:
                in_device_section = True
                continue

            if in_device_section and line:
                parts = line.split()
                if parts and not parts[0].startswith('avg'):
                    device_stat = {
                        'device': parts[0],
                        'raw_line': line
                    }
                    if len(parts) > 1:
                        try:
                            device_stat['tps'] = float(parts[1])
                        except ValueError:
                            pass
                    self.data['iostat'].append(device_stat)

    def parse_top(self):
        """Parse top command output for process information."""
        top_file = self._find_file('sos_commands/process/top*')

        if not top_file:
            return

        try:
            with open(top_file, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
        except Exception as e:
            print(f"Warning: Could not read {top_file}: {e}")
            return

        # Parse top processes (limit to top 10)
        in_process_section = False
        process_count = 0
        max_processes = 10

        for line in content.split('\n'):
            if 'PID' in line and 'USER' in line and 'COMMAND' in line:
                in_process_section = True
                continue

            if in_process_section and line.strip() and process_count < max_processes:
                parts = line.split()
                if parts and parts[0].isdigit():
                    process = {
                        'pid': parts[0],
                        'user': parts[1],
                        'raw_line': line
                    }
                    # Try to extract CPU and memory
                    if len(parts) > 8:
                        try:
                            process['cpu'] = parts[8]
                            process['mem'] = parts[9]
                        except:
                            pass

                    self.data['top_processes'].append(process)
                    process_count += 1

    def parse_ps(self):
        """Parse ps command output."""
        # ps output is already captured in top_processes, but we can get more detailed info
        ps_file = self._find_file('sos_commands/process/ps_auxwww*')

        if not ps_file:
            return

        # Just note that we have ps data available
        self.data['ps_available'] = True

    def parse_sar(self):
        """Parse sar (System Activity Reporter) data if available."""
        sar_files = list(self.sosreport_path.glob('sos_commands/sar/*'))

        if not sar_files:
            return

        self.data['sar_data']['available'] = True
        self.data['sar_data']['files'] = [f.name for f in sar_files]

        # Could parse specific sar data here if needed
        # For now, just note it's available

    def parse_diskstats(self):
        """Parse /proc/diskstats for disk I/O counters."""
        content = self._read_file('proc', 'diskstats')

        if not content:
            return

        for line in content.split('\n'):
            line = line.strip()
            if not line:
                continue

            parts = line.split()
            if len(parts) >= 14:
                # Major/minor device numbers, device name
                device_stat = {
                    'major': parts[0],
                    'minor': parts[1],
                    'device': parts[2],
                    'reads_completed': parts[3],
                    'reads_merged': parts[4],
                    'sectors_read': parts[5],
                    'time_reading': parts[6],
                    'writes_completed': parts[7],
                    'writes_merged': parts[8],
                    'sectors_written': parts[9],
                    'time_writing': parts[10]
                }

                # Only include real disks (not loop or ram devices)
                if not device_stat['device'].startswith(('loop', 'ram')):
                    self.data['disk_stats'].append(device_stat)
