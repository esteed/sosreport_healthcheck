"""
CSV Exporter Module

Exports SOS report analysis data to CSV format (multiple files).
"""

import csv
from pathlib import Path
from typing import Dict, List, Any


class CSVExporter:
    """Exports analysis data to CSV format."""

    def __init__(self, data: Dict, output_dir: str):
        """
        Initialize the CSV exporter.

        Args:
            data: Complete analysis data dictionary
            output_dir: Directory where CSV files will be saved
        """
        self.data = data
        self.output_dir = Path(output_dir)

    def export(self):
        """Export data to multiple CSV files."""
        # Ensure output directory exists
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Export different sections to separate CSV files
        self._export_system_info()
        self._export_filesystems()
        self._export_lvm_config()
        self._export_network_interfaces()
        self._export_packages()
        self._export_performance_metrics()

        print(f"CSV exports saved to: {self.output_dir.absolute()}")

    def _export_system_info(self):
        """Export system information to CSV."""
        system_data = self.data.get('system', {})

        output_file = self.output_dir / 'system_info.csv'
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Property', 'Value'])

            # Hostname
            writer.writerow(['Hostname', system_data.get('hostname', 'N/A')])

            # OS Info
            os_info = system_data.get('os_info', {})
            for key, value in os_info.items():
                writer.writerow([f'OS: {key}', value])

            # Kernel
            kernel = system_data.get('kernel', {})
            for key, value in kernel.items():
                writer.writerow([f'Kernel: {key}', value])

            # CPU
            cpu = system_data.get('cpu', {})
            for key, value in cpu.items():
                writer.writerow([f'CPU: {key}', value])

            # Memory
            memory = system_data.get('memory', {})
            for key, value in memory.items():
                if isinstance(value, dict):
                    val_str = f"{value.get('value', '')} {value.get('unit', '')}"
                else:
                    val_str = str(value)
                writer.writerow([f'Memory: {key}', val_str])

    def _export_filesystems(self):
        """Export filesystem information to CSV."""
        storage_data = self.data.get('storage', {})
        filesystems = storage_data.get('filesystems', [])

        if not filesystems:
            return

        output_file = self.output_dir / 'filesystems.csv'
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Device', 'Mount Point', 'Type', 'Options', 'Mounted'])

            for fs in filesystems:
                writer.writerow([
                    fs.get('device', 'N/A'),
                    fs.get('mount_point', 'N/A'),
                    fs.get('type', 'N/A'),
                    fs.get('options', 'N/A'),
                    fs.get('is_mounted', False)
                ])

    def _export_lvm_config(self):
        """Export LVM configuration to CSV."""
        storage_data = self.data.get('storage', {})
        lvm_data = storage_data.get('lvm', {})

        # Physical Volumes
        pvs = lvm_data.get('physical_volumes', [])
        if pvs:
            output_file = self.output_dir / 'lvm_physical_volumes.csv'
            with open(output_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['PV Name', 'VG Name', 'Size'])
                for pv in pvs:
                    writer.writerow([
                        pv.get('pv_name', 'N/A'),
                        pv.get('vg_name', 'N/A'),
                        pv.get('size', 'N/A')
                    ])

        # Logical Volumes
        lvs = lvm_data.get('logical_volumes', [])
        if lvs:
            output_file = self.output_dir / 'lvm_logical_volumes.csv'
            with open(output_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['LV Name', 'VG Name', 'Size', 'Devices'])
                for lv in lvs:
                    writer.writerow([
                        lv.get('lv_name', 'N/A'),
                        lv.get('vg_name', 'N/A'),
                        lv.get('size', 'N/A'),
                        lv.get('devices', 'N/A')
                    ])

    def _export_network_interfaces(self):
        """Export network interface information to CSV."""
        network_data = self.data.get('network', {})
        interfaces = network_data.get('interfaces', [])

        if not interfaces:
            return

        output_file = self.output_dir / 'network_interfaces.csv'
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Interface', 'State', 'MAC Address', 'IP Addresses', 'MTU'])

            for iface in interfaces:
                writer.writerow([
                    iface.get('name', 'N/A'),
                    iface.get('state', 'N/A'),
                    iface.get('mac_address', 'N/A'),
                    ', '.join(iface.get('ip_addresses', [])),
                    iface.get('mtu', 'N/A')
                ])

    def _export_packages(self):
        """Export package information to CSV."""
        packages_data = self.data.get('packages', {})

        # Kernel packages
        kernel_packages = packages_data.get('kernel_packages', [])
        if kernel_packages:
            output_file = self.output_dir / 'kernel_packages.csv'
            with open(output_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['Package', 'Running'])
                for pkg in kernel_packages:
                    writer.writerow([
                        pkg.get('package', 'N/A'),
                        pkg.get('running', False)
                    ])

        # Important packages
        important_packages = packages_data.get('important_packages', [])
        if important_packages:
            output_file = self.output_dir / 'important_packages.csv'
            with open(output_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['Name', 'Full Package'])
                for pkg in important_packages:
                    writer.writerow([
                        pkg.get('name', 'N/A'),
                        pkg.get('full_package', 'N/A')
                    ])

    def _export_performance_metrics(self):
        """Export performance metrics to CSV."""
        performance_data = self.data.get('performance', {})

        # Load average
        load_avg = performance_data.get('load_average', {})
        if load_avg:
            output_file = self.output_dir / 'performance_load_average.csv'
            with open(output_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['Metric', 'Value'])
                for key, value in load_avg.items():
                    writer.writerow([key, value])

        # Top processes
        top_processes = performance_data.get('top_processes', [])
        if top_processes:
            output_file = self.output_dir / 'performance_top_processes.csv'
            with open(output_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['PID', 'User', 'CPU%', 'MEM%'])
                for proc in top_processes:
                    writer.writerow([
                        proc.get('pid', 'N/A'),
                        proc.get('user', 'N/A'),
                        proc.get('cpu', 'N/A'),
                        proc.get('mem', 'N/A')
                    ])
