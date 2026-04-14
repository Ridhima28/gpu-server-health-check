"""
BMC Checker Module
Queries server BMC using Redfish API for hardware telemetry
"""

import requests
from typing import Dict, Optional

class BMCChecker:
    def __init__(self, redfish_url: str, username: str = None, password: str = None):
        """
        Initialize BMC checker
        
        Args:
            redfish_url: Base URL of the Redfish API (e.g., http://localhost:8000/redfish/v1)
            username: Optional username for authenticated BMCs
            password: Optional password for authenticated BMCs
        """
        self.redfish_url = redfish_url.rstrip('/')
        self.auth = (username, password) if username and password else None
        self.headers = {"Content-Type": "application/json"}
        
    def check_reachable(self) -> Dict:
        """Check if BMC is reachable via Redfish API"""
        result = {
            "reachable": False,
            "error": None,
            "data": None
        }
        
        try:
            # Try to get service root to verify connectivity
            response = requests.get(
                self.redfish_url,
                headers=self.headers,
                auth=self.auth,
                timeout=5,
                verify=False  # For self-signed certs in lab environments
            )
            
            if response.status_code == 200:
                result["reachable"] = True
                result["data"] = response.json()
            else:
                result["error"] = f"HTTP {response.status_code}: {response.text[:100]}"
                
        except requests.exceptions.ConnectionError:
            result["error"] = "Connection refused. Is the mockup server running?"
        except requests.exceptions.Timeout:
            result["error"] = "Connection timeout"
        except Exception as e:
            result["error"] = str(e)
            
        return result
    
    def get_chassis_thermal(self) -> Dict:
        """Fetch temperature and fan data from BMC"""
        result = {
            "success": False,
            "temperatures": [],
            "fans": [],
            "error": None
        }
        
        try:
            # Try common Redfish endpoints for thermal data
            endpoints = [
                f"{self.redfish_url}/Chassis/1/Thermal",
                f"{self.redfish_url}/Chassis/thermal",
                f"{self.redfish_url}/Chassis/1/Sensors"
            ]
            
            for endpoint in endpoints:
                response = requests.get(
                    endpoint,
                    headers=self.headers,
                    auth=self.auth,
                    timeout=5,
                    verify=False
                )
                
                if response.status_code == 200:
                    data = response.json()
                    result["success"] = True
                    result["temperatures"] = data.get("Temperatures", [])
                    result["fans"] = data.get("Fans", [])
                    break
                elif response.status_code == 404:
                    continue
                else:
                    result["error"] = f"HTTP {response.status_code}"
                    
        except Exception as e:
            result["error"] = str(e)
            
        return result
    
    def get_chassis_power(self) -> Dict:
        """Fetch power and voltage data from BMC"""
        result = {
            "success": False,
            "power_control": [],
            "voltages": [],
            "error": None
        }
        
        try:
            endpoints = [
                f"{self.redfish_url}/Chassis/1/Power",
                f"{self.redfish_url}/Chassis/power"
            ]
            
            for endpoint in endpoints:
                response = requests.get(
                    endpoint,
                    headers=self.headers,
                    auth=self.auth,
                    timeout=5,
                    verify=False
                )
                
                if response.status_code == 200:
                    data = response.json()
                    result["success"] = True
                    result["power_control"] = data.get("PowerControl", [])
                    result["voltages"] = data.get("Voltages", [])
                    break
                elif response.status_code == 404:
                    continue
                else:
                    result["error"] = f"HTTP {response.status_code}"
                    
        except Exception as e:
            result["error"] = str(e)
            
        return result
    
    def get_health_summary(self) -> Dict:
        """Get a summary of BMC health data"""
        summary = {
            "reachable": False,
            "thermal": None,
            "power": None,
            "summary_text": ""
        }
        
        # Check reachability first
        reachable_check = self.check_reachable()
        summary["reachable"] = reachable_check["reachable"]
        
        if not summary["reachable"]:
            summary["summary_text"] = f"BMC unreachable: {reachable_check['error']}"
            return summary
        
        # Get thermal and power data
        thermal = self.get_chassis_thermal()
        power = self.get_chassis_power()
        
        summary["thermal"] = thermal
        summary["power"] = power
        
        # Generate human readable summary
        text_parts = []
        
        if thermal["success"]:
            temp_count = len(thermal["temperatures"])
            fan_count = len(thermal["fans"])
            text_parts.append(f"{temp_count} temp sensors, {fan_count} fans")
            
            # Check for high temperatures
            for temp in thermal["temperatures"]:
                reading = temp.get("ReadingCelsius")
                name = temp.get("Name", "unknown")
                if reading and reading > 80:
                    text_parts.append(f"WARNING: {name} at {reading}°C")
                    
        if power["success"]:
            volt_count = len(power["voltages"])
            text_parts.append(f"{volt_count} voltage sensors")
            
        summary["summary_text"] = " | ".join(text_parts) if text_parts else "No telemetry data available"
        
        return summary