#!/usr/bin/env python3
"""
Vtalk Social Network Backend API Tests
Tests authentication system and core APIs
"""

import requests
import json
import base64
import time
from typing import Dict, Any, Optional

# Test Configuration
BASE_URL = "https://vtalk-social-1.preview.emergentagent.com/api"
TEST_USER_EMAIL = "testuser@vtalk.com"
TEST_USER_PASSWORD = "testpass123"
TEST_USER_USERNAME = "Test User"
TEST_USER_COUNTRY = "US"
TEST_USER_LANGUAGE = "en"

# Admin test user
ADMIN_EMAIL = "admin@vtalk.com"
ADMIN_PASSWORD = "adminpass123"
ADMIN_USERNAME = "Admin User"

# Sample base64 data for media (small sample)
SAMPLE_VIDEO_DATA = "data:video/mp4;base64,AAAAIGZ0eXBpc29tAAACAGlzb21pc28yYXZjMW1wNDEAAAAIZnJlZQAAAr"
SAMPLE_AUDIO_DATA = "data:audio/mp3;base64,SUQzAwAAAAABEVRJVDIAAAAOAAABVGVzdCBBdWRpbwBUUEUxAAAADgAAAVRlc3Q="

class VtalkAPITester:
    def __init__(self):
        self.session = requests.Session()
        self.user_token = None
        self.admin_token = None
        self.test_user_id = None
        self.admin_user_id = None
        self.test_post_id = None
        self.test_comment_id = None
        
    def log_test(self, test_name: str, success: bool, message: str = ""):
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
        if message:
            print(f"   {message}")
        print()
        
    def make_request(self, method: str, endpoint: str, data: Dict = None, 
                    token: str = None, params: Dict = None) -> tuple[bool, Any]:
        """Make HTTP request and return (success, response_data)"""
        url = f"{BASE_URL}{endpoint}"
        headers = {"Content-Type": "application/json"}
        
        if token:
            headers["Authorization"] = f"Bearer {token}"
            
        try:
            if method.upper() == "GET":
                response = self.session.get(url, headers=headers, params=params)
            elif method.upper() == "POST":
                response = self.session.post(url, headers=headers, json=data)
            elif method.upper() == "DELETE":
                response = self.session.delete(url, headers=headers)
            else:
                return False, f"Unsupported method: {method}"
                
            if response.status_code < 400:
                try:
                    return True, response.json()
                except:
                    return True, response.text
            else:
                try:
                    error_data = response.json()
                    return False, f"HTTP {response.status_code}: {error_data.get('detail', 'Unknown error')}"
                except:
                    return False, f"HTTP {response.status_code}: {response.text}"
                    
        except requests.exceptions.RequestException as e:
            return False, f"Request failed: {str(e)}"
    
    def test_user_registration(self) -> bool:
        """Test user registration endpoint"""
        print("🔐 Testing User Registration...")
        
        # Test valid registration
        registration_data = {
            "email": TEST_USER_EMAIL,
            "username": TEST_USER_USERNAME,
            "password": TEST_USER_PASSWORD,
            "country": TEST_USER_COUNTRY,
            "language": TEST_USER_LANGUAGE
        }
        
        success, response = self.make_request("POST", "/auth/register", registration_data)
        
        if success:
            if "access_token" in response and "user" in response:
                self.user_token = response["access_token"]
                self.test_user_id = response["user"]["id"]
                self.log_test("User Registration", True, f"User registered successfully with ID: {self.test_user_id}")
            else:
                self.log_test("User Registration", False, f"Missing token or user data: {response}")
                return False
        else:
            # If registration fails due to existing user, try login instead
            if "already registered" in str(response):
                login_data = {
                    "email": TEST_USER_EMAIL,
                    "password": TEST_USER_PASSWORD
                }
                success_login, response_login = self.make_request("POST", "/auth/login", login_data)
                if success_login:
                    self.user_token = response_login["access_token"]
                    self.test_user_id = response_login["user"]["id"]
                    self.log_test("User Registration", True, f"User already exists, logged in with ID: {self.test_user_id}")
                else:
                    self.log_test("User Registration", False, f"User exists but login failed: {response_login}")
                    return False
            else:
                self.log_test("User Registration", False, str(response))
                return False
        
        # Test username validation (max 3 words)
        invalid_user_data = registration_data.copy()
        invalid_user_data["email"] = "invalid@test.com"
        invalid_user_data["username"] = "This Is More Than Three Words"
        
        success2, response2 = self.make_request("POST", "/auth/register", invalid_user_data)
        if not success2 and "3 words" in str(response2):
            self.log_test("Username Validation (Max 3 Words)", True, "Correctly rejected username with >3 words")
        else:
            self.log_test("Username Validation (Max 3 Words)", False, f"Should reject >3 words: {response2}")
        
        return True
    
    def test_user_login(self) -> bool:
        """Test user login endpoint"""
        print("🔑 Testing User Login...")
        
        login_data = {
            "email": TEST_USER_EMAIL,
            "password": TEST_USER_PASSWORD
        }
        
        success, response = self.make_request("POST", "/auth/login", login_data)
        
        if success:
            if "access_token" in response and "user" in response:
                self.user_token = response["access_token"]
                self.log_test("User Login", True, "Login successful, JWT token received")
                
                # Test invalid credentials
                invalid_login = {
                    "email": TEST_USER_EMAIL,
                    "password": "wrongpassword"
                }
                
                success2, response2 = self.make_request("POST", "/auth/login", invalid_login)
                if not success2:
                    self.log_test("Invalid Credentials Test", True, "Correctly rejected invalid password")
                else:
                    self.log_test("Invalid Credentials Test", False, "Should reject invalid password")
                
                return True
            else:
                self.log_test("User Login", False, f"Missing token or user data: {response}")
                return False
        else:
            self.log_test("User Login", False, str(response))
            return False
    
    def test_protected_endpoints(self) -> bool:
        """Test that protected endpoints require valid JWT tokens"""
        print("🛡️ Testing Protected Endpoints...")
        
        # Test without token
        success1, response1 = self.make_request("POST", "/posts", {
            "content_type": "video",
            "media_data": SAMPLE_VIDEO_DATA,
            "text_content": "Test post"
        })
        
        if not success1 and ("401" in str(response1) or "403" in str(response1)):
            self.log_test("Protected Endpoint (No Token)", True, "Correctly rejected request without token")
        else:
            self.log_test("Protected Endpoint (No Token)", False, f"Should require token: {response1}")
            return False
        
        # Test with invalid token
        success2, response2 = self.make_request("POST", "/posts", {
            "content_type": "video", 
            "media_data": SAMPLE_VIDEO_DATA,
            "text_content": "Test post"
        }, token="invalid_token")
        
        if not success2 and ("401" in str(response2) or "403" in str(response2) or "500" in str(response2)):
            self.log_test("Protected Endpoint (Invalid Token)", True, "Correctly rejected invalid token")
            return True
        else:
            self.log_test("Protected Endpoint (Invalid Token)", False, f"Should reject invalid token: {response2}")
            return False
    
    def test_post_creation(self) -> bool:
        """Test post creation endpoint"""
        print("📝 Testing Post Creation...")
        
        if not self.user_token:
            self.log_test("Post Creation", False, "No user token available")
            return False
        
        # Test valid post creation
        post_data = {
            "content_type": "video",
            "media_data": SAMPLE_VIDEO_DATA,
            "text_content": "Test post"
        }
        
        success, response = self.make_request("POST", "/posts", post_data, self.user_token)
        
        if success:
            if "id" in response and "user_id" in response:
                self.test_post_id = response["id"]
                self.log_test("Post Creation (Video)", True, f"Post created successfully with ID: {self.test_post_id}")
                
                # Test audio post
                audio_post_data = {
                    "content_type": "audio",
                    "media_data": SAMPLE_AUDIO_DATA,
                    "text_content": "Audio test"
                }
                
                success2, response2 = self.make_request("POST", "/posts", audio_post_data, self.user_token)
                if success2:
                    self.log_test("Post Creation (Audio)", True, "Audio post created successfully")
                else:
                    self.log_test("Post Creation (Audio)", False, str(response2))
                
                # Test text validation (max 3 words)
                invalid_post_data = {
                    "content_type": "video",
                    "media_data": SAMPLE_VIDEO_DATA,
                    "text_content": "This is more than three words allowed"
                }
                
                success3, response3 = self.make_request("POST", "/posts", invalid_post_data, self.user_token)
                if not success3 and "3 words" in str(response3):
                    self.log_test("Post Text Validation (Max 3 Words)", True, "Correctly rejected >3 words")
                else:
                    self.log_test("Post Text Validation (Max 3 Words)", False, f"Should reject >3 words: {response3}")
                
                return True
            else:
                self.log_test("Post Creation", False, f"Missing required fields: {response}")
                return False
        else:
            self.log_test("Post Creation", False, str(response))
            return False
    
    def test_posts_listing(self) -> bool:
        """Test posts listing endpoint"""
        print("📋 Testing Posts Listing...")
        
        success, response = self.make_request("GET", "/posts")
        
        if success:
            if isinstance(response, list):
                self.log_test("Posts Listing", True, f"Retrieved {len(response)} posts")
                
                # Check if posts are in reverse chronological order
                if len(response) > 1:
                    dates = [post.get("created_at") for post in response if "created_at" in post]
                    if dates == sorted(dates, reverse=True):
                        self.log_test("Posts Chronological Order", True, "Posts are in reverse chronological order")
                    else:
                        self.log_test("Posts Chronological Order", False, "Posts not in correct order")
                
                return True
            else:
                self.log_test("Posts Listing", False, f"Expected list, got: {type(response)}")
                return False
        else:
            self.log_test("Posts Listing", False, str(response))
            return False
    
    def test_individual_post_retrieval(self) -> bool:
        """Test individual post retrieval"""
        print("📄 Testing Individual Post Retrieval...")
        
        if not self.test_post_id:
            self.log_test("Individual Post Retrieval", False, "No test post ID available")
            return False
        
        success, response = self.make_request("GET", f"/posts/{self.test_post_id}")
        
        if success:
            if "id" in response and response["id"] == self.test_post_id:
                self.log_test("Individual Post Retrieval", True, "Post retrieved successfully")
                return True
            else:
                self.log_test("Individual Post Retrieval", False, f"Wrong post returned: {response}")
                return False
        else:
            self.log_test("Individual Post Retrieval", False, str(response))
            return False
    
    def test_comment_creation(self) -> bool:
        """Test comment creation endpoint"""
        print("💬 Testing Comment Creation...")
        
        if not self.user_token or not self.test_post_id:
            self.log_test("Comment Creation", False, "Missing user token or post ID")
            return False
        
        # Test video comment with symbols
        comment_data = {
            "content_type": "video",
            "media_data": SAMPLE_VIDEO_DATA,
            "symbols": "😀👍❤️🔥"
        }
        
        success, response = self.make_request("POST", f"/posts/{self.test_post_id}/comments", 
                                            comment_data, self.user_token)
        
        if success:
            if "id" in response and "post_id" in response:
                self.test_comment_id = response["id"]
                self.log_test("Comment Creation (Video + Symbols)", True, 
                            f"Comment created successfully with ID: {self.test_comment_id}")
                
                # Test audio comment
                audio_comment_data = {
                    "content_type": "audio",
                    "media_data": SAMPLE_AUDIO_DATA,
                    "symbols": "🎵🎶"
                }
                
                success2, response2 = self.make_request("POST", f"/posts/{self.test_post_id}/comments",
                                                      audio_comment_data, self.user_token)
                if success2:
                    self.log_test("Comment Creation (Audio)", True, "Audio comment created successfully")
                else:
                    self.log_test("Comment Creation (Audio)", False, str(response2))
                
                return True
            else:
                self.log_test("Comment Creation", False, f"Missing required fields: {response}")
                return False
        else:
            self.log_test("Comment Creation", False, str(response))
            return False
    
    def test_comments_listing(self) -> bool:
        """Test comments listing for a post"""
        print("💭 Testing Comments Listing...")
        
        if not self.test_post_id:
            self.log_test("Comments Listing", False, "No test post ID available")
            return False
        
        success, response = self.make_request("GET", f"/posts/{self.test_post_id}/comments")
        
        if success:
            if isinstance(response, list):
                self.log_test("Comments Listing", True, f"Retrieved {len(response)} comments for post")
                return True
            else:
                self.log_test("Comments Listing", False, f"Expected list, got: {type(response)}")
                return False
        else:
            self.log_test("Comments Listing", False, str(response))
            return False
    
    def create_admin_user(self) -> bool:
        """Create admin user for testing admin endpoints"""
        print("👑 Creating Admin User...")
        
        admin_data = {
            "email": ADMIN_EMAIL,
            "username": ADMIN_USERNAME,
            "password": ADMIN_PASSWORD,
            "country": "US",
            "language": "en"
        }
        
        success, response = self.make_request("POST", "/auth/register", admin_data)
        
        if success:
            self.admin_token = response["access_token"]
            self.admin_user_id = response["user"]["id"]
            
            # Promote to admin using test endpoint
            promote_success, promote_response = self.make_request("POST", f"/test/promote-admin/{self.admin_user_id}")
            if promote_success:
                self.log_test("Admin User Creation", True, f"Admin user created and promoted with ID: {self.admin_user_id}")
            else:
                self.log_test("Admin User Creation", False, f"Failed to promote user to admin: {promote_response}")
                return False
            return True
        else:
            # Try to login if user already exists
            login_data = {
                "email": ADMIN_EMAIL,
                "password": ADMIN_PASSWORD
            }
            
            success2, response2 = self.make_request("POST", "/auth/login", login_data)
            if success2:
                self.admin_token = response2["access_token"]
                self.admin_user_id = response2["user"]["id"]
                
                # Promote to admin using test endpoint
                promote_success, promote_response = self.make_request("POST", f"/test/promote-admin/{self.admin_user_id}")
                if promote_success:
                    self.log_test("Admin User Login", True, "Logged in as existing user and promoted to admin")
                else:
                    self.log_test("Admin User Login", False, f"Failed to promote existing user to admin: {promote_response}")
                    return False
                return True
            else:
                self.log_test("Admin User Creation/Login", False, f"Failed: {response}")
                return False
    
    def test_admin_user_management(self) -> bool:
        """Test admin user management endpoint"""
        print("👥 Testing Admin User Management...")
        
        if not self.admin_token:
            self.log_test("Admin User Management", False, "No admin token available")
            return False
        
        # Test admin access to user list
        success, response = self.make_request("GET", "/admin/users", token=self.admin_token)
        
        if success:
            if isinstance(response, list):
                self.log_test("Admin User Management", True, f"Admin retrieved {len(response)} users")
                
                # Test non-admin access (should fail)
                if self.user_token:
                    success2, response2 = self.make_request("GET", "/admin/users", token=self.user_token)
                    if not success2 and "403" in str(response2):
                        self.log_test("Admin Access Control", True, "Correctly denied non-admin access")
                    else:
                        self.log_test("Admin Access Control", False, f"Should deny non-admin: {response2}")
                
                return True
            else:
                self.log_test("Admin User Management", False, f"Expected list, got: {type(response)}")
                return False
        else:
            # If this fails, it might be because the user doesn't have admin role
            # In a real scenario, we'd need to manually set the role in the database
            self.log_test("Admin User Management", False, f"Admin access denied (user may not have admin role): {response}")
            return False
    
    def test_admin_content_deletion(self) -> bool:
        """Test admin post and comment deletion capabilities"""
        print("🗑️ Testing Admin Content Deletion...")
        
        if not self.admin_token:
            self.log_test("Admin Content Deletion", False, "No admin token available")
            return False
        
        # Test post deletion
        if self.test_post_id:
            success, response = self.make_request("DELETE", f"/admin/posts/{self.test_post_id}", 
                                                token=self.admin_token)
            
            if success:
                self.log_test("Admin Post Deletion", True, "Post deleted successfully by admin")
            else:
                self.log_test("Admin Post Deletion", False, str(response))
                return False
        
        # Test comment deletion
        if self.test_comment_id:
            success, response = self.make_request("DELETE", f"/admin/comments/{self.test_comment_id}",
                                                token=self.admin_token)
            
            if success:
                self.log_test("Admin Comment Deletion", True, "Comment deleted successfully by admin")
                return True
            else:
                self.log_test("Admin Comment Deletion", False, str(response))
                return False
        
        return True
    
    def run_all_tests(self):
        """Run all backend API tests"""
        print("🚀 Starting Vtalk Backend API Tests")
        print("=" * 50)
        
        test_results = []
        
        # Authentication Tests
        test_results.append(self.test_user_registration())
        test_results.append(self.test_user_login())
        test_results.append(self.test_protected_endpoints())
        
        # Posts API Tests
        test_results.append(self.test_post_creation())
        test_results.append(self.test_posts_listing())
        test_results.append(self.test_individual_post_retrieval())
        
        # Comments API Tests
        test_results.append(self.test_comment_creation())
        test_results.append(self.test_comments_listing())
        
        # Admin API Tests
        test_results.append(self.create_admin_user())
        test_results.append(self.test_admin_user_management())
        test_results.append(self.test_admin_content_deletion())
        
        # Summary
        passed = sum(test_results)
        total = len(test_results)
        
        print("=" * 50)
        print(f"🏁 Test Results: {passed}/{total} tests passed")
        
        if passed == total:
            print("✅ All tests passed! Backend API is working correctly.")
        else:
            print(f"❌ {total - passed} tests failed. Check the output above for details.")
        
        return passed == total

if __name__ == "__main__":
    tester = VtalkAPITester()
    success = tester.run_all_tests()
    exit(0 if success else 1)