# SOS Report Analyzer - Files Manifest

## Project Files Overview - v3.0

Total Lines of Python Code: **~6,000+**

## Core Application Files

### Main Entry Point
- **main.py** (309 lines)
  - CLI argument parsing
  - Coordinates all 13 parsers
  - Manages export functionality (JSON, CSV, HTML)
  - Error handling and reporting
  - Module selection support

### HTML Report Generator
- **html_generator.py** (1,486 lines)
  - Generates interactive HTML reports
  - CSS styling and JavaScript
  - All section generators (11 sections)
  - Responsive design implementation
  - Expandable log entries with explanations
  - Health status indicators

## Parser Modules (parsers/)

### Core Parsers (v1.0)
- **storage_parser.py** (400 lines)
  - Filesystems (/etc/fstab, /proc/mounts)
  - Block devices (lsblk)
  - LVM (pvs, vgs, lvs)
  - ZFS (pools, datasets)
  - Partitions (fdisk)
  - Multipath
  - Device correlation

- **system_parser.py** (245 lines)
  - Hostname
  - OS version
  - Kernel information
  - CPU details
  - Memory configuration
  - System uptime

### Extended Parsers (v2.0)
- **network_parser.py** (345 lines)
  - Network interfaces (ip addr)
  - IP addresses (IPv4/IPv6)
  - Routing tables (ip route)
  - DNS configuration
  - Bonding/teaming
  - Firewall (firewalld, iptables)
  - Network scripts

- **vxvm_parser.py** (270 lines)
  - Veritas disk groups
  - Volumes
  - Plexes
  - Subdisks
  - Physical disks
  - VxVM commands (vxdisk, vxprint)

- **performance_parser.py** (280 lines)
  - Load average
  - Top processes
  - vmstat statistics
  - iostat data
  - /proc/diskstats
  - SAR data detection

- **security_parser.py** (260 lines)
  - SELinux configuration
  - Firewall rules
  - SSH configuration
  - Sudo rules
  - User account analysis
  - PAM configuration

- **log_parser.py** (390 lines) - ENHANCED v3.0
  - /var/log/messages parsing with explanations
  - journalctl output analysis
  - dmesg/kernel logs
  - OOM detection with detailed explanations
  - Kernel panic detection
  - Error pattern categorization
  - **20+ error types with severity and explanations**
  - Clickable entries with expandable details

- **package_parser.py** (235 lines)
  - RPM package listing
  - Kernel packages
  - Important package tracking
  - Recently updated packages
  - Available updates
  - Package manager detection

- **raid_parser.py** (354 lines) - ENHANCED v3.0
  - **Software RAID (mdadm) with health monitoring**
  - Health states: healthy, degraded, failed, rebuilding
  - Component status parsing ([UU], [U_])
  - Health reason explanations
  - Rebuild percentage tracking
  - mdadm --detail parsing
  - LSI MegaRAID
  - HP SmartArray
  - Dell PERC
  - Adaptec controllers

- **auditd_parser.py** (273 lines) - v2.0
  - Auditd status and configuration
  - Security event detection
  - Failed login tracking
  - Privilege escalation attempts
  - File access denials
  - SELinux AVC denials
  - Concern level determination (low/medium/high)
  - Pattern analysis for attacks

### NEW Parsers (v3.0)

- **hardware_parser.py** (296 lines) - NEW
  - **dmidecode parsing** for SMBIOS/DMI data
  - System manufacturer, model, serial, UUID
  - BIOS vendor, version, release date
  - Processor topology (socket, cores, threads, speeds)
  - Memory DIMMs (per-slot with size, type, speed, manufacturer)
  - Chassis information
  - **lshw parsing** for PCI devices
  - Storage controller detection

- **health_check_parser.py** (384 lines) - NEW
  - **CUPS Printing Analysis**
    - Printer detection and status
    - Configuration issues
    - Security warnings
  - **Firewall Configuration**
    - firewalld zone parsing
    - nftables rule parsing
    - Security gap detection
  - **GRUB Bootloader Review**
    - Configuration parsing
    - Kernel parameter validation
    - Security issue detection
  - **Samba/SMB Configuration Audit**
    - Share analysis
    - Security settings review
    - Weak crypto detection
    - Configuration compatibility

### Parser Utilities
- **parsers/__init__.py** (7 lines)
  - Package initialization

## Export Modules (exporters/)

- **json_exporter.py** (37 lines)
  - Export to JSON format
  - Complete data structure preservation
  - Pretty-printed output

- **csv_exporter.py** (153 lines)
  - Export to multiple CSV files
  - 9 different data categories
  - Structured tabular output

- **exporters/__init__.py** (5 lines)
  - Package initialization

## Utility Modules (utils/)

- **file_reader.py** (62 lines)
  - Safe file reading
  - Error handling
  - Pattern matching utilities

- **utils/__init__.py** (5 lines)
  - Package initialization

## Documentation Files

