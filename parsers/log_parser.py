"""
Log File Parser Module

Analyzes log files from SOS reports to identify errors, warnings,
critical events, and patterns of interest.
"""

import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from collections import defaultdict


class LogParser:
    """Parser for log files in SOS reports."""

    def __init__(self, sosreport_path: str):
        """
        Initialize the log parser.

        Args:
            sosreport_path: Path to the SOS report directory
        """
        self.sosreport_path = Path(sosreport_path)
        self.data = {
            'messages': {
                'errors': [],
                'warnings': [],
                'critical': []
            },
            'journal': {
                'errors': [],
                'warnings': [],
                'critical': []
            },
            'kernel': {
                'oom_kills': [],
                'panics': [],
                'errors': []
            },
            'summary': {
                'total_errors': 0,
                'total_warnings': 0,
                'error_patterns': defaultdict(int)
            }
        }

    def parse(self) -> Dict:
        """
        Main parsing function for log files.

        Returns:
            Dictionary containing all parsed log information
        """
        self.parse_messages_log()
        self.parse_journal()
        self.parse_dmesg()
        self.summarize_findings()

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

    def _extract_severity_with_explanation(self, line: str) -> Tuple[str, str, str]:
        """
        Extract severity level from a log line with explanation.

        Args:
            line: Log line to analyze

        Returns:
            Tuple of (severity, line, explanation) where severity is 'error', 'warning', 'critical', or None
        """
        line_lower = line.lower()
        explanation = ''

        # Check for critical events with explanations
        if 'panic' in line_lower:
            return ('critical', line, 'Kernel panic detected - system crash or severe instability requiring immediate attention')

        if 'fatal' in line_lower:
            return ('critical', line, 'Fatal error detected - critical system component failure that may cause service interruption')

        if 'emergency' in line_lower or line_lower.startswith('emerg'):
            return ('critical', line, 'Emergency condition - system is unusable and requires immediate intervention')

        # OOM (Out of Memory) killer
        if 'out of memory' in line_lower or ('oom' in line_lower and 'kill' in line_lower):
            return ('critical', line, 'Out of Memory condition - system killed processes due to memory exhaustion, may indicate memory leak or insufficient resources')

        # Segmentation faults
        if 'segfault' in line_lower or 'segmentation fault' in line_lower:
            return ('error', line, 'Segmentation fault - application crashed due to illegal memory access, indicates software bug')

        # Filesystem errors
        if 'ext4-fs error' in line_lower or 'xfs error' in line_lower or 'filesystem error' in line_lower:
            return ('error', line, 'Filesystem error detected - possible disk corruption or I/O failure that may cause data loss')

        if 'read-only file system' in line_lower or 'remount-ro' in line_lower:
            return ('error', line, 'Filesystem remounted read-only - emergency protection due to errors, requires fsck and reboot')

        # Hardware errors
        if 'mce:' in line_lower or 'machine check' in line_lower:
            return ('critical', line, 'Machine Check Exception - hardware error detected (CPU, memory, or bus), may indicate failing hardware')

        if 'i/o error' in line_lower or 'blk_update_request' in line_lower:
            return ('error', line, 'I/O error on block device - disk read/write failure, may indicate failing drive or controller issue')

        # Network errors
        if 'link is down' in line_lower or 'no carrier' in line_lower:
            return ('warning', line, 'Network interface link down - cable disconnected or switch port issue')

        if 'connection refused' in line_lower or 'connection timed out' in line_lower:
            return ('error', line, 'Network connection failure - service unreachable or not listening on expected port')

        # Service failures
        if 'failed to start' in line_lower or 'failed to restart' in line_lower:
            return ('error', line, 'Service failed to start - check service logs and dependencies for root cause')

        if 'failed' in line_lower and 'service' in line_lower:
            return ('error', line, 'Service failure detected - critical service not running or encountered error')

        # Authentication failures
        if 'authentication failure' in line_lower or 'failed password' in line_lower:
            return ('warning', line, 'Authentication failure - invalid login attempt, monitor for brute-force attacks')

        # SELinux denials
        if 'avc:' in line_lower and 'denied' in line_lower:
            return ('warning', line, 'SELinux Access Vector Cache denial - security policy blocked action, may need policy adjustment')

        # Generic error patterns
        if 'error' in line_lower or 'err:' in line_lower:
            return ('error', line, 'Error condition detected - component reported error state requiring investigation')

        if 'failed' in line_lower or 'failure' in line_lower:
            return ('error', line, 'Operation failure - requested action did not complete successfully')

        if 'unable to' in line_lower or 'cannot' in line_lower or "can't" in line_lower:
            return ('error', line, 'Resource or capability unavailable - operation blocked due to missing resource or permission')

        # Warning patterns
        if 'warning' in line_lower or 'warn:' in line_lower:
            return ('warning', line, 'Warning condition - non-critical issue detected that should be monitored')

        return (None, line, '')

    def _extract_severity(self, line: str) -> Tuple[str, str]:
        """
        Extract severity level from a log line (backward compatibility).

        Args:
            line: Log line to analyze

        Returns:
            Tuple of (severity, line)
        """
        severity, line, _ = self._extract_severity_with_explanation(line)
        return (severity, line)

    def parse_messages_log(self):
        """Parse /var/log/messages for errors and warnings."""
        # Try to find messages log
        messages_file = self._find_file('var/log/messages')

        if not messages_file:
            return

        try:
            with open(messages_file, 'r', encoding='utf-8', errors='ignore') as f:
                # Read last 1000 lines for performance
                lines = f.readlines()
                lines_to_parse = lines[-1000:] if len(lines) > 1000 else lines
        except Exception as e:
            print(f"Warning: Could not read {messages_file}: {e}")
            return

        for line in lines_to_parse:
            line = line.strip()
            if not line:
                continue

            severity, log_line, explanation = self._extract_severity_with_explanation(line)

            if severity == 'critical':
                self.data['messages']['critical'].append({
                    'line': log_line,
                    'explanation': explanation,
                    'source': 'messages'
                })
            elif severity == 'error':
                self.data['messages']['errors'].append({
                    'line': log_line,
                    'explanation': explanation,
                    'source': 'messages'
                })
            elif severity == 'warning':
                self.data['messages']['warnings'].append({
                    'line': log_line,
                    'explanation': explanation,
                    'source': 'messages'
                })

        # Limit to most recent entries
        self.data['messages']['critical'] = self.data['messages']['critical'][-20:]
        self.data['messages']['errors'] = self.data['messages']['errors'][-50:]
        self.data['messages']['warnings'] = self.data['messages']['warnings'][-50:]

    def parse_journal(self):
        """Parse systemd journal for errors and warnings."""
        # Try to find journalctl output
        journal_file = self._find_file('sos_commands/logs/journalctl*')

        if not journal_file:
            return

        try:
            with open(journal_file, 'r', encoding='utf-8', errors='ignore') as f:
                # Read last 1000 lines for performance
                lines = f.readlines()
                lines_to_parse = lines[-1000:] if len(lines) > 1000 else lines
        except Exception as e:
            print(f"Warning: Could not read {journal_file}: {e}")
            return

        for line in lines_to_parse:
            line = line.strip()
            if not line:
                continue

            severity, log_line, explanation = self._extract_severity_with_explanation(line)

            if severity == 'critical':
                self.data['journal']['critical'].append({
                    'line': log_line,
                    'explanation': explanation,
                    'source': 'journal'
                })
            elif severity == 'error':
                self.data['journal']['errors'].append({
                    'line': log_line,
                    'explanation': explanation,
                    'source': 'journal'
                })
            elif severity == 'warning':
                self.data['journal']['warnings'].append({
                    'line': log_line,
                    'explanation': explanation,
                    'source': 'journal'
                })

        # Limit to most recent entries
        self.data['journal']['critical'] = self.data['journal']['critical'][-20:]
        self.data['journal']['errors'] = self.data['journal']['errors'][-50:]
        self.data['journal']['warnings'] = self.data['journal']['warnings'][-50:]

    def parse_dmesg(self):
        """Parse dmesg/kernel log for hardware and kernel issues."""
        # Try to find dmesg output
        dmesg_file = self._find_file('sos_commands/kernel/dmesg*')

        if not dmesg_file:
            return

        try:
            with open(dmesg_file, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
        except Exception as e:
            print(f"Warning: Could not read {dmesg_file}: {e}")
            return

        for line in content.split('\n'):
            line = line.strip()
            if not line:
                continue

            line_lower = line.lower()

            # Check for OOM kills
            if 'out of memory' in line_lower or ('oom' in line_lower and 'kill' in line_lower):
                self.data['kernel']['oom_kills'].append({
                    'line': line,
                    'explanation': 'Out of Memory (OOM) killer invoked - system ran out of memory and killed processes to free RAM. Indicates memory pressure or leak.',
                    'source': 'dmesg'
                })

            # Check for kernel panics
            if 'panic' in line_lower or 'kernel panic' in line_lower:
                self.data['kernel']['panics'].append({
                    'line': line,
                    'explanation': 'Kernel panic - critical kernel error causing system crash. Requires investigation and possible hardware/driver fixes.',
                    'source': 'dmesg'
                })

            # Check for other errors
            severity, log_line, explanation = self._extract_severity_with_explanation(line)
            if severity == 'error' or severity == 'critical':
                self.data['kernel']['errors'].append({
                    'line': log_line,
                    'explanation': explanation,
                    'source': 'dmesg'
                })

        # Limit entries
        self.data['kernel']['oom_kills'] = self.data['kernel']['oom_kills'][-10:]
        self.data['kernel']['panics'] = self.data['kernel']['panics'][-10:]
        self.data['kernel']['errors'] = self.data['kernel']['errors'][-50:]

    def summarize_findings(self):
        """Generate summary statistics of log findings."""
        # Count total errors and warnings
        total_errors = (
            len(self.data['messages']['errors']) +
            len(self.data['journal']['errors']) +
            len(self.data['kernel']['errors'])
        )

        total_warnings = (
            len(self.data['messages']['warnings']) +
            len(self.data['journal']['warnings'])
        )

        total_critical = (
            len(self.data['messages']['critical']) +
            len(self.data['journal']['critical']) +
            len(self.data['kernel']['panics']) +
            len(self.data['kernel']['oom_kills'])
        )

        self.data['summary']['total_errors'] = total_errors
        self.data['summary']['total_warnings'] = total_warnings
        self.data['summary']['total_critical'] = total_critical

        # Identify common error patterns
        all_errors = (
            self.data['messages']['errors'] +
            self.data['journal']['errors'] +
            self.data['kernel']['errors']
        )

        for error in all_errors:
            # Extract the main error message (handle both dict and string formats)
            # Simple pattern matching for common error types
            if isinstance(error, dict):
                error_line = error.get('line', '')
            else:
                error_line = str(error)

            if 'failed' in error_line.lower():
                match = re.search(r'(\w+)\s+failed', error_line, re.IGNORECASE)
                if match:
                    self.data['summary']['error_patterns'][f"{match.group(1)} failed"] += 1

            if 'error' in error_line.lower():
                match = re.search(r'([A-Z][A-Za-z]+)\s+error', error_line)
                if match:
                    self.data['summary']['error_patterns'][f"{match.group(1)} error"] += 1

            if 'unable to' in error_line.lower():
                self.data['summary']['error_patterns']['Unable to'] += 1

        # Convert defaultdict to regular dict and limit to top 10 patterns
        patterns = dict(self.data['summary']['error_patterns'])
        sorted_patterns = sorted(patterns.items(), key=lambda x: x[1], reverse=True)
        self.data['summary']['error_patterns'] = dict(sorted_patterns[:10])
