"""
Hardware Parser Module

Parses detailed hardware information from physical servers using:
- dmidecode (SMBIOS/DMI data)
- lshw (hardware lister)
"""

import re
from pathlib import Path
from typing import Dict, List, Optional


class HardwareParser:
    """Parser for detailed hardware information in SOS reports."""

    def __init__(self, sosreport_path: str):
        """
        Initialize the hardware parser.

        Args:
            sosreport_path: Path to the SOS report directory
        """
        self.sosreport_path = Path(sosreport_path)
        self.data = {
            'system': {
                'manufacturer': None,
                'product_name': None,
                'serial_number': None,
                'uuid': None
            },
            'bios': {
                'vendor': None,
                'version': None,
                'release_date': None
            },
            'processors': [],
            'memory': {
                'total_slots': 0,
                'populated_slots': 0,
                'total_size': None,
                'devices': []
            },
            'chassis': {
                'type': None,
                'manufacturer': None,
                'serial': None
            },
            'pci_devices': [],
            'storage_controllers': []
        }

    def parse(self) -> Dict:
        """
        Main parsing function for hardware information.

        Returns:
            Dictionary containing all parsed hardware information
        """
        self.parse_dmidecode()
        self.parse_lshw()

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

    def parse_dmidecode(self):
        """Parse dmidecode output for detailed hardware information."""
        # Check both possible locations
        dmidecode_content = self._read_file('sos_commands', 'hardware', 'dmidecode')
        if not dmidecode_content:
            dmidecode_content = self._read_file('dmidecode')

        if not dmidecode_content:
            return

        current_section = None
        current_device = None

        for line in dmidecode_content.split('\n'):
            # Detect section headers
            if line.startswith('Handle '):
                # Save previous device if any
                if current_device and current_section == 'Memory Device':
                    self.data['memory']['devices'].append(current_device)
                elif current_device and current_section == 'Processor Information':
                    self.data['processors'].append(current_device)

                # Check for DMI type in header
                if 'DMI type' in line:
                    dmi_match = re.search(r'DMI type (\d+)', line)
                    if dmi_match:
                        dmi_type = dmi_match.group(1)
                        # Map DMI types to sections
                        type_map = {
                            '0': 'BIOS Information',
                            '1': 'System Information',
                            '3': 'Chassis Information',
                            '4': 'Processor Information',
                            '17': 'Memory Device'
                        }
                        current_section = type_map.get(dmi_type)
                        if current_section in ['Memory Device', 'Processor Information']:
                            current_device = {}
                continue

            # Skip empty lines
            if not line.strip():
                continue

            # Parse section titles
            if not line.startswith('\t'):
                section_name = line.strip()
                # If it's a known section name, update current_section
                if section_name in ['BIOS Information', 'System Information', 'Chassis Information',
                                    'Processor Information', 'Memory Device']:
                    current_section = section_name
                    if current_section in ['Memory Device', 'Processor Information']:
                        current_device = {}
                continue

            # Parse key-value pairs
            if ':' in line:
                line = line.strip()
                key, value = line.split(':', 1)
                key = key.strip()
                value = value.strip()

                if not value or value == 'Not Specified' or value == 'To Be Filled By O.E.M.':
                    continue

                # Parse based on current section
                if current_section == 'System Information':
                    if key == 'Manufacturer':
                        self.data['system']['manufacturer'] = value
                    elif key == 'Product Name':
                        self.data['system']['product_name'] = value
                    elif key == 'Serial Number':
                        self.data['system']['serial_number'] = value
                    elif key == 'UUID':
                        self.data['system']['uuid'] = value

                elif current_section == 'BIOS Information':
                    if key == 'Vendor':
                        self.data['bios']['vendor'] = value
                    elif key == 'Version':
                        self.data['bios']['version'] = value
                    elif key == 'Release Date':
                        self.data['bios']['release_date'] = value

                elif current_section == 'Chassis Information':
                    if key == 'Type':
                        self.data['chassis']['type'] = value
                    elif key == 'Manufacturer':
                        self.data['chassis']['manufacturer'] = value
                    elif key == 'Serial Number':
                        self.data['chassis']['serial'] = value

                elif current_section == 'Processor Information' and current_device is not None:
                    if key == 'Socket Designation':
                        current_device['socket'] = value
                    elif key == 'Version':
                        current_device['model'] = value
                    elif key == 'Max Speed':
                        current_device['max_speed'] = value
                    elif key == 'Current Speed':
                        current_device['current_speed'] = value
                    elif key == 'Core Count':
                        current_device['cores'] = value
                    elif key == 'Thread Count':
                        current_device['threads'] = value
                    elif key == 'Status':
                        current_device['status'] = value

                elif current_section == 'Memory Device' and current_device is not None:
                    if key == 'Locator':
                        current_device['locator'] = value
                    elif key == 'Size':
                        current_device['size'] = value
                        if value != 'No Module Installed':
                            self.data['memory']['populated_slots'] += 1
                    elif key == 'Type':
                        current_device['type'] = value
                    elif key == 'Speed':
                        current_device['speed'] = value
                    elif key == 'Manufacturer':
                        current_device['manufacturer'] = value
                    elif key == 'Serial Number':
                        current_device['serial'] = value
                    elif key == 'Part Number':
                        current_device['part_number'] = value

        # Save last device
        if current_device and current_section == 'Memory Device':
            self.data['memory']['devices'].append(current_device)
        elif current_device and current_section == 'Processor Information':
            self.data['processors'].append(current_device)

        # Calculate memory stats
        self.data['memory']['total_slots'] = len(self.data['memory']['devices'])

    def parse_lshw(self):
        """Parse lshw output for hardware details."""
        lshw_content = self._read_file('sos_commands', 'hardware', 'lshw')
        if not lshw_content:
            return

        # Parse for PCI devices and storage controllers
        current_device = None
        in_device = False

        for line in lshw_content.split('\n'):
            line = line.strip()

            # Detect device entries (lines starting with *)
            if line.startswith('*-'):
                device_type = line.lstrip('*-').split(':')[0].strip()

                # Save previous device
                if current_device:
                    # Categorize device
                    if 'storage' in current_device.get('description', '').lower() or \
                       'raid' in current_device.get('description', '').lower() or \
                       device_type == 'storage':
                        self.data['storage_controllers'].append(current_device)
                    elif current_device.get('bus_info', '').startswith('pci'):
                        self.data['pci_devices'].append(current_device)

                current_device = {'type': device_type}
                in_device = True
                continue

            # Parse device properties
            if in_device and ':' in line:
                key, value = line.split(':', 1)
                key = key.strip()
                value = value.strip()

                if key == 'description':
                    current_device['description'] = value
                elif key == 'product':
                    current_device['product'] = value
                elif key == 'vendor':
                    current_device['vendor'] = value
                elif key == 'physical id':
                    current_device['physical_id'] = value
                elif key == 'bus info':
                    current_device['bus_info'] = value
                elif key == 'version':
                    current_device['version'] = value
                elif key == 'width':
                    current_device['width'] = value
                elif key == 'clock':
                    current_device['clock'] = value
                elif key == 'capabilities':
                    current_device['capabilities'] = value
                elif key == 'configuration':
                    current_device['configuration'] = value

        # Save last device
        if current_device:
            if 'storage' in current_device.get('description', '').lower() or \
               'raid' in current_device.get('description', '').lower():
                self.data['storage_controllers'].append(current_device)
            elif current_device.get('bus_info', '').startswith('pci'):
                self.data['pci_devices'].append(current_device)
