# Usage Examples - Version 3.0

This document provides examples of how to use the SOS Report Analyzer and interpret its output.

## Basic Usage

### Analyze a Complete SOS Report

```bash
./main.py /path/to/sosreport-hostname-2024-01-01-abc123
```

This will:
- Parse all available modules (system, storage, etc.)
- Generate an HTML report in `output/sosreport_TIMESTAMP.html`
- Display the path to the generated report

### Specify Custom Output Location

```bash
./main.py /path/to/sosreport --output /tmp/my_analysis.html
```

### Analyze Specific Modules Only

If you only want to analyze storage configuration:

```bash
./main.py /path/to/sosreport --modules storage
```

Analyze multiple specific modules:

```bash
./main.py /path/to/sosreport --modules storage,system,network
```

Available modules in v3.0:
```bash
# All modules (default)
./main.py /path/to/sosreport

# Hardware inventory only (physical servers)
./main.py /path/to/sosreport --modules hardware

# Health checks only
./main.py /path/to/sosreport --modules health_check

# Security focused analysis
./main.py /path/to/sosreport --modules security,auditd,health_check

# Available modules:
# storage, system, hardware, network, vxvm, performance,
# security, logs, packages, raid, auditd, health_check
```

## Understanding the Output

The generated HTML report includes **11 comprehensive sections**:

### 1. Executive Summary
Quick overview with key metrics:
- Operating System and version
- Kernel version
- CPU count
- Total memory
- Number of configured filesystems

### 2. System Information
Detailed system information:
- OS details from `/etc/os-release`
- CPU information from `/proc/cpuinfo`
- Memory information from `/proc/meminfo`
- System uptime

### 3. Hardware Details (NEW in v3.0)

**Available on Physical Servers**

Shows complete hardware inventory from dmidecode and lshw:

#### System Information
```
Manufacturer: Dell Inc.
Product Name: PowerEdge R740
Serial Number: XXXXXXX
UUID: 4c4c4544-0058-5910-8058-b2c04f583632
```

#### BIOS Information
```
Vendor: Dell Inc.
Version: 2.15.1
Release Date: 04/23/2024
```

#### Processor Details
```
Socket 0: Intel(R) Xeon(R) Gold 6238R CPU @ 2.20GHz
  Cores: 28
  Threads: 56
  Max Speed: 4000 MHz
  Current Speed: 2200 MHz

Socket 1: Intel(R) Xeon(R) Gold 6238R CPU @ 2.20GHz
  Cores: 28
  Threads: 56
  Max Speed: 4000 MHz
  Current Speed: 2200 MHz
```

#### Memory Configuration (Populated Slots Only)
```
Slot    Size      Type        Speed        Manufacturer
A1      32 GB     DDR4        2933 MHz     Samsung
A2      32 GB     DDR4        2933 MHz     Samsung
B1      32 GB     DDR4        2933 MHz     Samsung
...

Total: 384 GB across 16 DIMMs
```

#### Storage Controllers
```
- PERC H740P Mini (RAID controller)
- LSI MegaRAID SAS 9361-8i
```

### 4. Storage Configuration

#### Filesystems
Shows all filesystems from `/etc/fstab` with:
- Device path (e.g., `/dev/sda1`, `/dev/mapper/vg-lv`)
- Mount point
- Filesystem type (ext4, xfs, btrfs, etc.)
- Mount options
- Status (mounted or not)

#### Disk Usage
Current disk space usage from `df`:
- Filesystem
- Total size
- Used space
- Available space
- Usage percentage (color-coded: green < 75%, yellow 75-90%, red > 90%)
- Mount point

#### RAID Configuration (Enhanced in v3.0)
Shows hardware and software RAID with health status:

**Software RAID (mdadm) Example:**
```
Device: /dev/md0
Level: raid1
State: active
Health: DEGRADED (yellow badge)
Reason: 1 component(s) missing or failed
Component Status: [U_]
Components: sda1[0], sdb1[1](F)
```

**Health States:**
- **Healthy** (green): All components active
- **Degraded** (yellow): One or more components missing
- **Failed** (red): Multiple components failed
- **Rebuilding** (blue): Recovery in progress (shows percentage)
- **Warning** (orange): State not clean

#### LVM Configuration
If LVM is used, shows:
- **Physical Volumes**: Physical devices used by LVM
- **Volume Groups**: Groups of physical volumes
- **Logical Volumes**: Virtual block devices created from volume groups
  - Includes device paths like `/dev/vg_name/lv_name`

#### ZFS Configuration
If ZFS is available:
- **Pools**: ZFS storage pools with status
- **Datasets**: ZFS filesystems and volumes