### Primary Documentation
- **README.md** (294 lines)
  - Complete project documentation
  - Features overview
  - Installation instructions
  - Usage examples
  - Module descriptions
  - Contributing guidelines

- **PROJECT_STATUS.md** (180+ lines)
  - Current capabilities
  - Completed features (v2.0)
  - Known limitations
  - Next steps roadmap
  - Testing checklist

- **EXAMPLES.md** (140 lines)
  - Detailed usage examples
  - Output interpretation
  - Storage relationship examples
  - Navigation guide
  - Troubleshooting

- **QUICK_START.md** (120 lines)
  - Fast reference guide
  - Basic usage patterns
  - Test data instructions
  - Common commands

### Release Documentation
- **RELEASE_NOTES_V2.md** (230 lines)
  - v2.0 feature list
  - New capabilities
  - Usage examples
  - Performance metrics
  - Migration guide

- **COMPLETION_SUMMARY.md** (200 lines)
  - Development achievements
  - Statistics
  - Features delivered
  - Testing results
  - Technical highlights

### Project Management
- **FILES_MANIFEST.md** (This file)
  - Complete file listing
  - Purpose descriptions
  - Line counts

## Configuration Files

- **requirements.txt** (10 lines)
  - Python dependencies
  - Currently uses only standard library

- **.gitignore** (40 lines)
  - Python artifacts
  - IDE files
  - Output files
  - OS files

## Test Data

- **test_data/**
  - sosreport-tinker9-2025-11-30-myntvwx.tar.xz (9.7MB)
  - sosreport-tinker9-2025-11-30-myntvwx.tar.xz.sha256
  - Extracted SOS report directory

## Output Directory

- **output/**
  - Generated HTML reports
  - JSON exports
  - CSV export directories
  - Test outputs

## File Organization Summary

```
sosreport/
├── Core Application (2 files, 1,795 lines)
│   ├── main.py (309 lines)
│   └── html_generator.py (1,486 lines)
│
├── Parsers (13 files, 4,219 lines)
│   ├── Core (v1.0): storage, system
│   ├── Extended (v2.0): network, vxvm, performance, security, log, package, raid, auditd
│   └── NEW (v3.0): hardware, health_check
│
├── Exporters (3 files, 195 lines)
│   ├── json_exporter.py
│   ├── csv_exporter.py
│   └── __init__.py
│
├── Utilities (2 files, 67 lines)
│   ├── file_reader.py
│   └── __init__.py
│
├── Documentation (9 files, ~2,500+ lines)
│   ├── User docs: README, EXAMPLES, QUICK_START
│   ├── Project docs: PROJECT_STATUS, RELEASE_NOTES_V2, RELEASE_NOTES_V3
│   └── Meta docs: COMPLETION_SUMMARY, FILES_MANIFEST
│
├── Configuration (2 files)
│   ├── requirements.txt
│   └── .gitignore
│
├── Test Data (1 directory)
│   └── 3 sample SOS reports (2 physical servers, 1 VM)
│
└── Output (1 directory)
    └── Generated reports and exports (11 HTML reports)
```

## Total Project Statistics (v3.0)

- **Python Files**: 20 (13 parsers, 2 exporters, 2 core files, 2 utils, 1 init)
- **Python Lines**: ~6,000+
  - Parsers: 4,219 lines
  - Core Application: 1,795 lines
- **Documentation Files**: 9
- **Documentation Lines**: ~2,500+
- **Total Files**: 30+
- **Total Lines**: ~8,500+

## File Purposes Quick Reference

| File | Primary Purpose | Features |
|------|----------------|-----------|
| main.py | CLI entry point | Argument parsing, orchestration |
| html_generator.py | Report generation | HTML/CSS/JS, 11 sections |
| storage_parser.py | Storage analysis | LVM, ZFS, filesystems, RAID |
| system_parser.py | System info | OS, kernel, CPU, memory |
| hardware_parser.py | Hardware inventory | dmidecode, lshw, BIOS, processors, memory |
| network_parser.py | Network config | Interfaces, routing, firewall |
| vxvm_parser.py | Veritas VxVM | Disk groups, volumes, plexes |
| performance_parser.py | Performance | Load, processes, I/O stats |
| security_parser.py | Security | SELinux, SSH, sudo, users |
| log_parser.py | Log analysis | 20+ error types with explanations |
| package_parser.py | Package mgmt | RPMs, kernels, updates |
| raid_parser.py | RAID health | mdadm health, hardware controllers |
| auditd_parser.py | Security audit | Failed logins, privilege escalation |
| health_check_parser.py | Health checks | CUPS, firewall, GRUB, Samba |
| json_exporter.py | JSON export | Complete data export |
| csv_exporter.py | CSV export | Multi-file tabular export |

## Version Control

All files are ready for version control with appropriate .gitignore configuration excluding:
- Python bytecode
- IDE files
- Generated outputs
- Test artifacts
