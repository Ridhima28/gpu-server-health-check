"""
Kernel Log Parser Module
Parses system kernel logs for GPU and PCIe hardware error patterns
"""

import re
from typing import Dict, List

class KernelLogParser:
    # Error patterns specific to NVIDIA GPU servers
    ERROR_PATTERNS = {
        "Xid_error": {
            "pattern": re.compile(r"Xid\s+(\d+)", re.IGNORECASE),
            "description": "NVIDIA Xid error (driver level GPU fault)",
            "severity": "high"
        },
        "NVRM_error": {
            "pattern": re.compile(r"NVRM:", re.IGNORECASE),
            "description": "NVIDIA kernel module error",
            "severity": "high"
        },
        "GPU_hang": {
            "pattern": re.compile(r"(GPU|NVIDIA).*(hang|timeout|frozen|reset|fallen off)", re.IGNORECASE),
            "description": "GPU hang or timeout",
            "severity": "high"
        },
        "PCIe_error": {
            "pattern": re.compile(r"(PCIe|PCI Express).*(error|fail|fatal|corrected|uncorrected)", re.IGNORECASE),
            "description": "PCIe bus error (physical connection issue)",
            "severity": "medium"
        },
        "ECC_error": {
            "pattern": re.compile(r"(ECC|memory error|uncorrectable|correctable.*ECC)", re.IGNORECASE),
            "description": "Memory ECC error (RAM failure)",
            "severity": "high"
        },
        "thermal_throttle": {
            "pattern": re.compile(r"(thermal|temperature).*(throttle|shutdown|critical)", re.IGNORECASE),
            "description": "Thermal throttling or overheat",
            "severity": "medium"
        },
        "kernel_oops": {
            "pattern": re.compile(r"(kernel panic|Oops|BUG: unable to handle)", re.IGNORECASE),
            "description": "Kernel crash or panic",
            "severity": "critical"
        }
    }
    
    def __init__(self, log_path: str):
        """
        Initialize kernel log parser
        
        Args:
            log_path: Path to kernel log file (e.g., /var/log/kern.log)
        """
        self.log_path = log_path
        
    def parse(self) -> Dict:
        """
        Parse kernel log for hardware errors
        
        Returns:
            Dictionary with error types and their occurrences
        """
        errors_found = {
            error_type: [] for error_type in self.ERROR_PATTERNS
        }
        
        try:
            with open(self.log_path, 'r') as f:
                for line_num, line in enumerate(f, 1):
                    for error_type, info in self.ERROR_PATTERNS.items():
                        match = info["pattern"].search(line)
                        if match:
                            errors_found[error_type].append({
                                "line_number": line_num,
                                "content": line.strip(),
                                "match_value": match.group(1) if match.groups() else None
                            })
        except FileNotFoundError:
            return {"error": f"Log file not found: {self.log_path}"}
        except PermissionError:
            return {"error": f"Permission denied reading: {self.log_path}"}
        except Exception as e:
            return {"error": str(e)}
            
        return errors_found
    
    def generate_report(self, errors: Dict = None) -> str:
        """
        Generate human readable report from parsed errors
        
        Args:
            errors: Output from parse() method. If None, calls parse()
        """
        if errors is None:
            errors = self.parse()
            
        if "error" in errors:
            return errors["error"]
        
        total_errors = sum(len(errors[err_type]) for err_type in errors)
        
        if total_errors == 0:
            return "No hardware errors detected in kernel logs."
        
        report_lines = [f"Found {total_errors} potential hardware issues:\n"]
        
        for error_type, occurrences in errors.items():
            if occurrences:
                severity = self.ERROR_PATTERNS[error_type]["severity"]
                description = self.ERROR_PATTERNS[error_type]["description"]
                report_lines.append(f"\n  [{severity.upper()}] {error_type}: {description}")
                report_lines.append(f"    {len(occurrences)} occurrence(s)")
                
                # Show first occurrence as example
                first = occurrences[0]
                content_preview = first["content"][:120] + "..." if len(first["content"]) > 120 else first["content"]
                report_lines.append(f"    Example (line {first['line_number']}): {content_preview}")
                
        return "\n".join(report_lines)
    
    def get_error_summary(self) -> Dict:
        """
        Get simplified error summary for health scoring
        
        Returns:
            Dictionary with error counts and critical flag
        """
        errors = self.parse()
        
        if "error" in errors:
            return {"error": errors["error"], "total_errors": 0, "critical_errors": 0}
        
        total_errors = 0
        critical_errors = 0
        
        for error_type, occurrences in errors.items():
            total_errors += len(occurrences)
            if self.ERROR_PATTERNS[error_type]["severity"] in ["high", "critical"]:
                critical_errors += len(occurrences)
                
        return {
            "total_errors": total_errors,
            "critical_errors": critical_errors,
            "has_critical": critical_errors > 0
        }