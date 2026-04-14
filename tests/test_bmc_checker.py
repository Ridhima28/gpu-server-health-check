"""
Unit tests for BMC Checker module
"""

import unittest
import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.bmc_checker import BMCChecker

class TestBMCChecker(unittest.TestCase):
    
    def test_init(self):
        """Test BMCChecker initialization"""
        checker = BMCChecker("http://test.com/redfish/v1")
        self.assertEqual(checker.redfish_url, "http://test.com/redfish/v1")
        
    def test_check_reachable_invalid_url(self):
        """Test reachability with invalid URL"""
        checker = BMCChecker("http://invalid.url.that.does.not.exist:9999")
        result = checker.check_reachable()
        self.assertFalse(result["reachable"])
        self.assertIsNotNone(result["error"])
        
    def test_error_patterns_exist(self):
        """Test that error patterns are defined"""
        from src.log_parser import KernelLogParser
        self.assertTrue(len(KernelLogParser.ERROR_PATTERNS) > 0)
        
if __name__ == "__main__":
    unittest.main()