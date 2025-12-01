"""
Storage Parser Module

Analyzes storage configuration from SOS reports including filesystems,
block devices, volume managers (LVM, VxVM, ZFS), and device mappings.
"""

import os
import re
from pathlib import Path
from typing import Dict, List, Optional


class StorageParser:
    """Parser for storage-related information in SOS reports."""

    def __init__(self, sosreport_path: str):
        """
        Initialize the storage parser.

        Args:
            sosreport_path: Path to the SOS report directory
        """
        self.sosreport_path = Path(sosreport_path)
        self.data = {
            'filesystems': [],
            'mounts': [],
            'block_devices': [],
            'lvm': {
                'physical_volumes': [],
                'volume_groups': [],
                'logical_volumes': []
            },
            'zfs': {
                'pools': [],
                'datasets': []
            },
            'device_mapper': [],
            'disk_usage': [],
            'partitions': []
        }

    def parse(self) -> Dict:
        """
        Main parsing function that coordinates all storage-related parsing.

        Returns:
            Dictionary containing all parsed storage information
        """
        self.parse_fstab()
        self.parse_mounts()
        self.parse_df()
        self.parse_lsblk()
        self.parse_fdisk()
        self.parse_lvm()
        self.parse_zfs()
        self.parse_multipath()

        # Correlate the data to create relationships
        self.correlate_storage()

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

    def parse_fstab(self):
        """Parse /etc/fstab for filesystem configuration."""
        content = self._read_file('etc', 'fstab')
        if not content:
            return

        for line in content.split('\n'):
            line = line.strip()
            # Skip comments and empty lines
            if not line or line.startswith('#'):
                continue

            parts = line.split()
            if len(parts) >= 4:
                filesystem = {
                    'device': parts[0],
                    'mount_point': parts[1],
                    'type': parts[2],
                    'options': parts[3] if len(parts) > 3 else '',
                    'dump': parts[4] if len(parts) > 4 else '0',
                    'pass': parts[5] if len(parts) > 5 else '0',
                    'source': 'fstab'
                }
                self.data['filesystems'].append(filesystem)

    def parse_mounts(self):
        """Parse current mount information from /proc/mounts."""
        content = self._read_file('proc', 'mounts')
        if not content:
            return

        for line in content.split('\n'):
            line = line.strip()
            if not line:
                continue

            parts = line.split()
            if len(parts) >= 4:
                mount = {
                    'device': parts[0],
                    'mount_point': parts[1],
                    'type': parts[2],
                    'options': parts[3],
                    'source': 'proc_mounts'
                }
                self.data['mounts'].append(mount)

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

    def parse_df(self):
        """Parse df output for disk usage information."""
        # Try to find df output files using glob patterns
        df_file = self._find_file('sos_commands/filesys/df*')

        if not df_file:
            return

        content = None
        try:
            with open(df_file, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
        except Exception as e:
            print(f"Warning: Could not read {df_file}: {e}")
            return

        if not content:
            return

        lines = content.split('\n')
        for line in lines[1:]:  # Skip header
            line = line.strip()
            if not line:
                continue

            parts = line.split()
            if len(parts) >= 6:
                usage = {
                    'filesystem': parts[0],
                    'size': parts[1],
                    'used': parts[2],
                    'available': parts[3],
                    'use_percent': parts[4],
                    'mount_point': parts[5]
                }
                self.data['disk_usage'].append(usage)

    def parse_lsblk(self):
        """Parse lsblk output for block device information."""
        # Find lsblk output - prefer the basic one without too many options
        lsblk_file = self._find_file('sos_commands/block/lsblk')

        if not lsblk_file:
            return

        content = None
        try:
            with open(lsblk_file, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
        except Exception as e:
            print(f"Warning: Could not read {lsblk_file}: {e}")
            return

        if not content:
            return

        # Parse lsblk output - handle tree-style format
        lines = content.split('\n')
        for line in lines[1:]:  # Skip header
            if not line.strip():
                continue

            # Parse the tree structure
            # Remove tree characters (├, └, │, ─) to get the device name
            clean_line = line
            for char in ['├', '└', '│', '─', '─']:
                clean_line = clean_line.replace(char, '')

            parts = clean_line.split()
            if parts:
                device = {
                    'name': parts[0],
                    'raw_line': line,
                    'indent_level': len(line) - len(line.lstrip())
                }
                # Try to extract additional fields
                if len(parts) >= 4:
                    device['size'] = parts[3]
                if len(parts) >= 6:
                    device['type'] = parts[5]
                if len(parts) >= 7:
                    device['mountpoint'] = ' '.join(parts[6:])

                self.data['block_devices'].append(device)

    def parse_fdisk(self):
        """Parse fdisk output for partition information."""
        # Look for fdisk output files
        fdisk_dir = self.sosreport_path / 'sos_commands' / 'block'
        if not fdisk_dir.exists():
            return

        for fdisk_file in fdisk_dir.glob('fdisk_-l_*'):
            content = self._read_file('sos_commands', 'block', fdisk_file.name)
            if content:
                self._parse_fdisk_content(content, fdisk_file.name)

    def _parse_fdisk_content(self, content: str, source: str):
        """Parse the content of an fdisk output file."""
        current_disk = None
        for line in content.split('\n'):
            line = line.strip()

            # Detect disk lines
            if line.startswith('Disk /dev/'):
                match = re.match(r'Disk (/dev/\S+):\s*(.*)', line)
                if match:
                    current_disk = match.group(1)

            # Detect partition lines
            elif line.startswith('/dev/'):
                parts = line.split()
                if len(parts) >= 2:
                    partition = {
                        'device': parts[0],
                        'disk': current_disk,
                        'raw_line': line,
                        'source': source
                    }
                    self.data['partitions'].append(partition)

    def parse_lvm(self):
        """Parse LVM configuration (pvs, vgs, lvs)."""
        # Parse physical volumes - find pvs output file
        pvs_file = self._find_file('sos_commands/lvm2/pvs*')
        if pvs_file:
            try:
                with open(pvs_file, 'r', encoding='utf-8', errors='ignore') as f:
                    self._parse_pvs(f.read())
            except Exception as e:
                print(f"Warning: Could not read {pvs_file}: {e}")

        # Parse volume groups - find vgs output file
        vgs_file = self._find_file('sos_commands/lvm2/vgs*')
        if vgs_file:
            try:
                with open(vgs_file, 'r', encoding='utf-8', errors='ignore') as f:
                    self._parse_vgs(f.read())
            except Exception as e:
                print(f"Warning: Could not read {vgs_file}: {e}")

        # Parse logical volumes - find lvs output file
        lvs_file = self._find_file('sos_commands/lvm2/lvs*')
        if lvs_file:
            try:
                with open(lvs_file, 'r', encoding='utf-8', errors='ignore') as f:
                    self._parse_lvs(f.read())
            except Exception as e:
                print(f"Warning: Could not read {lvs_file}: {e}")

    def _parse_pvs(self, content: str):
        """Parse pvs (physical volumes) output."""
        lines = content.split('\n')
        header_found = False
        for line in lines:
            line = line.strip()
            if not line or 'Reloading config files' in line:
                continue

            # Skip until we find the header line
            if 'PV' in line and 'VG' in line:
                header_found = True
                continue

            if not header_found:
                continue

            parts = line.split()
            if parts and parts[0].startswith('/dev'):
                pv = {
                    'pv_name': parts[0],
                    'raw_line': line
                }
                if len(parts) > 1:
                    pv['vg_name'] = parts[1]
                if len(parts) > 4:
                    pv['size'] = parts[4]
                self.data['lvm']['physical_volumes'].append(pv)

    def _parse_vgs(self, content: str):
        """Parse vgs (volume groups) output."""
        lines = content.split('\n')
        header_found = False
        for line in lines:
            line = line.strip()
            if not line or 'Reloading config files' in line:
                continue

            # Skip until we find the header line
            if 'VG' in line:
                header_found = True
                continue

            if not header_found:
                continue

            parts = line.split()
            if parts and not parts[0].startswith('/'):
                vg = {
                    'vg_name': parts[0],
                    'raw_line': line
                }
                self.data['lvm']['volume_groups'].append(vg)

    def _parse_lvs(self, content: str):
        """Parse lvs (logical volumes) output."""
        lines = content.split('\n')
        header_found = False
        for line in lines:
            line = line.strip()
            if not line or 'Reloading config files' in line:
                continue

            # Skip until we find the header line
            if 'LV' in line and 'VG' in line:
                header_found = True
                continue

            if not header_found:
                continue

            parts = line.split()
            if len(parts) >= 2:
                lv = {
                    'lv_name': parts[0],
                    'vg_name': parts[1],
                    'raw_line': line
                }
                # Try to extract size
                if len(parts) >= 4:
                    lv['size'] = parts[3]
                # Try to extract devices (usually in the Devices column)
                for part in parts:
                    if part.startswith('/dev'):
                        lv['devices'] = part
                        break
                self.data['lvm']['logical_volumes'].append(lv)

    def parse_zfs(self):
        """Parse ZFS configuration if available."""
        # Parse ZFS pools
        zpool_content = self._read_file('sos_commands', 'zfs', 'zpool_status')
        if zpool_content:
            self._parse_zpool_status(zpool_content)

        # Parse ZFS datasets
        zfs_list_content = self._read_file('sos_commands', 'zfs', 'zfs_list')
        if zfs_list_content:
            self._parse_zfs_list(zfs_list_content)

    def _parse_zpool_status(self, content: str):
        """Parse zpool status output."""
        current_pool = None
        for line in content.split('\n'):
            # Detect pool name
            if line.strip().startswith('pool:'):
                current_pool = line.split(':')[1].strip()
                pool = {
                    'name': current_pool,
                    'devices': [],
                    'raw_output': ''
                }
                self.data['zfs']['pools'].append(pool)
            elif current_pool and self.data['zfs']['pools']:
                self.data['zfs']['pools'][-1]['raw_output'] += line + '\n'

    def _parse_zfs_list(self, content: str):
        """Parse zfs list output."""
        lines = content.split('\n')
        for line in lines[1:]:  # Skip header
            line = line.strip()
            if not line:
                continue

            parts = line.split()
            if parts:
                dataset = {
                    'name': parts[0],
                    'raw_line': line
                }
                self.data['zfs']['datasets'].append(dataset)

    def parse_multipath(self):
        """Parse multipath configuration."""
        content = self._read_file('sos_commands', 'multipath', 'multipath_-v4_-ll')
        if not content:
            content = self._read_file('sos_commands', 'devicemapper', 'multipath_-ll')

        if content:
            # Store raw multipath output for now
            # More sophisticated parsing can be added later
            self.data['multipath_raw'] = content

    def correlate_storage(self):
        """
        Correlate storage information to create relationships between
        filesystems, block devices, and volume managers.
        """
        # Create a mapping of mount points to devices
        mount_to_device = {}
        for mount in self.data['mounts']:
            mount_to_device[mount['mount_point']] = mount['device']

        # Enhance filesystem data with current mount information
        for fs in self.data['filesystems']:
            if fs['mount_point'] in mount_to_device:
                fs['current_device'] = mount_to_device[fs['mount_point']]
                fs['is_mounted'] = True
            else:
                fs['is_mounted'] = False

        # Link logical volumes to their paths
        for lv in self.data['lvm']['logical_volumes']:
            lv_path = f"/dev/{lv['vg_name']}/{lv['lv_name']}"
            lv_path_alt = f"/dev/mapper/{lv['vg_name']}-{lv['lv_name']}"
            lv['device_paths'] = [lv_path, lv_path_alt]
