# Quick Start Guide

## Installation

No installation needed! The project uses only Python standard library.

```bash
cd /home/esteed/claude-code/sosreport
chmod +x main.py
```

## Basic Usage

```bash
# Analyze a SOS report
./main.py /path/to/sosreport-directory

# Output to specific location
./main.py /path/to/sosreport-directory --output /tmp/report.html
```

## Test with Sample Data

```bash
# Validate the sample SOS report
cd test_data
sha256sum -c sosreport-tinker9-2025-11-30-myntvwx.tar.xz.sha256

# Extract (if not already done)
tar -xf sosreport-tinker9-2025-11-30-myntvwx.tar.xz

# Run analysis
cd ..
./main.py test_data/sosreport-tinker9-2025-11-30-myntvwx
```

The report will be generated in `output/sosreport_TIMESTAMP.html`

## What Gets Analyzed

### Storage Information
- ✅ Filesystems from `/etc/fstab`
- ✅ Current mounts from `/proc/mounts`
- ✅ Disk usage from `df` commands
- ✅ Block device hierarchy from `lsblk`
- ✅ LVM configuration (PVs, VGs, LVs)
- ✅ ZFS pools and datasets (if present)
- ✅ Partition information from `fdisk`

### System Information
- ✅ Hostname
- ✅ OS version (Oracle Linux, RHEL, etc.)
- ✅ Kernel version and boot parameters
- ✅ CPU information (count, model, cores)
- ✅ Memory configuration (total, free, swap)
- ✅ System uptime

## Reading the HTML Report

### Navigation
- **Sidebar**: Click any section to jump directly to it
- **Color Codes**:
  - 🟢 Green badges: Disks, mounted filesystems, < 75% disk usage
  - 🟡 Yellow badges: LVM devices, 75-90% disk usage
  - 🔴 Red badges: > 90% disk usage
  - 🔵 Blue badges: Volume groups, filesystem types

### Understanding Storage Layout

The report shows the complete device hierarchy. Example:

```
Filesystems Section:
  /dev/mapper/ol_vbox-root -> / (xfs) [Mounted]

LVM Section:
  Logical Volume: root
    ↓
  Volume Group: ol_vbox
    ↓
  Physical Volume: /dev/sda2 (49GB)

Block Devices Section:
  sda (disk, 50GB)
    ├─ sda1 (partition, 1GB) -> /boot
    └─ sda2 (partition, 49GB)
       └─ ol_vbox-root (lvm, 49GB) -> /
```

## Troubleshooting

### No data in report sections
- **Cause**: Files may not exist in SOS report
- **Solution**: This is normal if features aren't in use (e.g., ZFS on ext4 systems)

### Parser errors
- **Cause**: Unexpected file format
- **Solution**: Check console output for warnings, file an issue with the specific SOS report format

### Missing information
- **Cause**: Non-standard file locations in SOS report
- **Solution**: The parser uses glob patterns to find files flexibly, but some edge cases may need updates

## Project Structure

```
sosreport/
├── main.py              # Run this
├── parsers/             # Analysis modules
├── output/              # Generated reports go here
├── test_data/           # Sample SOS report
└── README.md            # Full documentation
```

## Next Features

See `PROJECT_STATUS.md` for roadmap and `README.md` for complete documentation.

## Getting Help

1. Check `EXAMPLES.md` for usage examples
2. Check `README.md` for detailed documentation
3. Check `PROJECT_STATUS.md` for current capabilities
4. Review the generated HTML report for visual reference
