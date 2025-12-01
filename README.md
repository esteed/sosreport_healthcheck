# SOS Report Analyzer for Oracle Linux

A comprehensive tool for parsing and analyzing SOS reports from Oracle Linux systems, generating interactive HTML summaries with detailed system information, hardware inventories, and health checks.

## Overview

This project provides automated analysis of SOS reports, extracting and organizing critical system information into an easy-to-navigate HTML report. It analyzes storage configuration, system resources, network settings, hardware details, security posture, and performs comprehensive health checks including printing, firewall, bootloader, and file sharing configurations.

## Features

- **Storage Analysis**: Complete storage layout analysis including:
  - Filesystem mount points and types
  - Block device hierarchy
  - Volume manager configurations (LVM, Veritas VxVM)
  - ZFS pool and dataset information
  - Device mapper and multipath configurations
  - Disk partition layouts
  - Hardware and software RAID with health status monitoring
  - MDRAID health detection (healthy, degraded, failed, rebuilding)

- **Network Configuration**: Comprehensive network analysis including:
  - Network interfaces with IP addresses and status
  - Routing tables and default gateway
  - DNS configuration (nameservers, search domains)
  - Network bonding and teaming
  - Firewall configuration (firewalld, iptables)

- **Performance Metrics**: System performance analysis including:
  - Load average (1, 5, 15 minute averages)
  - Top CPU and memory consuming processes
  - VM statistics and I/O statistics
  - Disk I/O counters

- **Security Configuration**: Security posture analysis including:
  - SELinux status, mode, and policy
  - SSH configuration and security issues
  - Firewall rules and zones
  - Sudo configuration
  - User account analysis (privileged users, locked accounts)
  - PAM configuration

- **Log Analysis**: Automated log file analysis including:
  - System error and warning detection with detailed explanations
  - Kernel panic and OOM detection
  - Error pattern categorization
  - Summary statistics
  - Clickable entries with severity-based explanations (20+ error types)
  - Source tracking (messages, journal, dmesg)

- **Hardware Details** (NEW in v3.0): Physical server hardware inventory using dmidecode and lshw:
  - System manufacturer, model, serial numbers, and UUID
  - BIOS vendor, version, and release date
  - Processor details: socket, model, cores, threads, speeds
  - Memory configuration: per-DIMM details with size, type, speed, manufacturer
  - Storage controllers and RAID adapters
  - PCI device inventory

- **System Health Checks** (NEW in v3.0): Comprehensive configuration audits:
  - **Printing (CUPS)**: Printer configuration, status, and connectivity issues
  - **Firewall**: Full analysis of firewalld zones, services, ports, and nftables rules
  - **GRUB Bootloader**: Configuration review with kernel parameter analysis
  - **Samba/SMB**: Share configuration, security settings, and issue detection
  - Automated issue severity classification (high/medium/low/info)
  - Security vulnerability detection (weak crypto, disabled firewalls, etc.)

- **Security Audit** (Enhanced): Advanced security analysis including:
  - **Auditd logs**: Failed logins, privilege escalations, file access denials
  - Concern level determination (low/medium/high)
  - SELinux denials and policy violations
  - Pattern detection for brute-force attacks
  - User modification tracking

- **Package Management**: Installed package analysis including:
  - Total package count
  - Kernel package inventory with running kernel identification
  - Important system package versions
  - Recently updated packages
  - Available updates

- **Export Formats**:
  - Interactive HTML reports with navigation
  - JSON export (complete data structure)
  - CSV export (multiple files for different data categories)

- **Modular Architecture**: Easy to extend with new parsers
- **Comprehensive Documentation**: Auto-generated documentation of findings

## Project Structure

```
sosreport/
├── parsers/                     # Parsing modules for different SOS report components
│   ├── __init__.py
│   ├── storage_parser.py       # Storage and filesystem analysis
│   ├── system_parser.py        # System information (CPU, memory, OS)
│   ├── network_parser.py       # Network configuration
│   ├── vxvm_parser.py          # Veritas Volume Manager
│   ├── performance_parser.py   # Performance metrics (load, processes, I/O)
│   ├── security_parser.py      # SELinux, SSH, sudo, users
│   ├── log_parser.py           # Log analysis with explanations
│   ├── package_parser.py       # RPM package inventory
│   ├── raid_parser.py          # RAID configuration and health
│   ├── auditd_parser.py        # Auditd security logs
│   ├── health_check_parser.py  # NEW: Printing, firewall, GRUB, Samba
│   └── hardware_parser.py      # NEW: Hardware inventory (dmidecode, lshw)
├── exporters/                  # Export functionality
│   ├── json_exporter.py        # JSON export
│   └── csv_exporter.py         # CSV export
├── utils/                      # Utility functions
│   ├── __init__.py
│   └── file_reader.py         # File reading and parsing utilities
├── test_data/                  # Sample SOS reports for testing
├── output/                     # Generated HTML reports
├── main.py                    # Main entry point (309 lines)
├── html_generator.py          # HTML report generation (1,486 lines)
├── requirements.txt           # Python dependencies
└── README.md                 # This file
```

