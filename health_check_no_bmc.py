#!/usr/bin/env python3
"""
GPU Server Health Check Tool - No BMC required
This demonstrates kernel log parsing for hardware errors
"""

import re
from datetime import datetime
from pathlib import Path

def parse_kernel_log(log_path):
    """Parse kernel log for GPU hardware errors"""
    errors = []
    
    # Error patterns Crusoe cares about
    patterns = [
        (r"Xid\s+(\d+)", "NVIDIA Xid error", "high"),
        (r"NVRM:", "NVIDIA kernel module error", "high"),
        (r"fallen off the bus", "GPU disconnected", "critical"),
        (r"PCIe.*error", "PCIe bus error", "medium"),
        (r"ECC.*(error|uncorrectable)", "Memory ECC error", "high"),
        (r"thermal.*throttle", "Thermal throttling", "medium"),
        (r"kernel panic", "Kernel panic", "critical"),
        (r"GPU.*hang", "GPU hang", "high"),
        (r"temperature.*(\d+)C", "High temperature", "medium"),
    ]
    
    try:
        with open(log_path, 'r') as f:
            for line_num, line in enumerate(f, 1):
                for pattern, name, severity in patterns:
                    match = re.search(pattern, line, re.IGNORECASE)
                    if match:
                        errors.append({
                            "line": line_num,
                            "severity": severity,
                            "type": name,
                            "message": line.strip()[:150],
                            "detail": match.group(1) if match.groups() else None
                        })
                        break  # Count each line once
    except FileNotFoundError:
        return {"error": f"Log file not found: {log_path}"}
    
    return errors

def generate_report(errors):
    """Generate human readable report"""
    if isinstance(errors, dict) and "error" in errors:
        return errors["error"]
    
    if not errors:
        return "No hardware errors detected. System appears healthy."
    
    critical = [e for e in errors if e["severity"] == "critical"]
    high = [e for e in errors if e["severity"] == "high"]
    medium = [e for e in errors if e["severity"] == "medium"]
    
    report = []
    report.append(f"\n{'='*60}")
    report.append(f"GPU SERVER HEALTH REPORT")
    report.append(f"{'='*60}")
    report.append(f"Time: {datetime.now()}")
    report.append(f"\nSummary: {len(errors)} total issues found")
    report.append(f"  - Critical: {len(critical)}")
    report.append(f"  - High: {len(high)}")
    report.append(f"  - Medium: {len(medium)}")
    
    if critical:
        report.append(f"\n{'='*60}")
        report.append("CRITICAL ISSUES (Immediate attention required)")
        report.append(f"{'='*60}")
        for e in critical[:5]:
            report.append(f"  Line {e['line']}: {e['type']}")
            report.append(f"    {e['message'][:100]}")
    
    if high:
        report.append(f"\n{'='*60}")
        report.append("HIGH SEVERITY ISSUES")
        report.append(f"{'='*60}")
        for e in high[:5]:
            report.append(f"  Line {e['line']}: {e['type']}")
            report.append(f"    {e['message'][:100]}")
    
    # Determine health score
    if critical:
        health = "CRITICAL - Immediate hardware failure detected"
    elif high:
        health = "DEGRADED - Hardware errors requiring investigation"
    elif errors:
        health = "DEGRADED - Minor hardware warnings"
    else:
        health = "HEALTHY"
    
    report.append(f"\n{'='*60}")
    report.append(f"HEALTH SCORE: {health}")
    report.append(f"{'='*60}\n")
    
    return "\n".join(report)

def main():
    log_path = Path(__file__).parent / "tests" / "sample_kern.log"
    
    # Create sample log if it doesn't exist
    if not log_path.exists():
        log_path.parent.mkdir(exist_ok=True)
        sample_content = '''Dec 10 08:15:32 gpu-server kernel: NVRM: GPU at PCIe:0000:03:00.0 has fallen off the bus
Dec 10 08:15:33 gpu-server kernel: Xid 79: GPU has fallen off the bus
Dec 10 08:16:45 gpu-server kernel: PCIe Bus Error: severity=Corrected, type=Transaction Layer
Dec 10 08:20:10 gpu-server kernel: thermal throttle occurred, GPU temperature 87C
Dec 10 08:22:01 gpu-server kernel: NVRM: Xid 31: Ch 00000000, eng 0x00
Dec 10 08:30:00 gpu-server kernel: ECC uncorrectable error at memory address 0x7f8a3c000000
Dec 10 09:15:33 gpu-server kernel: NVRM: Xid 13: Graphics Engine Exception
Dec 10 09:45:00 gpu-server kernel: NVRM: Xid 48: Double Bit ECC error
'''
        log_path.write_text(sample_content)
        print(f"Created sample log at {log_path}\n")
    
    errors = parse_kernel_log(log_path)
    print(generate_report(errors))
    
    # Exit with error code for monitoring integration
    if any(e["severity"] in ["critical", "high"] for e in (errors if isinstance(errors, list) else [])):
        return 1
    return 0

if __name__ == "__main__":
    exit(main())