#### Block Devices
Information from `lsblk` showing the device hierarchy

### 5. Network Configuration
Comprehensive network analysis:
- Network interfaces with IP addresses and status
- Routing tables and default gateway
- DNS configuration (nameservers, search domains)
- Network bonding and teaming
- Firewall configuration (see also Health Checks section)

### 6. Performance Metrics
System performance analysis:
- Load average (1, 5, 15 minute averages)
- Top CPU and memory consuming processes
- VM statistics and I/O statistics
- Disk I/O counters

### 7. Security Configuration
Security posture analysis:
- SELinux status, mode, and policy
- SSH configuration and security issues
- Firewall rules and zones
- Sudo configuration
- User account analysis (privileged users, locked accounts)
- PAM configuration

### 8. Auditd Security Analysis (Enhanced in v2.0/v3.0)

Shows security events with concern levels:

#### Failed Login Attempts
```
Event Type: Authentication Failure
Count: 127
Concern Level: MEDIUM (yellow badge)
Details: Multiple failed SSH login attempts detected
```

#### Privilege Escalation Attempts
```
Event Type: Privilege Escalation Failure
Count: 3
Concern Level: HIGH (red badge)
Explanation: Unauthorized sudo attempts from non-privileged users
```

#### SELinux Denials
```
Event Type: SELinux AVC Denial
Count: 45
Concern Level: LOW (green badge)
Explanation: Policy denials - review if services are affected
```

**Concern Levels:**
- **High** (red): Immediate attention required
- **Medium** (yellow): Should be investigated
- **Low** (green): Informational, may be expected

### 9. System Health Checks (NEW in v3.0)

Comprehensive configuration audits with automatic issue detection:

#### Printing (CUPS) Configuration
```
Status: ACTIVE
Printers Configured: 3
  - HP_LaserJet_P3015 (idle)
  - Color_Printer (processing job)
  - Network_PDF (idle)

Issues Detected:
  [MEDIUM] CUPS listening on 0.0.0.0:631
  Explanation: Print service exposed to network - consider restricting to localhost
```

#### Firewall Configuration
```
Type: firewalld
Status: ENABLED
Active Zones: 2

Zone: public (default)
  Services: ssh, dhcpv6-client, cockpit
  Ports: 8080/tcp
  Sources: Any

Zone: trusted
  Services: all
  Sources: 10.0.0.0/8

Issues Detected:
  [INFO] Zone 'trusted' allows all services
  Explanation: Verify source network 10.0.0.0/8 is actually trusted
```

**No Firewall Example:**
```
Status: NOT RUNNING
Issues Detected:
  [HIGH] No active firewall detected
  Explanation: System is not protected by a firewall - immediate action recommended
```

#### GRUB Bootloader Review
```
Configuration: /etc/default/grub
  GRUB_TIMEOUT: 5
  GRUB_DISABLE_RECOVERY: true

Kernel Parameters:
  crashkernel=auto
  resume=/dev/mapper/swap
  rd.lvm.lv=vg/root
  numa=off
  transparent_hugepage=never

Issues Detected:
  [MEDIUM] GRUB recovery mode is disabled
  Explanation: Cannot boot into recovery mode if system fails - consider enabling

  [INFO] NUMA disabled via kernel parameter
  Explanation: Verify this is intentional for your workload

  [INFO] Transparent HugePages disabled
  Explanation: Recommended for Oracle Database and other applications
```

**Security Issue Example:**
```
Issues Detected:
  [HIGH] SELinux disabled via kernel parameters (selinux=0)
  Explanation: Security framework completely disabled - high security risk
```

#### Samba/SMB Configuration
```
Status: ENABLED
Server Role: ROLE_DOMAIN_MEMBER

Shares:
  Share: f01
    Path: /u02/MMS_DEV/Aux/f01
    Access: Read-Write
    Valid Users: @it-samba-users, oracle
    Browseable: Yes

  Share: backups
    Path: /backup
    Access: Read-Only
    Valid Users: @backup-users
    Browseable: No

Issues Detected:
  [MEDIUM] Weak cryptography allowed
  Explanation: NTLM enabled as compatibility fallback - consider disabling

  [MEDIUM] security=ads should not be combined with password server parameter
  Explanation: Configuration incompatibility - remove 'password server' setting
```

### 10. Log Analysis (Enhanced in v3.0)

**Interactive log entries with detailed explanations** - click any entry to expand:

#### Critical Events (Red Border)
```
▶ Nov 30 12:34:56 server kernel: Out of memory: Kill process 12345 (java) score 850
  Click to expand explanation ▼

Explanation:
Out of Memory condition - The system killed processes due to memory exhaustion.
This may indicate a memory leak in applications or insufficient RAM for the workload.
Review application memory usage and consider adding RAM or adjusting memory limits.
Source: dmesg
```

