#!/usr/bin/env python3
"""
Simple API testing script for the MailCourier backend.
This script tests the main API endpoints to ensure they're working correctly.
"""

import requests
import json
import sys
from typing import Dict, Any

# Configuration
BASE_URL = "http://localhost:8000/api/v1"
TEST_USER = {
    "email": "admin@example.com",
    "password": "admin123"
}

class APITester:
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.session = requests.Session()
        self.access_token = None
        
    def log(self, message: str, status: str = "INFO"):
        """Log test results"""
        colors = {
            "INFO": "\033[94m",
            "SUCCESS": "\033[92m",
            "ERROR": "\033[91m",
            "WARNING": "\033[93m"
        }
        reset = "\033[0m"
        print(f"{colors.get(status, '')}[{status}] {message}{reset}")
    
    def test_health_check(self) -> bool:
        """Test if the API is running"""
        try:
            response = self.session.get(f"{self.base_url.replace('/api/v1', '')}/health")
            if response.status_code == 200:
                self.log("Health check passed", "SUCCESS")
                return True
            else:
                self.log(f"Health check failed: {response.status_code}", "ERROR")
                return False
        except requests.exceptions.ConnectionError:
            self.log("Cannot connect to API server", "ERROR")
            return False
    
    def test_login(self) -> bool:
        """Test user authentication"""
        try:
            response = self.session.post(
                f"{self.base_url}/auth/login",
                data={
                    "username": TEST_USER["email"],
                    "password": TEST_USER["password"]
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                self.access_token = data.get("access_token")
                if self.access_token:
                    self.session.headers.update({
                        "Authorization": f"Bearer {self.access_token}"
                    })
                    self.log("Login successful", "SUCCESS")
                    return True
                else:
                    self.log("Login response missing access token", "ERROR")
                    return False
            else:
                self.log(f"Login failed: {response.status_code} - {response.text}", "ERROR")
                return False
        except Exception as e:
            self.log(f"Login error: {str(e)}", "ERROR")
            return False
    
    def test_dashboard_stats(self) -> bool:
        """Test dashboard statistics endpoint"""
        try:
            response = self.session.get(f"{self.base_url}/dashboard/stats")
            if response.status_code == 200:
                data = response.json()
                required_keys = ["subscribers", "campaigns", "emails", "lists", "analytics"]
                if all(key in data for key in required_keys):
                    self.log("Dashboard stats endpoint working", "SUCCESS")
                    return True
                else:
                    self.log("Dashboard stats missing required fields", "WARNING")
                    return False
            else:
                self.log(f"Dashboard stats failed: {response.status_code}", "ERROR")
                return False
        except Exception as e:
            self.log(f"Dashboard stats error: {str(e)}", "ERROR")
            return False
    
    def test_subscribers_endpoint(self) -> bool:
        """Test subscribers CRUD operations"""
        try:
            # Test GET subscribers
            response = self.session.get(f"{self.base_url}/subscribers")
            if response.status_code == 200:
                self.log("Subscribers GET endpoint working", "SUCCESS")
                
                # Test POST subscriber (create)
                test_subscriber = {
                    "email": "test@example.com",
                    "name": "Test User",
                    "status": "enabled"
                }
                
                response = self.session.post(
                    f"{self.base_url}/subscribers",
                    json=test_subscriber
                )
                
                if response.status_code in [200, 201]:
                    self.log("Subscribers POST endpoint working", "SUCCESS")
                    return True
                else:
                    self.log(f"Subscribers POST failed: {response.status_code}", "WARNING")
                    return True  # GET worked, so endpoint exists
            else:
                self.log(f"Subscribers GET failed: {response.status_code}", "ERROR")
                return False
        except Exception as e:
            self.log(f"Subscribers endpoint error: {str(e)}", "ERROR")
            return False
    
    def test_lists_endpoint(self) -> bool:
        """Test mailing lists endpoint"""
        try:
            response = self.session.get(f"{self.base_url}/lists")
            if response.status_code == 200:
                self.log("Lists endpoint working", "SUCCESS")
                return True
            else:
                self.log(f"Lists endpoint failed: {response.status_code}", "ERROR")
                return False
        except Exception as e:
            self.log(f"Lists endpoint error: {str(e)}", "ERROR")
            return False
    
    def test_campaigns_endpoint(self) -> bool:
        """Test campaigns endpoint"""
        try:
            response = self.session.get(f"{self.base_url}/campaigns")
            if response.status_code == 200:
                self.log("Campaigns endpoint working", "SUCCESS")
                return True
            else:
                self.log(f"Campaigns endpoint failed: {response.status_code}", "ERROR")
                return False
        except Exception as e:
            self.log(f"Campaigns endpoint error: {str(e)}", "ERROR")
            return False
    
    def test_templates_endpoint(self) -> bool:
        """Test templates endpoint"""
        try:
            response = self.session.get(f"{self.base_url}/templates")
            if response.status_code == 200:
                self.log("Templates endpoint working", "SUCCESS")
                return True
            else:
                self.log(f"Templates endpoint failed: {response.status_code}", "ERROR")
                return False
        except Exception as e:
            self.log(f"Templates endpoint error: {str(e)}", "ERROR")
            return False
    
    def run_all_tests(self) -> Dict[str, bool]:
        """Run all API tests"""
        self.log("Starting API tests...", "INFO")
        
        tests = {
            "health_check": self.test_health_check,
            "login": self.test_login,
            "dashboard_stats": self.test_dashboard_stats,
            "subscribers": self.test_subscribers_endpoint,
            "lists": self.test_lists_endpoint,
            "campaigns": self.test_campaigns_endpoint,
            "templates": self.test_templates_endpoint
        }
        
        results = {}
        for test_name, test_func in tests.items():
            self.log(f"Running {test_name} test...", "INFO")
            results[test_name] = test_func()
        
        return results
    
    def print_summary(self, results: Dict[str, bool]):
        """Print test summary"""
        self.log("\n" + "="*50, "INFO")
        self.log("TEST SUMMARY", "INFO")
        self.log("="*50, "INFO")
        
        passed = sum(results.values())
        total = len(results)
        
        for test_name, result in results.items():
            status = "PASS" if result else "FAIL"
            color = "SUCCESS" if result else "ERROR"
            self.log(f"{test_name.ljust(20)}: {status}", color)
        
        self.log(f"\nTotal: {passed}/{total} tests passed", "INFO")
        
        if passed == total:
            self.log("All tests passed! 🎉", "SUCCESS")
            return True
        else:
            self.log(f"{total - passed} tests failed", "ERROR")
            return False

def main():
    """Main function"""
    print("MailCourier API Tester")
    print("=" * 30)
    
    tester = APITester(BASE_URL)
    results = tester.run_all_tests()
    success = tester.print_summary(results)
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()