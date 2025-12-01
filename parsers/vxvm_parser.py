"""
Veritas Volume Manager (VxVM) Parser Module

Analyzes VxVM configuration from SOS reports including disk groups,
volumes, subdisks, plexes, and disk media.
"""

import re
from pathlib import Path
from typing import Dict, List, Optional


class VxVMParser:
    """Parser for Veritas Volume Manager configuration in SOS reports."""

    def __init__(self, sosreport_path: str):
        """
        Initialize the VxVM parser.

        Args:
            sosreport_path: Path to the SOS report directory
        """
        self.sosreport_path = Path(sosreport_path)
        self.data = {
            'disk_groups': [],
            'volumes': [],
            'subdisks': [],
            'plexes': [],
            'disks': [],
            'available': False
        }

    def parse(self) -> Dict:
        """
        Main parsing function for VxVM information.

        Returns:
            Dictionary containing all parsed VxVM information
        """
        # Check if VxVM is installed
        if not self._check_vxvm_available():
            return self.data

        self.data['available'] = True
        self.parse_disk_groups()
        self.parse_volumes()
        self.parse_disks()
        self.parse_subdisks()
        self.parse_plexes()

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

    def _check_vxvm_available(self) -> bool:
        """
        Check if VxVM commands are available in the SOS report.

        Returns:
            True if VxVM is available, False otherwise
        """
        # Check for VxVM command directories
        vxvm_dirs = [
            self.sosreport_path / 'sos_commands' / 'vxvm',
            self.sosreport_path / 'sos_commands' / 'veritas'
        ]

        for vxvm_dir in vxvm_dirs:
            if vxvm_dir.exists():
                return True

        # Check if vxdisk or vxprint commands exist in output
        vxdisk_file = self._find_file('sos_commands/*/vxdisk*')
        vxprint_file = self._find_file('sos_commands/*/vxprint*')

        return vxdisk_file is not None or vxprint_file is not None

    def parse_disk_groups(self):
        """Parse VxVM disk groups."""
        # Try to find vxdg list output
        vxdg_file = self._find_file('sos_commands/*/vxdg*list*')

        if not vxdg_file:
            # Try vxprint -g output which shows groups
            vxprint_file = self._find_file('sos_commands/*/vxprint*')
            if vxprint_file:
                content = self._read_file_from_path(vxprint_file)
                if content:
                    self._parse_vxprint_for_groups(content)
            return

        content = self._read_file_from_path(vxdg_file)
        if not content:
            return

        for line in content.split('\n'):
            line = line.strip()
            if not line or line.startswith('NAME'):
                continue

            # Parse disk group line
            parts = line.split()
            if parts:
                dg = {
                    'name': parts[0],
                    'raw_line': line
                }
                if len(parts) > 1:
                    dg['state'] = parts[1]
                if len(parts) > 2:
                    dg['id'] = parts[2]

                self.data['disk_groups'].append(dg)

    def parse_volumes(self):
        """Parse VxVM volumes."""
        # Try to find vxprint -v output
        vxprint_file = self._find_file('sos_commands/*/vxprint*')

        if not vxprint_file:
            return

        content = self._read_file_from_path(vxprint_file)
        if not content:
            return

        for line in content.split('\n'):
            line = line.strip()
            if not line:
                continue

            # Look for volume lines (typically start with 'v')
            parts = line.split()
            if parts and parts[0] == 'v':
                volume = {
                    'name': parts[1] if len(parts) > 1 else 'unknown',
                    'raw_line': line
                }
                if len(parts) > 2:
                    volume['disk_group'] = parts[2] if parts[2] != '-' else None
                if len(parts) > 3:
                    volume['state'] = parts[3]
                if len(parts) > 4:
                    volume['type'] = parts[4]
                if len(parts) > 5:
                    volume['size'] = parts[5]

                self.data['volumes'].append(volume)

    def parse_disks(self):
        """Parse VxVM disk information."""
        # Try to find vxdisk list output
        vxdisk_file = self._find_file('sos_commands/*/vxdisk*list*')

        if not vxdisk_file:
            return

        content = self._read_file_from_path(vxdisk_file)
        if not content:
            return

        for line in content.split('\n'):
            line = line.strip()
            if not line or line.startswith('DEVICE') or line.startswith('Device'):
                continue

            # Parse disk line
            parts = line.split()
            if parts:
                disk = {
                    'device': parts[0],
                    'raw_line': line
                }
                if len(parts) > 1:
                    disk['type'] = parts[1]
                if len(parts) > 2:
                    disk['disk_name'] = parts[2]
                if len(parts) > 3:
                    disk['group'] = parts[3]
                if len(parts) > 4:
                    disk['status'] = parts[4]

                self.data['disks'].append(disk)

    def parse_subdisks(self):
        """Parse VxVM subdisk information."""
        # Subdisks are usually in vxprint output
        vxprint_file = self._find_file('sos_commands/*/vxprint*')

        if not vxprint_file:
            return

        content = self._read_file_from_path(vxprint_file)
        if not content:
            return

        for line in content.split('\n'):
            line = line.strip()
            if not line:
                continue

            # Look for subdisk lines (typically start with 'sd')
            parts = line.split()
            if parts and parts[0] == 'sd':
                subdisk = {
                    'name': parts[1] if len(parts) > 1 else 'unknown',
                    'raw_line': line
                }
                if len(parts) > 2:
                    subdisk['disk'] = parts[2]
                if len(parts) > 3:
                    subdisk['disk_offset'] = parts[3]
                if len(parts) > 4:
                    subdisk['length'] = parts[4]
                if len(parts) > 5:
                    subdisk['plex'] = parts[5]

                self.data['subdisks'].append(subdisk)

    def parse_plexes(self):
        """Parse VxVM plex information."""
        # Plexes are usually in vxprint output
        vxprint_file = self._find_file('sos_commands/*/vxprint*')

        if not vxprint_file:
            return

        content = self._read_file_from_path(vxprint_file)
        if not content:
            return

        for line in content.split('\n'):
            line = line.strip()
            if not line:
                continue

            # Look for plex lines (typically start with 'pl')
            parts = line.split()
            if parts and parts[0] == 'pl':
                plex = {
                    'name': parts[1] if len(parts) > 1 else 'unknown',
                    'raw_line': line
                }
                if len(parts) > 2:
                    plex['volume'] = parts[2]
                if len(parts) > 3:
                    plex['state'] = parts[3]
                if len(parts) > 4:
                    plex['type'] = parts[4]
                if len(parts) > 5:
                    plex['length'] = parts[5]

                self.data['plexes'].append(plex)

    def _read_file_from_path(self, filepath: Path) -> Optional[str]:
        """
        Read a file from a Path object.

        Args:
            filepath: Path object

        Returns:
            File contents as string, or None if file doesn't exist
        """
        if filepath.exists() and filepath.is_file():
            try:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    return f.read()
            except Exception as e:
                print(f"Warning: Could not read {filepath}: {e}")
        return None

    def _parse_vxprint_for_groups(self, content: str):
        """
        Parse disk group information from vxprint output.

        Args:
            content: vxprint command output
        """
        # Look for lines that indicate disk groups
        # Format varies, but typically: "dg groupname dgid ... "
        for line in content.split('\n'):
            line = line.strip()
            if not line:
                continue

            parts = line.split()
            if parts and parts[0] == 'dg':
                dg = {
                    'name': parts[1] if len(parts) > 1 else 'unknown',
                    'raw_line': line
                }
                if len(parts) > 2:
                    dg['id'] = parts[2]

                # Check if already added
                if not any(d['name'] == dg['name'] for d in self.data['disk_groups']):
                    self.data['disk_groups'].append(dg)