## Modules

### Storage Parser (`parsers/storage_parser.py`)

Analyzes storage configuration from SOS report files including:
- `/etc/fstab` - Filesystem table
- `/proc/mounts` - Currently mounted filesystems
- `lsblk` output - Block device information
- `df` output - Disk space usage
- `pvs`, `vvs`, `lvs` - LVM configuration
- `zfs list`, `zpool status` - ZFS configuration
- Device mapper information

**Key Functions**:
- `parse_fstab()` - Parse filesystem table
- `parse_mounts()` - Parse current mounts
- `parse_block_devices()` - Parse block device hierarchy
- `correlate_storage()` - Link filesystems to underlying devices

### System Parser (`parsers/system_parser.py`)

Extracts general system information:
- OS version and kernel
- CPU information
- Memory configuration
- Hostname and system identifiers

### Hardware Parser (`parsers/hardware_parser.py`) - NEW in v3.0

Provides detailed physical hardware inventory:
- **dmidecode parsing**: System info, BIOS, processors, memory DIMMs, chassis
- **lshw parsing**: PCI devices, storage controllers
- **Key Functions**:
  - `parse_dmidecode()` - Extract SMBIOS/DMI data
  - `parse_lshw()` - Parse hardware lister output

### Network Parser (`parsers/network_parser.py`)

Analyzes network configuration:
- Network interfaces with IP addresses
- Routing tables and DNS configuration
- Network bonding and teaming
- Basic firewall status (enhanced by health_check_parser)

### VxVM Parser (`parsers/vxvm_parser.py`)

Handles Veritas Volume Manager configurations:
- **Disk groups**: vxdg commands
- **Volumes**: vxprint output
- **Plexes and subdisks**: Volume structure
- **Physical disks**: Device mapping

### Performance Parser (`parsers/performance_parser.py`)

Collects performance metrics:
- Load average (1, 5, 15 minute)
- Top CPU and memory consuming processes
- vmstat and iostat statistics
- Disk I/O counters

### Security Parser (`parsers/security_parser.py`)

Reviews security configuration:
- SELinux status, mode, and policy
- SSH configuration and security issues
- Sudo rules and configurations
- User account analysis
- PAM configuration

### Log Parser (`parsers/log_parser.py`)

Analyzes system logs with detailed explanations:
- /var/log/messages parsing
- journalctl output
- dmesg/kernel logs
- **20+ error types** with explanations (OOM, panics, filesystem errors, etc.)
- Severity classification (critical, error, warning)

### Package Parser (`parsers/package_parser.py`)

Manages package information:
- RPM package listing
- Kernel package inventory
- Recently updated packages
- Available updates detection

### RAID Parser (`parsers/raid_parser.py`)

Monitors RAID configurations:
- **Software RAID (mdadm)**: Health status detection (healthy, degraded, failed, rebuilding)
- **Hardware RAID**: LSI MegaRAID, HP SmartArray, Dell PERC, Adaptec
- Component status parsing
- Rebuild progress tracking

### Auditd Parser (`parsers/auditd_parser.py`)

Analyzes audit logs for security:
- Failed login attempts
- Privilege escalation failures
- File access denials
- SELinux AVC denials
- **Concern level determination** (low/medium/high)
- Pattern analysis for attacks

### Health Check Parser (`parsers/health_check_parser.py`) - NEW in v3.0

Performs comprehensive configuration audits:
- **Printing (CUPS)**: Printer status, connectivity, configuration issues
- **Firewall**: firewalld zones analysis, nftables rules, security gaps
- **GRUB Bootloader**: Configuration review, kernel parameter validation
- **Samba/SMB**: Share configuration, security settings, weak crypto detection
- **Key Functions**:
  - `parse_printing()` - CUPS analysis
  - `parse_firewall()` - Firewall configuration
  - `parse_grub()` - Bootloader review
  - `parse_samba()` - File sharing audit

### HTML Generator (`html_generator.py`)

Creates interactive HTML reports with:
- Navigation sidebar for quick access to sections
- Clickable links between related components
- Responsive design for different screen sizes
- Color-coded status indicators

## Installation

```bash
# Clone or navigate to the project directory
cd sosreport

# Install dependencies
pip install -r requirements.txt
```

## Usage