```
▶ Nov 30 08:15:22 server kernel: Kernel panic - not syncing: Fatal exception
  Click to expand explanation ▼

Explanation:
Kernel panic detected - System experienced a severe crash requiring immediate attention.
The kernel encountered a fatal error it could not recover from. Review crash dump and
system logs immediately to identify the root cause.
Source: messages
```

#### Error Events (Orange Border)
```
▶ Nov 30 14:22:11 server kernel: EXT4-fs error (device dm-3): ext4_lookup:1234
  Click to expand explanation ▼

Explanation:
Filesystem error detected - Possible disk corruption or I/O failure that may cause data loss.
Run fsck on the affected filesystem during next maintenance window. Check disk health with SMART tools.
Source: journal
```

#### Warning Events (Yellow Border)
```
▶ Nov 30 16:45:33 server sshd[5678]: Failed password for invalid user admin
  Click to expand explanation ▼

Explanation:
Authentication failure - Invalid login attempt detected. Monitor for brute-force attacks.
Review authentication logs and consider implementing fail2ban or rate limiting.
Source: messages
```

**Error Types Detected (20+ types):**
- Kernel panics (CRITICAL)
- Out of Memory kills (CRITICAL)
- Machine Check Exceptions (CRITICAL)
- Segmentation faults (ERROR)
- Filesystem errors (ERROR)
- I/O errors (ERROR)
- Read-only filesystem (ERROR)
- Service failures (ERROR)
- Network link down (WARNING)
- Authentication failures (WARNING)
- SELinux denials (WARNING)
- And more...

### 11. Package Information
Installed package analysis:
- Total package count
- Kernel package inventory with running kernel identification
- Important system package versions
- Recently updated packages
- Available updates

## Example SOS Report Structure

A typical SOS report has this structure (v3.0 parsers use these locations):

```
sosreport-hostname-2024-01-01-abc123/
├── boot/
├── dev/
├── etc/
│   ├── cups/                        # Printing configuration (health_check)
│   │   ├── cups-files.conf
│   │   └── cupsd.conf
│   ├── default/
│   │   └── grub                     # Bootloader config (health_check)
│   ├── fstab                        # Filesystem table (storage)
│   ├── os-release                   # OS information (system)
│   ├── samba/                       # Samba configuration (health_check)
│   │   └── smb.conf
│   └── ...
├── proc/
│   ├── cpuinfo                      # CPU info (system)
│   ├── meminfo                      # Memory info (system)
│   ├── mounts                       # Current mounts (storage)
│   └── ...
├── sos_commands/
│   ├── auditd/                      # Audit logs (auditd)
│   │   ├── ausearch_*
│   │   └── ...
│   ├── block/                       # Block devices (storage)
│   │   ├── lsblk
│   │   ├── fdisk_-l_dev_sda
│   │   └── ...
│   ├── devicemapper/                # RAID/multipath (storage, raid)
│   │   ├── dmsetup_*
│   │   └── multipath_*
│   ├── filesys/                     # Filesystem info (storage)
│   │   ├── df_-al
│   │   ├── mount
│   │   └── ...
│   ├── firewalld/                   # Firewall config (health_check)
│   │   ├── firewall-cmd_*
│   │   └── ...
│   ├── hardware/                    # Hardware details (hardware) - NEW v3.0
│   │   ├── dmidecode
│   │   ├── lshw
│   │   └── ...
│   ├── lvm2/                        # LVM configuration (storage)
│   │   ├── pvs
│   │   ├── vgs
│   │   ├── lvs
│   │   └── ...
│   ├── logs/                        # System logs (logs)
│   │   ├── journalctl_*
│   │   └── ...
│   ├── networking/                  # Network config (network)
│   │   ├── ip_addr
│   │   ├── ip_route
│   │   └── ...
│   ├── printing/                    # CUPS printing (health_check) - NEW v3.0
│   │   ├── lpstat_*
│   │   └── ...
│   ├── rpm/                         # Package info (packages)
│   │   ├── package-data
│   │   └── ...
│   ├── samba/                       # Samba info (health_check) - NEW v3.0
│   │   ├── testparm_*
│   │   └── ...
│   ├── security/                    # Security config (security)
│   │   ├── sestatus
│   │   └── ...
│   └── zfs/                         # ZFS (if installed) (storage)
│       ├── zpool_status
│       ├── zfs_list
│       └── ...
├── var/
│   └── log/
│       ├── audit/                   # Audit logs (auditd)
│       │   └── audit.log
│       ├── messages                 # System messages (logs)
│       └── ...
└── ...
```

