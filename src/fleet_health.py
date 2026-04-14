#!/usr/bin/env python3
"""
GPU Server Fleet Health Check Tool
Main entry point for the health monitoring tool
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

# Add parent directory to path so imports work
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.bmc_checker import BMCChecker
from src.log_parser import KernelLogParser

class GPUHealthChecker:
    def __init__(self, redfish_url: str = None, kernel_log_path: str = None):
        """
        Initialize the GPU health checker
        
        Args:
            redfish_url: BMC Redfish API URL
            kernel_log_path: Path to kernel log file
        """
        self.redfish_url = redfish_url or "http://localhost:8000/redfish/v1"
        self.kernel_log_path = kernel_log_path or str(Path(__file__).parent.parent / "tests" / "sample_kern.log")
        
        self.bmc_checker = BMCChecker(self.redfish_url)
        self.log_parser = KernelLogParser(self.kernel_log_path)
        
    def check_all(self) -> Dict:
        """Run all health checks and return complete report"""
        report = {
            "timestamp": datetime.now().isoformat(),
            "bmc_status": None,
            "kernel_errors": None,
            "health_score": "unknown",
            "summary": ""
        }
        
        # Check BMC
        bmc_summary = self.bmc_checker.get_health_summary()
        report["bmc_status"] = bmc_summary
        
        # Parse kernel logs
        kernel_errors = self.log_parser.parse()
        kernel_summary = self.log_parser.get_error_summary()
        report["kernel_errors"] = {
            "raw_errors": kernel_errors if not isinstance(kernel_errors, dict) or "error" not in kernel_errors else None,
            "summary": kernel_summary
        }
        
        # Calculate health score
        report["health_score"] = self._calculate_health_score(bmc_summary, kernel_summary)
        
        # Generate summary text
        report["summary"] = self._generate_summary(report)
        
        return report
    
    def _calculate_health_score(self, bmc_summary: Dict, kernel_summary: Dict) -> str:
        """Calculate overall health score"""
        
        # Check for critical kernel errors
        if kernel_summary.get("has_critical"):
            return "critical"
        
        # Check for any kernel errors
        if kernel_summary.get("total_errors", 0) > 0:
            return "degraded"
        
        # Check BMC reachability
        if not bmc_summary.get("reachable"):
            return "degraded"
        
        # Check for BMC warnings (high temps)
        if bmc_summary.get("summary_text") and "WARNING" in bmc_summary["summary_text"]:
            return "degraded"
        
        return "healthy"
    
    def _generate_summary(self, report: Dict) -> str:
        """Generate human readable summary"""
        parts = []
        
        # BMC status
        if report["bmc_status"].get("reachable"):
            parts.append(f"BMC OK: {report['bmc_status'].get('summary_text', 'no telemetry')}")
        else:
            parts.append(f"BMC UNREACHABLE: {report['bmc_status'].get('summary_text', 'unknown error')}")
        
        # Kernel errors
        kernel_summary = report["kernel_errors"].get("summary", {})
        total_errors = kernel_summary.get("total_errors", 0)
        critical_errors = kernel_summary.get("critical_errors", 0)
        
        if total_errors == 0:
            parts.append("Kernel logs: clean")
        else:
            parts.append(f"Kernel logs: {total_errors} errors ({critical_errors} critical)")
        
        # Health score
        parts.append(f"Health: {report['health_score'].upper()}")
        
        return " | ".join(parts)

def main():
    parser = argparse.ArgumentParser(
        description="GPU Server Fleet Health Monitoring Tool",
        epilog="Example: python3 fleet_health.py --json | tee health_report.json"
    )
    
    parser.add_argument(
        "--redfish-url",
        type=str,
        default="http://localhost:8000/redfish/v1",
        help="BMC Redfish API URL (default: http://localhost:8000/redfish/v1)"
    )
    
    parser.add_argument(
        "--log-path",
        type=str,
        help="Path to kernel log file (default: tests/sample_kern.log)"
    )
    
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output report as JSON"
    )
    
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress verbose output (only JSON or minimal output)"
    )
    
    args = parser.parse_args()
    
    # Create checker instance
    checker = GPUHealthChecker(args.redfish_url, args.log_path)
    
    # Run health check
    report = checker.check_all()
    
    # Output results
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print("\n" + "=" * 60)
        print("GPU SERVER HEALTH REPORT")
        print("=" * 60)
        print(f"Timestamp: {report['timestamp']}")
        print(f"\n{report['summary']}")
        
        if not args.quiet and report["kernel_errors"].get("raw_errors"):
            print("\n--- Kernel Log Details ---")
            print(report["kernel_errors"]["raw_errors"])
        
        print("\n" + "=" * 60)
        
    # Exit with non-zero code for unhealthy servers
    if report["health_score"] in ["critical", "degraded"]:
        sys.exit(1)
    else:
        sys.exit(0)

if __name__ == "__main__":
    main()