### Basic Usage

```bash
# Analyze a SOS report directory (all modules)
python main.py /path/to/sosreport

# Specify output location
python main.py /path/to/sosreport --output /path/to/output.html
```

### Export Formats

```bash
# Export to JSON format
python main.py /path/to/sosreport --json

# Export to CSV format
python main.py /path/to/sosreport --csv

# Export to all formats
python main.py /path/to/sosreport --json --csv
```

### Analyzing Specific Components

```bash
# Only analyze storage
python main.py /path/to/sosreport --modules storage

# Analyze multiple specific modules
python main.py /path/to/sosreport --modules storage,system,network

# Available modules: storage, system, network, vxvm, performance, security,
#                    logs, packages, raid, auditd, health_check, hardware
```

## SOS Report File Locations

The analyzer looks for common SOS report files in standard locations:

- **Storage**: `sos_commands/filesys/`, `sos_commands/devicemapper/`, `sos_commands/lvm2/`, `sos_commands/block/`
- **System**: `proc/cpuinfo`, `proc/meminfo`, `etc/os-release`
- **Network**: `sos_commands/networking/`, `etc/sysconfig/network-scripts/`
- **ZFS**: `sos_commands/zfs/` (if available)

## Output Format

The generated HTML report includes **11 comprehensive sections**:

1. **Executive Summary**: Quick overview of system configuration
2. **System Information**: CPU, memory, OS details, kernel version
3. **Hardware Details** (NEW): Physical server inventory
   - System manufacturer, model, serial, UUID
   - BIOS information
   - Processor topology (cores, threads, speeds)
   - Memory DIMMs (per-slot configuration)
   - Storage controllers
4. **Storage Configuration**:
   - Filesystem table with mount points, types, and usage
   - RAID configuration with health status
   - LVM/VxVM/ZFS configurations
   - Block device hierarchy
5. **Network Configuration**: Interfaces, IP addresses, routing, DNS, bonding
6. **Performance Metrics**: Load average, top processes, I/O statistics
7. **Security Configuration**: SELinux, SSH, sudo, firewall, user accounts
8. **Auditd Security Analysis**: Audit logs with concern levels
9. **System Health Checks** (NEW):
   - Printing (CUPS) configuration
   - Firewall zones and rules
   - GRUB bootloader settings
   - Samba/SMB shares
10. **Log Analysis**: Errors, warnings, critical events with explanations
11. **Package Information**: Installed packages, kernels, updates

## Development

### Adding a New Parser

1. Create a new file in `parsers/` directory
2. Implement parsing functions for specific SOS report files
3. Return structured data (dictionaries/lists)
4. Update `main.py` to import and use the new parser
5. Update HTML generator to display the new data

### Example Parser Structure

```python
class ExampleParser:
    def __init__(self, sosreport_path):
        self.sosreport_path = sosreport_path

    def parse(self):
        """Main parsing function"""
        data = {}
        # Parsing logic here
        return data

    def _parse_specific_file(self, filepath):
        """Helper function for specific file"""
        pass
```

## Contributing

When adding new features:
1. Update relevant parser modules
2. Add corresponding HTML template sections
3. Update this README with new functionality
4. Add example usage if applicable

## Requirements

- Python 3.6+
- No external dependencies (uses Python standard library only)

## License

TBD

## Sample Output

The analyzer has been tested with real Oracle Linux 9.6 SOS reports. Example output includes:

### Storage Analysis
- **Filesystems**: `/dev/mapper/ol_vbox-root` (xfs) mounted at `/`, UUID-based device mounted at `/boot`
- **LVM Configuration**:
  - Physical Volume: `/dev/sda2` (49GB) in volume group `ol_vbox`
  - Logical Volume: `root` (49GB) using `/dev/sda2`
  - Device paths: `/dev/ol_vbox/root`, `/dev/mapper/ol_vbox-root`
- **Block Devices**: Shows full hierarchy from disk → partition → LVM
- **Disk Usage**: Color-coded utilization percentages

### System Information
- Operating System: Oracle Linux Server 9.6
- Kernel: 5.15.0-313.189.5.2.el9uek.x86_64
- CPU: Multi-core detection with physical CPU counting
- Memory: Total, free, and available memory in kB

## Testing

A sample SOS report is included in `test_data/` for testing purposes:

```bash
# Validate checksum
cd test_data
sha256sum -c sosreport-*.sha256

# Run analysis
cd ..
./main.py test_data/sosreport-tinker9-2025-11-30-myntvwx --output output/report.html
```

## Version History

### v3.1 - Current Release (Intelligent Recommendations)

