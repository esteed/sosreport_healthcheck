# SOS Report Analyzer v2.0 - Release Notes

## Major Release: Comprehensive Analysis Suite

This is a major update that transforms the SOS Report Analyzer from a basic storage/system parser into a comprehensive analysis tool covering all aspects of Linux system configuration.

## New Features

### Network Configuration Analysis
- **Network Interfaces**: Parse `ip addr` output with full interface details
- **IP Addressing**: IPv4 and IPv6 address detection
- **Routing Tables**: Complete routing configuration from `ip route`
- **DNS Configuration**: Nameservers and search domains from `/etc/resolv.conf`
- **Bonding/Teaming**: Network bonding and teaming configuration
- **Firewall**: firewalld and iptables configuration analysis
- **Network Scripts**: Parse `/etc/sysconfig/network-scripts/` configuration files

### Veritas Volume Manager (VxVM) Support
- **Disk Groups**: Parse and display VxVM disk groups
- **Volumes**: Logical volume configuration
- **Plexes**: Plex information and relationships
- **Subdisks**: Subdisk allocation and mapping
- **Physical Disks**: VxVM disk media information
- Compatible with `vxdisk`, `vxprint`, and related commands

### Performance Metrics
- **Load Average**: System load from `uptime` and `/proc/loadavg`
- **Process Information**: Top CPU/memory consuming processes from `top`
- **VM Statistics**: Memory and CPU stats from `vmstat`
- **I/O Statistics**: Disk I/O from `iostat` and `/proc/diskstats`
- **SAR Data**: Support for System Activity Reporter data when available

### Security Configuration Analysis
- **SELinux**: Status, mode, policy, and denial detection
- **Firewall**: Detect and analyze firewalld/iptables configuration
- **SSH Configuration**: Parse `/etc/ssh/sshd_config` with security issue detection
  - Root login status
  - Password authentication warnings
  - X11 forwarding alerts
- **Sudo Configuration**: Parse `/etc/sudoers` and `/etc/sudoers.d/`
- **User Accounts**: Analyze privileged users, locked accounts, password status
- **PAM Configuration**: Detect important PAM configuration files

### Log File Analysis
- **System Logs**: Parse `/var/log/messages` for errors and warnings
- **Journal Logs**: Analyze `journalctl` output
- **Kernel Logs**: Parse `dmesg` for hardware and kernel issues
- **OOM Detection**: Out-of-memory event detection
- **Kernel Panics**: Identify kernel panic events
- **Error Patterns**: Automatic categorization of common error types
- **Summary Statistics**: Total counts of critical events, errors, and warnings

### Package Management
- **RPM Packages**: Total package count and listing
- **Kernel Packages**: All installed kernels with running kernel identification
- **Important Packages**: Track versions of critical system packages
  - systemd, glibc, openssl, openssh, selinux-policy, etc.
- **Recently Updated**: Packages updated in the last 30 days
- **Available Updates**: List of available package updates from `yum`/`dnf`
- **Package Manager Detection**: Automatic detection of dnf/yum/rpm

### Hardware RAID Support
- **Software RAID (mdadm)**: Linux software RAID configuration from `/proc/mdstat`
- **LSI MegaRAID**: Support for MegaCli and storcli output
- **HP SmartArray**: Support for hpacucli/ssacli/hpssacli
- **Dell PERC**: Support for perccli and omreport
- **Adaptec**: Support for arcconf output
- Auto-detection of RAID controller types

### Export Formats
- **JSON Export**: Complete data export in JSON format (`--json` flag)
- **CSV Export**: Multiple CSV files for different data categories (`--csv` flag)
  - system_info.csv
  - filesystems.csv
  - lvm_physical_volumes.csv
  - lvm_logical_volumes.csv
  - network_interfaces.csv
  - kernel_packages.csv
  - important_packages.csv
  - performance_load_average.csv
  - performance_top_processes.csv

### Enhanced HTML Reports
- **Comprehensive Navigation**: Sidebar with links to all sections
- **Network Section**: Interactive network interface table
- **Performance Section**: Load average and top processes display
- **Security Section**: SELinux status and SSH security issues
- **Log Analysis Section**: Summary of critical events, errors, and warnings
- **Package Section**: Kernel packages with running status indicator
- **Responsive Design**: Works on all screen sizes
- **Color Coding**: Status badges for quick visual assessment

## Enhanced Existing Features

### Storage Parser Improvements
- Flexible file matching using glob patterns
- Better handling of LVM output with "Reloading config files" messages
- Enhanced block device hierarchy parsing with tree structure support
- Improved partition information extraction

### System Parser Enhancements
- More robust OS detection from multiple sources
- Better CPU core and physical CPU counting
- Enhanced memory information parsing

## Technical Improvements

### Architecture
- **Modular Parser Design**: Each feature area has its own dedicated parser
- **Clean Separation**: Parsers, exporters, and generators in separate modules
- **Extensibility**: Easy to add new parsers and export formats

### New Modules
```
parsers/
  ├── network_parser.py      (New)
  ├── vxvm_parser.py         (New)
  ├── performance_parser.py  (New)
  ├── security_parser.py     (New)
  ├── log_parser.py          (New)
  ├── package_parser.py      (New)
  └── raid_parser.py         (New)

exporters/
  ├── json_exporter.py       (New)
  └── csv_exporter.py        (New)
```

### Command Line Interface
- `--json`: Export to JSON format
- `--csv`: Export to CSV format
- `-m/--modules`: Specify which modules to analyze
- Can combine multiple export formats in single run

## Usage Examples

### Basic Analysis (All Modules)
```bash
./main.py /path/to/sosreport
```

### With JSON Export
```bash
./main.py /path/to/sosreport --json
```

###With All Export Formats
```bash
./main.py /path/to/sosreport --json --csv
```

### Specific Modules Only
```bash
./main.py /path/to/sosreport --modules storage,network,security
```

## Performance

- Analysis time: < 2 seconds for typical SOS report (all modules)
- HTML report size: ~23KB for comprehensive analysis
- JSON export size: ~25KB for complete data
- Memory usage: < 100MB

## Compatibility

- Python 3.6+
- No external dependencies (uses standard library only)
- Tested on Oracle Linux 9.6 SOS reports
- Compatible with RHEL/CentOS/Oracle Linux SOS report formats

## Known Limitations

- VxVM parser structure complete but not yet tested with real VxVM systems
- Clickable device cross-references in HTML not yet implemented
- PDF export not yet implemented
- SOS report comparison feature not yet implemented

## Breaking Changes

None - v2.0 is fully backward compatible with v1.0

## Documentation

All documentation has been updated:
- README.md - Complete project documentation
- PROJECT_STATUS.md - Current capabilities and roadmap
- EXAMPLES.md - Usage examples
- QUICK_START.md - Quick reference guide

## Migration from v1.0

No changes required - existing command-line usage works identically.
New features are opt-in via command-line flags.

## Contributors

Built with Claude Code (Anthropic)

## Next Steps

See PROJECT_STATUS.md for upcoming features:
- Clickable device cross-references in HTML
- PDF report generation
- SOS report comparison
- Additional visualization options
