"""
NETWORX API Test Script
Demonstrates how to use the NETWORX mobile app APIs
"""

import requests
import json

class NetworkxAPITest:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        self.session = requests.Session()
        self.api_key = None
        self.api_secret = None
    
    def login(self, username, password):
        """Test login API"""
        url = f"{self.base_url}/api/method/networx.networx.api.login"
        data = {
            "usr": username,
            "pwd": password
        }
        
        response = self.session.post(url, data=data)
        result = response.json()
        
        if result.get("message", {}).get("success"):
            tokens = result["message"]["tokens"]
            self.api_key = tokens["api_key"]
            self.api_secret = tokens["api_secret"]
            print("✅ Login successful!")
            return result["message"]
        else:
            print("❌ Login failed:", result)
            return None
    
    def get_dashboard(self):
        """Test dashboard API"""
        url = f"{self.base_url}/api/method/networx.networx.api.get_dashboard_data"
        headers = {
            "Authorization": f"token {self.api_key}:{self.api_secret}"
        }
        
        response = self.session.get(url, headers=headers)
        result = response.json()
        print("📊 Dashboard Data:", json.dumps(result, indent=2))
        return result
    
    def get_jobs(self, page=1, page_size=10):
        """Test jobs listing API"""
        url = f"{self.base_url}/api/method/networx.networx.api.get_job_opportunities"
        params = {
            "page": page,
            "page_size": page_size
        }
        
        response = self.session.get(url, params=params)
        result = response.json()
        print("💼 Jobs List:", json.dumps(result, indent=2))
        return result
    
    def get_courses(self, page=1, page_size=10):
        """Test courses listing API"""
        url = f"{self.base_url}/api/method/networx.networx.api.get_courses"
        params = {
            "page": page,
            "page_size": page_size
        }
        
        response = self.session.get(url, params=params)
        result = response.json()
        print("📚 Courses List:", json.dumps(result, indent=2))
        return result
    
    def search(self, query, search_type="all"):
        """Test search API"""
        url = f"{self.base_url}/api/method/networx.networx.api.search"
        params = {
            "query": query,
            "search_type": search_type
        }
        
        response = self.session.get(url, params=params)
        result = response.json()
        print(f"🔍 Search Results for '{query}':", json.dumps(result, indent=2))
        return result
    
    def get_profile(self):
        """Test user profile API"""
        url = f"{self.base_url}/api/method/networx.networx.api.get_user_profile"
        headers = {
            "Authorization": f"token {self.api_key}:{self.api_secret}"
        }
        
        response = self.session.get(url, headers=headers)
        result = response.json()
        print("👤 User Profile:", json.dumps(result, indent=2))
        return result
    
    def run_tests(self, username, password):
        """Run all API tests"""
        print("🚀 Starting NETWORX API Tests...")
        print("=" * 50)
        
        # Test login
        login_result = self.login(username, password)
        if not login_result:
            print("❌ Cannot proceed without successful login")
            return
        
        print("\n" + "=" * 50)
        
        # Test dashboard
        self.get_dashboard()
        
        print("\n" + "=" * 50)
        
        # Test jobs
        self.get_jobs()
        
        print("\n" + "=" * 50)
        
        # Test courses
        self.get_courses()
        
        print("\n" + "=" * 50)
        
        # Test search
        self.search("python")
        
        print("\n" + "=" * 50)
        
        # Test profile
        self.get_profile()
        
        print("\n✅ All tests completed!")

# Example usage
if __name__ == "__main__":
    # Initialize test client
    api_test = NetworkxAPITest("http://localhost:8000")
    
    # Run tests (replace with actual credentials)
    api_test.run_tests("test@example.com", "password")
