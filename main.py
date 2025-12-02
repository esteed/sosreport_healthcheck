#!/usr/bin/env python3
"""
SOS Report Analyzer - Main Entry Point

This module serves as the main entry point for the SOS report analyzer.
It coordinates the parsing of various SOS report components and generates
an interactive HTML report.
"""

import argparse
import os
import sys
from datetime import datetime
from pathlib import Path

from parsers.storage_parser import StorageParser
from parsers.system_parser import SystemParser
from parsers.network_parser import NetworkParser
from parsers.vxvm_parser import VxVMParser
from parsers.performance_parser import PerformanceParser
from parsers.security_parser import SecurityParser
from parsers.log_parser import LogParser
from parsers.package_parser import PackageParser
from parsers.raid_parser import RaidParser
from parsers.auditd_parser import AuditdParser
from parsers.health_check_parser import HealthCheckParser
from parsers.hardware_parser import HardwareParser
from html_generator import HTMLReportGenerator
from exporters.json_exporter import JSONExporter
from exporters.csv_exporter import CSVExporter
from recommendation_engine import RecommendationEngine


class SOSReportAnalyzer:
    """Main analyzer class that coordinates parsing and report generation."""

    def __init__(self, sosreport_path, output_path=None, export_json=False, export_csv=False):
        """
        Initialize the SOS Report Analyzer.

        Args:
            sosreport_path: Path to the SOS report directory
            output_path: Path for the output HTML file (optional)
            export_json: Export to JSON format
            export_csv: Export to CSV format
        """
        self.sosreport_path = Path(sosreport_path)
        if not self.sosreport_path.exists():
            raise FileNotFoundError(f"SOS report path not found: {sosreport_path}")

        if output_path:
            self.output_path = Path(output_path)
        else:
            # Extract hostname and date from sosreport directory name or parse early
            hostname, sos_date = self._extract_sosreport_info()
            self.output_path = Path("output") / f"sosreport_{hostname}_{sos_date}.html"

        # Ensure we don't overwrite existing files
        self.output_path = self._get_unique_output_path(self.output_path)

        self.export_json = export_json
        self.export_csv = export_csv
        self.data = {}

    def _extract_sosreport_info(self):
        """
        Extract hostname and date from sosreport directory name or contents.

        Returns:
            Tuple of (hostname, date_string)
        """
        import re

        # Try to parse from directory name (format: sosreport-hostname-YYYY-MM-DD-xxxxxx)
        dirname = self.sosreport_path.name
        match = re.match(r'sosreport-([^-]+)-(\d{4})-(\d{2})-(\d{2})', dirname)

        if match:
            hostname = match.group(1)
            date_str = f"{match.group(2)}{match.group(3)}{match.group(4)}"
            return hostname, date_str

        # Fall back to parsing hostname from file
        hostname_file = self.sosreport_path / 'etc' / 'hostname'
        if hostname_file.exists():
            try:
                with open(hostname_file, 'r') as f:
                    hostname = f.read().strip().split('.')[0]  # Get short hostname
            except:
                hostname = 'unknown'
        else:
            hostname = 'unknown'

        # Use current date if can't extract from directory
        date_str = datetime.now().strftime('%Y%m%d')

        return hostname, date_str

    def _get_unique_output_path(self, base_path: Path) -> Path:
        """
        Ensure output path is unique by incrementing counter if file exists.

        Args:
            base_path: Initial desired output path

        Returns:
            Unique path that doesn't exist yet
        """
        if not base_path.exists():
            return base_path

        # File exists, need to increment
        stem = base_path.stem
        suffix = base_path.suffix
        parent = base_path.parent

        counter = 1
        while True:
            new_path = parent / f"{stem}_{counter}{suffix}"
            if not new_path.exists():
                return new_path
            counter += 1

    def validate_sosreport(self):
        """
        Validate that the provided path is a valid SOS report directory.

        Returns:
            bool: True if valid, False otherwise
        """
        # Check for common SOS report indicators
        indicators = [
            "sos_commands",
            "proc",
            "etc",
        ]

        found = any((self.sosreport_path / indicator).exists() for indicator in indicators)

        if not found:
            print(f"Warning: {self.sosreport_path} may not be a valid SOS report directory")
            print("Expected to find directories like: sos_commands/, proc/, etc/")

        return found

    def parse_storage(self):
        """Parse storage-related information."""
        print("Parsing storage configuration...")
        parser = StorageParser(str(self.sosreport_path))
        self.data['storage'] = parser.parse()

    def parse_system(self):
        """Parse system information."""
        print("Parsing system information...")
        parser = SystemParser(str(self.sosreport_path))
        self.data['system'] = parser.parse()

    def parse_network(self):
        """Parse network configuration."""
        print("Parsing network configuration...")
        parser = NetworkParser(str(self.sosreport_path))
        self.data['network'] = parser.parse()

    def parse_vxvm(self):
        """Parse Veritas Volume Manager configuration."""
        print("Parsing VxVM configuration...")
        parser = VxVMParser(str(self.sosreport_path))
        self.data['vxvm'] = parser.parse()

    def parse_performance(self):
        """Parse performance metrics."""
        print("Parsing performance metrics...")
        parser = PerformanceParser(str(self.sosreport_path))
        self.data['performance'] = parser.parse()

    def parse_security(self):
        """Parse security configuration."""
        print("Parsing security configuration...")
        parser = SecurityParser(str(self.sosreport_path))
        self.data['security'] = parser.parse()

    def parse_logs(self):
        """Parse log files for errors and warnings."""
        print("Parsing log files...")
        parser = LogParser(str(self.sosreport_path))
        self.data['logs'] = parser.parse()

    def parse_packages(self):
        """Parse package information."""
        print("Parsing package information...")
        parser = PackageParser(str(self.sosreport_path))
        self.data['packages'] = parser.parse()

    def parse_raid(self):
        """Parse RAID controller information."""
        print("Parsing RAID configuration...")
        parser = RaidParser(str(self.sosreport_path))
        self.data['raid'] = parser.parse()

    def parse_auditd(self):
        """Parse auditd logs and configuration."""
        print("Parsing auditd security logs...")
        parser = AuditdParser(str(self.sosreport_path))
        self.data['auditd'] = parser.parse()

    def parse_health_check(self):
        """Parse health check information (printing, firewall, GRUB, samba)."""
        print("Performing health checks (printing, firewall, GRUB, samba)...")
        parser = HealthCheckParser(str(self.sosreport_path))
        self.data['health_check'] = parser.parse()

    def parse_hardware(self):
        """Parse detailed hardware information."""
        print("Parsing detailed hardware information...")
        parser = HardwareParser(str(self.sosreport_path))
        self.data['hardware'] = parser.parse()

    def generate_report(self):
        """Generate the HTML report."""
        print(f"Generating HTML report: {self.output_path}")

        # Ensure output directory exists
        self.output_path.parent.mkdir(parents=True, exist_ok=True)

        # Generate recommendations
        print("Analyzing data and generating recommendations...")
        engine = RecommendationEngine(self.data)
        recommendations = engine.generate_recommendations()
        health_summary, health_score = engine.generate_health_summary()

        # Add recommendations to data
        self.data['recommendations'] = recommendations
        self.data['health_summary'] = health_summary
        self.data['health_score'] = health_score

        generator = HTMLReportGenerator(self.data, str(self.output_path))
        generator.generate()

        print(f"Report generated successfully: {self.output_path.absolute()}")

    def export_data(self):
        """Export data to JSON and/or CSV formats."""
        if self.export_json:
            json_path = self.output_path.with_suffix('.json')
            print(f"Exporting to JSON: {json_path}")
            exporter = JSONExporter(self.data, str(json_path))
            exporter.export()

        if self.export_csv:
            csv_dir = self.output_path.parent / f"{self.output_path.stem}_csv"
            print(f"Exporting to CSV: {csv_dir}")
            exporter = CSVExporter(self.data, str(csv_dir))
            exporter.export()

    def analyze(self, modules=None):
        """
        Run the complete analysis.

        Args:
            modules: List of specific modules to analyze (None = all modules)
        """
        print(f"Analyzing SOS report: {self.sosreport_path}")
        print("-" * 60)

        # Validate SOS report
        self.validate_sosreport()

        # Store metadata
        self.data['metadata'] = {
            'sosreport_path': str(self.sosreport_path.absolute()),
            'analysis_date': datetime.now().isoformat(),
            'analyzer_version': '3.1.0'
        }

        # Parse different modules
        if modules is None or 'storage' in modules:
            self.parse_storage()

        if modules is None or 'system' in modules:
            self.parse_system()

        if modules is None or 'network' in modules:
            self.parse_network()

        if modules is None or 'vxvm' in modules:
            self.parse_vxvm()

        if modules is None or 'performance' in modules:
            self.parse_performance()

        if modules is None or 'security' in modules:
            self.parse_security()

        if modules is None or 'logs' in modules:
            self.parse_logs()

        if modules is None or 'packages' in modules:
            self.parse_packages()

        if modules is None or 'raid' in modules:
            self.parse_raid()

        if modules is None or 'auditd' in modules:
            self.parse_auditd()

        if modules is None or 'health_check' in modules:
            self.parse_health_check()

        if modules is None or 'hardware' in modules:
            self.parse_hardware()

        # Generate reports and exports
        self.generate_report()
        self.export_data()

        print("-" * 60)
        print("Analysis complete!")


def main():
    """Main function to parse arguments and run the analyzer."""
    parser = argparse.ArgumentParser(
        description="Analyze SOS reports and generate interactive HTML summaries",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s /path/to/sosreport
  %(prog)s /path/to/sosreport --output custom_report.html
  %(prog)s /path/to/sosreport --modules storage,system
        """
    )

    parser.add_argument(
        'sosreport_path',
        help='Path to the SOS report directory'
    )

    parser.add_argument(
        '-o', '--output',
        help='Output HTML file path (default: output/sosreport_TIMESTAMP.html)'
    )

    parser.add_argument(
        '-m', '--modules',
        help='Comma-separated list of modules to analyze (default: all)',
        default=None
    )

    parser.add_argument(
        '--json',
        action='store_true',
        help='Export data to JSON format'
    )

    parser.add_argument(
        '--csv',
        action='store_true',
        help='Export data to CSV format'
    )

    args = parser.parse_args()

    # Parse modules list if provided
    modules = None
    if args.modules:
        modules = [m.strip() for m in args.modules.split(',')]

    try:
        analyzer = SOSReportAnalyzer(
            args.sosreport_path,
            args.output,
            export_json=args.json,
            export_csv=args.csv
        )
        analyzer.analyze(modules=modules)
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
