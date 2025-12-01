"""
Hardware RAID Controller Parser Module

Analyzes hardware RAID configuration from SOS reports including
various RAID controller types (HP/Dell/LSI/Adaptec/etc).
"""

import re
from pathlib import Path
from typing import Dict, List, Optional


class RaidParser:
    """Parser for hardware RAID controller information in SOS reports."""

    def __init__(self, sosreport_path: str):
        """
        Initialize the RAID parser.

        Args:
            sosreport_path: Path to the SOS report directory
        """
        self.sosreport_path = Path(sosreport_path)
        self.data = {
            'controllers': [],
            'logical_drives': [],
            'physical_drives': [],
            'software_raid': {
                'md_devices': []
            }
        }

    def parse(self) -> Dict:
        """
        Main parsing function for RAID information.

        Returns:
            Dictionary containing all parsed RAID information
        """
        self.parse_mdadm()  # Software RAID
        self.parse_lsi_megaraid()
        self.parse_hp_smartarray()
        self.parse_dell_perc()
        self.parse_adaptec()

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

    def parse_mdadm(self):
        """Parse Linux software RAID (mdadm) configuration with detailed health analysis."""
        # Check /proc/mdstat
        mdstat_content = self._read_file('proc', 'mdstat')

        if mdstat_content:
            current_device = None
            for line in mdstat_content.split('\n'):
                line = line.strip()
                if not line or line.startswith('Personalities'):
                    continue

                # MD device line: "md0 : active raid1 sda1[0] sdb1[1]"
                if line.startswith('md'):
                    parts = line.split()
                    if len(parts) >= 4:
                        device_name = parts[0]
                        state = parts[2]
                        raid_level = parts[3]
                        components = parts[4:]

                        # Determine health status
                        health = 'healthy'
                        health_reason = 'All components active'

                        if state != 'active':
                            health = 'degraded'
                            health_reason = f'Array state is {state}, not active'

                        # Check for failed/missing components (marked with [F] or missing numbers)
                        failed_components = [c for c in components if '[F]' in c or '(F)' in c]
                        if failed_components:
                            health = 'failed'
                            health_reason = f'Failed components detected: {", ".join(failed_components)}'

                        current_device = {
                            'device': device_name,
                            'state': state,
                            'level': raid_level,
                            'components': components,
                            'health': health,
                            'health_reason': health_reason,
                            'raw_line': line,
                            'component_count': len(components)
                        }
                        self.data['software_raid']['md_devices'].append(current_device)

                # Status line with blocks and rebuild info
                elif current_device and 'blocks' in line:
                    current_device['status_line'] = line

                    # Check for rebuild/resync/recovery
                    if 'recovery' in line.lower():
                        current_device['health'] = 'rebuilding'
                        current_device['health_reason'] = 'Array is recovering'
                        # Extract percentage
                        percent_match = re.search(r'(\d+\.\d+)%', line)
                        if percent_match:
                            current_device['rebuild_percent'] = percent_match.group(1)

                    if 'resync' in line.lower():
                        current_device['health'] = 'resyncing'
                        current_device['health_reason'] = 'Array is resyncing'
                        percent_match = re.search(r'(\d+\.\d+)%', line)
                        if percent_match:
                            current_device['resync_percent'] = percent_match.group(1)

                    # Parse U's and _'s for device status (e.g., [UU] or [U_])
                    status_match = re.search(r'\[([U_]+)\]', line)
                    if status_match:
                        status_str = status_match.group(1)
                        current_device['component_status'] = status_str
                        underscore_count = status_str.count('_')
                        if underscore_count > 0:
                            if current_device['health'] == 'healthy':
                                current_device['health'] = 'degraded'
                            current_device['health_reason'] = f'{underscore_count} component(s) missing or failed'

        # Parse detailed mdadm output
        mdadm_files = list(self.sosreport_path.glob('sos_commands/*/mdadm*detail*'))
        mdadm_files.extend(list(self.sosreport_path.glob('sos_commands/devicemapper/mdadm*')))

        for mdadm_file in mdadm_files:
            try:
                with open(mdadm_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    self._parse_mdadm_detail(content)
            except Exception as e:
                print(f"Warning: Could not read {mdadm_file}: {e}")

    def _parse_mdadm_detail(self, content: str):
        """Parse detailed mdadm --detail output."""
        current_device = None

        for line in content.split('\n'):
            # Detect device section
            if '/dev/md' in line and ':' in line:
                device_match = re.search(r'/dev/(md\d+)', line)
                if device_match:
                    device_name = device_match.group(1)
                    # Find or create device entry
                    current_device = next(
                        (d for d in self.data['software_raid']['md_devices']
                         if d['device'] == device_name),
                        None
                    )
                    if not current_device:
                        current_device = {'device': device_name, 'detailed_info': {}}
                        self.data['software_raid']['md_devices'].append(current_device)

                    if 'detailed_info' not in current_device:
                        current_device['detailed_info'] = {}

            # Parse detailed attributes
            if current_device and ':' in line:
                line = line.strip()
                parts = line.split(':', 1)
                if len(parts) == 2:
                    key = parts[0].strip()
                    value = parts[1].strip()

                    # Store important attributes
                    if key in ['State', 'Raid Level', 'Array Size', 'Used Dev Size',
                               'Raid Devices', 'Total Devices', 'UUID']:
                        current_device['detailed_info'][key] = value

                    # Check for concerning states
                    if key == 'State' and value.lower() != 'clean':
                        if 'health' not in current_device or current_device['health'] == 'healthy':
                            current_device['health'] = 'warning'
                            current_device['health_reason'] = f'Array state is "{value}" (expected "clean")'

    def parse_lsi_megaraid(self):
        """Parse LSI MegaRAID controller information."""
        # Look for MegaCli or storcli output
        megacli_files = list(self.sosreport_path.glob('sos_commands/*/MegaCli*'))
        storcli_files = list(self.sosreport_path.glob('sos_commands/*/storcli*'))

        all_raid_files = megacli_files + storcli_files

        for raid_file in all_raid_files:
            try:
                with open(raid_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
            except Exception as e:
                print(f"Warning: Could not read {raid_file}: {e}")
                continue

            # Parse controller information
            if 'Product Name' in content or 'Controller' in content:
                controller = {
                    'type': 'LSI MegaRAID',
                    'raw_output': content[:500]  # First 500 chars
                }

                # Try to extract product name
                product_match = re.search(r'Product Name\s*:\s*(.+)', content)
                if product_match:
                    controller['model'] = product_match.group(1).strip()

                # Try to extract firmware version
                firmware_match = re.search(r'FW Version\s*:\s*(.+)', content)
                if firmware_match:
                    controller['firmware'] = firmware_match.group(1).strip()

                self.data['controllers'].append(controller)

    def parse_hp_smartarray(self):
        """Parse HP SmartArray controller information."""
        # Look for hpacucli or ssacli output
        hp_files = list(self.sosreport_path.glob('sos_commands/*/hpacucli*'))
        hp_files.extend(list(self.sosreport_path.glob('sos_commands/*/ssacli*')))
        hp_files.extend(list(self.sosreport_path.glob('sos_commands/*/hpssacli*')))

        for hp_file in hp_files:
            try:
                with open(hp_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
            except Exception as e:
                print(f"Warning: Could not read {hp_file}: {e}")
                continue

            # Parse controller information
            if 'Smart Array' in content or 'Controller' in content:
                controller = {
                    'type': 'HP SmartArray',
                    'raw_output': content[:500]  # First 500 chars
                }

                # Try to extract controller model
                model_match = re.search(r'Smart Array ([A-Z0-9]+)', content)
                if model_match:
                    controller['model'] = f"Smart Array {model_match.group(1)}"

                # Try to extract firmware version
                firmware_match = re.search(r'Firmware Version:\s*(.+)', content)
                if firmware_match:
                    controller['firmware'] = firmware_match.group(1).strip()

                self.data['controllers'].append(controller)

                # Parse logical drives
                for line in content.split('\n'):
                    if 'logicaldrive' in line.lower():
                        ld = {
                            'controller_type': 'HP SmartArray',
                            'raw_line': line.strip()
                        }
                        self.data['logical_drives'].append(ld)

    def parse_dell_perc(self):
        """Parse Dell PERC controller information."""
        # Look for perccli or omreport output
        dell_files = list(self.sosreport_path.glob('sos_commands/*/perccli*'))
        dell_files.extend(list(self.sosreport_path.glob('sos_commands/*/omreport*')))

        for dell_file in dell_files:
            try:
                with open(dell_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
            except Exception as e:
                print(f"Warning: Could not read {dell_file}: {e}")
                continue

            # Parse controller information
            if 'PERC' in content or 'Controller' in content:
                controller = {
                    'type': 'Dell PERC',
                    'raw_output': content[:500]  # First 500 chars
                }

                # Try to extract controller model
                model_match = re.search(r'PERC ([A-Z0-9]+)', content)
                if model_match:
                    controller['model'] = f"PERC {model_match.group(1)}"

                # Try to extract firmware version
                firmware_match = re.search(r'FW Package Build:\s*(.+)', content)
                if firmware_match:
                    controller['firmware'] = firmware_match.group(1).strip()

                self.data['controllers'].append(controller)

    def parse_adaptec(self):
        """Parse Adaptec RAID controller information."""
        # Look for arcconf output
        adaptec_files = list(self.sosreport_path.glob('sos_commands/*/arcconf*'))

        for adaptec_file in adaptec_files:
            try:
                with open(adaptec_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
            except Exception as e:
                print(f"Warning: Could not read {adaptec_file}: {e}")
                continue

            # Parse controller information
            if 'Controller Model' in content or 'Adaptec' in content:
                controller = {
                    'type': 'Adaptec',
                    'raw_output': content[:500]  # First 500 chars
                }

                # Try to extract controller model
                model_match = re.search(r'Controller Model\s*:\s*(.+)', content)
                if model_match:
                    controller['model'] = model_match.group(1).strip()

                # Try to extract firmware version
                firmware_match = re.search(r'Firmware Version\s*:\s*(.+)', content)
                if firmware_match:
                    controller['firmware'] = firmware_match.group(1).strip()

                self.data['controllers'].append(controller)
