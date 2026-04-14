# GPU Server Fleet Health Monitoring Tool

A Python diagnostic tool for GPU server infrastructure that queries BMC Redfish APIs and parses kernel logs to detect hardware failures. Built for Infrastructure Engineer roles at companies deploying large scale GPU clusters (Crusoe, CoreWeave, Lambda Labs).

## Features

- Query BMC via Redfish API for temperature, fan speed, and voltage data
- Parse kernel logs for GPU and PCIe error patterns (Xid, NVRM, ECC, thermal throttle)
- Generate health scores (healthy, degraded, critical)
- JSON output for integration with monitoring systems

## Why This Project

This tool directly simulates the work of Fleet Operations teams at AI infrastructure companies. It demonstrates:

- Redfish API familiarity for BMC communication
- Linux kernel log analysis for hardware troubleshooting
- Ability to distinguish between hardware failures and firmware bugs

## Quick Start

### Prerequisites

- Python 3.8 or higher
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/Ridhima28/gpu-server-health-check.git
cd gpu-server-health-check

# Run setup script
chmod +x setup.sh
./setup.sh