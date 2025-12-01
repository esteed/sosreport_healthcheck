"""
Package Information Parser Module

Analyzes installed packages from SOS reports including RPM packages,
kernel packages, and important system packages.
"""

import re
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime


class PackageParser:
    """Parser for package information in SOS reports."""

    def __init__(self, sosreport_path: str):
        """
        Initialize the package parser.

        Args:
            sosreport_path: Path to the SOS report directory
        """
        self.sosreport_path = Path(sosreport_path)
        self.data = {
            'total_packages': 0,
            'kernel_packages': [],
            'important_packages': [],
            'recently_updated': [],
            'updates_available': [],
            'package_manager': None
        }

    def parse(self) -> Dict:
        """
        Main parsing function for package information.

        Returns:
            Dictionary containing all parsed package information
        """
        self.detect_package_manager()
        self.parse_rpm_packages()
        self.parse_kernel_packages()
        self.parse_important_packages()
        self.check_updates()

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

    def detect_package_manager(self):
        """Detect which package manager is in use."""
        # Check for RPM-based systems
        rpm_file = self._find_file('sos_commands/rpm/*')
        dnf_file = self._find_file('sos_commands/dnf/*')
        yum_file = self._find_file('sos_commands/yum/*')

        if dnf_file:
            self.data['package_manager'] = 'dnf'
        elif yum_file:
            self.data['package_manager'] = 'yum'
        elif rpm_file:
            self.data['package_manager'] = 'rpm'

    def parse_rpm_packages(self):
        """Parse RPM package list."""
        # Look for installed-rpms file (symlink in root) or rpm -qa output
        installed_rpms = self._read_file('installed-rpms')

        if not installed_rpms:
            # Try sos_commands/rpm directory
            rpm_qa_file = self._find_file('sos_commands/rpm/*rpm*qa*')
            if rpm_qa_file:
                try:
                    with open(rpm_qa_file, 'r', encoding='utf-8', errors='ignore') as f:
                        installed_rpms = f.read()
                except Exception as e:
                    print(f"Warning: Could not read {rpm_qa_file}: {e}")

        if not installed_rpms:
            return

        lines = installed_rpms.split('\n')
        self.data['total_packages'] = len([l for l in lines if l.strip()])

        # Parse for recently installed/updated packages
        # Format example: "package-name-version-release.arch INSTALLTIME:date"
        for line in lines:
            if not line.strip():
                continue

            # Try to extract install time if available
            if 'INSTALLTIME' in line or 'installtime' in line:
                parts = line.split()
                if len(parts) >= 2:
                    package_name = parts[0]
                    # Try to find timestamp
                    timestamp_match = re.search(r'(\d{10,})', line)
                    if timestamp_match:
                        try:
                            install_time = datetime.fromtimestamp(int(timestamp_match.group(1)))
                            # If installed in last 30 days
                            if (datetime.now() - install_time).days <= 30:
                                self.data['recently_updated'].append({
                                    'package': package_name,
                                    'install_date': install_time.strftime('%Y-%m-%d'),
                                    'days_ago': (datetime.now() - install_time).days
                                })
                        except:
                            pass

        # Sort recently updated by days ago
        self.data['recently_updated'].sort(key=lambda x: x['days_ago'])
        # Limit to 20 most recent
        self.data['recently_updated'] = self.data['recently_updated'][:20]

    def parse_kernel_packages(self):
        """Parse installed kernel packages."""
        # Get running kernel
        running_kernel = None
        uname_content = self._read_file('sos_commands', 'kernel', 'uname_-a')
        if uname_content:
            match = re.search(r'(\d+\.\d+\.\d+[-\w.]*)', uname_content)
            if match:
                running_kernel = match.group(1)

        # Get installed kernels
        installed_rpms = self._read_file('installed-rpms')
        if not installed_rpms:
            rpm_qa_file = self._find_file('sos_commands/rpm/*rpm*qa*')
            if rpm_qa_file:
                try:
                    with open(rpm_qa_file, 'r', encoding='utf-8', errors='ignore') as f:
                        installed_rpms = f.read()
                except Exception as e:
                    print(f"Warning: Could not read {rpm_qa_file}: {e}")

        if installed_rpms:
            for line in installed_rpms.split('\n'):
                if line.startswith('kernel-') or line.startswith('kernel-uek-'):
                    # Extract kernel version from package name
                    parts = line.split()
                    if parts:
                        package_name = parts[0]
                        is_running = False

                        if running_kernel:
                            is_running = running_kernel in package_name

                        self.data['kernel_packages'].append({
                            'package': package_name,
                            'running': is_running
                        })

    def parse_important_packages(self):
        """Parse versions of important system packages."""
        important_package_names = [
            'systemd',
            'glibc',
            'openssl',
            'openssh',
            'selinux-policy',
            'firewalld',
            'lvm2',
            'device-mapper',
            'python3',
            'perl'
        ]

        installed_rpms = self._read_file('installed-rpms')
        if not installed_rpms:
            rpm_qa_file = self._find_file('sos_commands/rpm/*rpm*qa*')
            if rpm_qa_file:
                try:
                    with open(rpm_qa_file, 'r', encoding='utf-8', errors='ignore') as f:
                        installed_rpms = f.read()
                except Exception as e:
                    print(f"Warning: Could not read {rpm_qa_file}: {e}")

        if not installed_rpms:
            return

        for package_name in important_package_names:
            for line in installed_rpms.split('\n'):
                if line.startswith(package_name + '-') or line.startswith(package_name + '0-'):
                    parts = line.split()
                    if parts:
                        self.data['important_packages'].append({
                            'name': package_name,
                            'full_package': parts[0]
                        })
                    break

    def check_updates(self):
        """Check for available package updates."""
        # Try to find yum/dnf check-update output
        check_update_file = self._find_file('sos_commands/yum/*check-update*')
        if not check_update_file:
            check_update_file = self._find_file('sos_commands/dnf/*check-update*')

        if not check_update_file:
            return

        try:
            with open(check_update_file, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
        except Exception as e:
            print(f"Warning: Could not read {check_update_file}: {e}")
            return

        # Parse update list
        for line in content.split('\n'):
            line = line.strip()
            if not line or line.startswith('Last metadata') or line.startswith('Loaded plugins'):
                continue

            # Package update lines typically have package name, version, and repo
            parts = line.split()
            if len(parts) >= 3 and '.' in parts[0]:  # Package name usually has .arch
                self.data['updates_available'].append({
                    'package': parts[0],
                    'version': parts[1],
                    'repository': parts[2] if len(parts) > 2 else 'unknown'
                })

        # Limit to first 50 updates
        self.data['updates_available'] = self.data['updates_available'][:50]