## Interpreting Storage Relationships

The analyzer attempts to correlate different pieces of storage information:

### Example 1: LVM-based Filesystem

```
Filesystem: /dev/mapper/vg_root-lv_root
  → Logical Volume: lv_root
    → Volume Group: vg_root
      → Physical Volume: /dev/sda2
        → Block Device: /dev/sda
          → Partition: /dev/sda2
```

### Example 2: ZFS Filesystem

```
Filesystem: tank/home
  → ZFS Dataset: tank/home
    → ZFS Pool: tank
      → Devices: /dev/sdb, /dev/sdc (RAID configuration)
```

### Example 3: Simple Filesystem

```
Filesystem: /dev/sda1
  → Block Device: /dev/sda
    → Partition: /dev/sda1
```

## Navigation

The HTML report includes:
- **Sidebar Navigation**: Quick links to jump to different sections
- **Clickable Device References**: Click on device names to see related information
- **Color-Coded Indicators**: Visual cues for status and utilization
- **Responsive Design**: Works on desktop and mobile browsers

## Tips

1. **Missing Information**: If certain sections are empty, the corresponding files may not exist in the SOS report. This is normal for features not in use (e.g., ZFS on systems using ext4, or hardware details on virtual machines).

2. **Hardware Details**: The Hardware Details section is only populated on physical servers where dmidecode and lshw provide actual hardware data. Virtual machines will show limited or no hardware inventory.

3. **Interactive Elements**: In the HTML report:
   - Click log entries to expand/collapse detailed explanations
   - Use the navigation sidebar to jump between sections
   - Look for color-coded badges (green/yellow/red) for quick status assessment

4. **Health Check Priorities**:
   - **HIGH** (red) issues require immediate attention (e.g., no firewall, SELinux disabled)
   - **MEDIUM** (yellow) issues should be investigated (e.g., weak crypto, exposed services)
   - **LOW/INFO** (green/blue) are informational or expected configurations

5. **RAID Health**: Pay attention to RAID health status:
   - **Degraded** arrays should be addressed soon to prevent data loss
   - **Failed** arrays indicate immediate data risk
   - **Rebuilding** arrays show recovery progress percentage

6. **Large Reports**: For systems with many filesystems or complex storage, the HTML report may be large (31-63KB). Use the navigation sidebar to jump between sections efficiently.

7. **Security Analysis**: Review both the "Security Configuration" and "Auditd Security Analysis" sections together for a complete security posture assessment.

8. **Log Explanations**: The Log Analysis section provides 20+ error types with detailed explanations. Use these to understand the impact and recommended actions for each error type.

9. **Correlation**: The tool attempts to link filesystems to their underlying devices. Check both the Filesystems and LVM/Block Devices sections for complete information.

10. **Export Options**: Use JSON export for programmatic analysis, CSV for spreadsheet import, or HTML for human-readable reports with interactive features.

## Version-Specific Features

### v3.0 Features
- Hardware inventory (physical servers only)
- CUPS printing configuration analysis
- Firewall configuration auditing
- GRUB bootloader review
- Samba/SMB security auditing
- Enhanced log analysis with explanations
- MDRAID health monitoring
- Auditd security event analysis

### Virtual vs Physical Servers

**Physical Servers** provide:
- Complete hardware inventory (manufacturer, model, serial numbers)
- BIOS details and versions
- Per-processor topology (cores, threads, speeds)
- Per-DIMM memory configuration
- Storage controller detection

**Virtual Machines** provide:
- Basic system information
- Virtual CPU and memory allocation
- All software configuration analysis
- Limited or no hardware inventory (depends on hypervisor)

## Common Use Cases

### 1. Asset Management
```bash
# Extract hardware inventory from physical servers
python main.py /path/to/sosreport --modules hardware --json
# Result: Complete hardware manifest with serial numbers for asset tracking
```

### 2. Security Audit
```bash
# Comprehensive security analysis
python main.py /path/to/sosreport --modules security,auditd,health_check
# Result: Security configuration, audit events, firewall status, and vulnerabilities
```

### 3. Storage Troubleshooting
```bash
# Detailed storage analysis with RAID health
python main.py /path/to/sosreport --modules storage,raid
# Result: Complete storage stack with health indicators
```

### 4. System Health Check
```bash
# Quick health assessment
python main.py /path/to/sosreport --modules health_check,logs,raid
# Result: Configuration issues, critical errors, and RAID status
```

### 5. Performance Investigation
```bash
# Performance-focused analysis
python main.py /path/to/sosreport --modules performance,logs,storage
# Result: Load averages, top processes, I/O stats, and error logs
```