**NEW in v3.1:**
- ✅ **Remediation Recommendation Engine**: Automated analysis with prioritized fix suggestions
  - Critical, Medium, and Info priority levels
  - Specific remediation commands for each detected issue
  - Impact assessments explaining why each issue matters
  - Health score (0-100) with visual color-coded indicator
- ✅ **Enhanced Executive Summary**: Narrative health assessment in paragraph form
  - System health summary highlighting most critical issues first
  - Top 10 critical and medium recommendations enumerated
  - Color-coded health score circle (excellent/good/fair/poor)
- ✅ **System Name in Navigation**: Hostname displayed in ALL CAPS instead of "Navigation"
  - Short hostname extracted from FQDN (e.g., "MVS-ORPD-01" from "MVS-ORPD-01.mayvl.local")
- ✅ **Branding Logo**: Professional logo displayed at bottom of navigation sidebar
  - Centered placement with subtle hover effect
  - Uses branding/NewVaske.png
- ✅ **Restructured Report Layout**: Recommendations-first approach
  - Executive Summary → Recommendations → Detailed Technical Sections
  - Focus on actionable insights before diving into technical details

### v3.0 - Hardware & Health Checks

**NEW Features:**
- ✅ **Hardware Parser**: Complete physical server inventory using dmidecode and lshw
  - System/BIOS information, processor topology, memory DIMMs, storage controllers
- ✅ **Health Check Parser**: Comprehensive configuration audits
  - CUPS printing configuration and issue detection
  - Firewall zone analysis (firewalld + nftables)
  - GRUB bootloader configuration review
  - Samba/SMB share auditing with security checks
- ✅ **Enhanced Log Parser**: 20+ error types with detailed explanations
- ✅ **Enhanced RAID Parser**: MDRAID health status (healthy/degraded/failed/rebuilding)
- ✅ **Auditd Parser**: Security audit log analysis with concern levels
- ✅ **Interactive HTML**: Expandable log entries with explanations
- ✅ **Issue Severity**: Automatic classification (high/medium/low/info)

### v2.0 - Extended Analysis

- ✅ Network configuration parsing
- ✅ Hardware RAID controller detection (LSI, HP, Dell, Adaptec)
- ✅ Performance metrics analysis
- ✅ Security configuration review
- ✅ Log file analysis for errors and warnings
- ✅ Package and RPM analysis
- ✅ Export to JSON format
- ✅ Export to CSV format
- ✅ Veritas Volume Manager (VxVM) support

### v1.0 - Initial Release

- ✅ Storage configuration parsing (LVM, ZFS, filesystems)
- ✅ System information extraction
- ✅ Interactive HTML report generation

## Tested Platforms

Successfully tested with SOS reports from:
- ✅ Oracle Linux 7, 8, 9 (UEK and RHCK kernels)
- ✅ Red Hat Enterprise Linux (RHEL) 7, 8, 9
- ✅ CentOS 7, 8
- ✅ Both virtual machines and physical servers
- ✅ Servers with complex storage (LVM, RAID, multipath, VxVM)
- ✅ Domain-joined servers (Samba/Active Directory)

## Future Enhancements

### Planned for v4.0

**UI/UX Improvements:**
- [x] System name in navigation menu (replace "Navigation" with hostname in caps) - **COMPLETED v3.1**
- [x] Use short hostname instead of FQDN in navigation (e.g., "SERVER01" vs "server01.example.com") - **COMPLETED v3.1**
- [x] Display branding logo (branding/NewVaske.png) centered at bottom of navigation sidebar - **COMPLETED v3.1**
- [ ] Consolidated log entries with expandable tree structure and quantity indicators
- [ ] Convert kernel boot timestamps to date/time format in log analysis
- [ ] Show storage and memory in human-friendly units (MB, GB, TB)

**Performance Analysis:**
- [ ] SAR data analysis with performance bottleneck detection (CPU, memory, I/O)
- [ ] Time-series performance visualization with interactive charts

**Configuration Analysis:**
- [ ] CRON job analysis with visual timeline and overlap detection
- [ ] systemd service health review with dependency analysis
- [ ] Docker/container configuration parsing and security analysis

**Advanced Features:**
- [ ] SOS report comparison tool for configuration drift detection
- [ ] Historical trend analysis with database storage for baseline comparison
- [ ] PDF report generation with professional formatting
- [ ] Machine learning for anomaly detection
- [ ] Remediation recommendation engine with automated fix suggestions

**Code Cleanup:**
- [ ] Remove ZFS support (not prevalent in supported operating systems)

### Under Consideration
- [ ] Kubernetes cluster configuration
- [ ] Email alerting for critical issues
- [ ] Integration with ticketing systems
- [ ] REST API for programmatic access
- [ ] Multi-report fleet analysis
