import pytest
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
import requests

# 测试我们的简化API
class TestSimpleAPI:
    
    @pytest.fixture
    def api_base_url(self):
        return "http://localhost:8001"
    
    def test_health_check(self, api_base_url):
        """测试健康检查端点"""
        try:
            response = requests.get(f"{api_base_url}/health")
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "healthy"
            assert "service" in data
        except requests.exceptions.ConnectionError:
            pytest.skip("API服务未运行，跳过测试")
    
    def test_root_endpoint(self, api_base_url):
        """测试根端点"""
        try:
            response = requests.get(f"{api_base_url}/")
            assert response.status_code == 200
            data = response.json()
            assert "message" in data
            assert data["status"] == "ok"
        except requests.exceptions.ConnectionError:
            pytest.skip("API服务未运行，跳过测试")
    
    def test_dashboard_overview(self, api_base_url):
        """测试仪表盘概览API"""
        try:
            response = requests.get(f"{api_base_url}/api/v1/dashboard/overview")
            assert response.status_code == 200
            data = response.json()
            
            # 验证响应结构
            assert data["status"] == "success"
            assert "data" in data
            assert "total_accounts" in data["data"]
            assert "total_keywords" in data["data"]
            assert "avg_engagement_rate" in data["data"]
            
            # 验证数据类型
            assert isinstance(data["data"]["total_accounts"], int)
            assert isinstance(data["data"]["avg_engagement_rate"], (int, float))
            
        except requests.exceptions.ConnectionError:
            pytest.skip("API服务未运行，跳过测试")
    
    def test_dashboard_recommendations(self, api_base_url):
        """测试仪表盘推荐API"""
        try:
            response = requests.get(f"{api_base_url}/api/v1/dashboard/recommendations")
            assert response.status_code == 200
            data = response.json()
            
            # 验证响应结构
            assert data["status"] == "success"
            assert "data" in data
            assert "content_suggestions" in data["data"]
            assert "trending_topics" in data["data"]
            assert "recommended_accounts" in data["data"]
            
            # 验证内容建议结构
            suggestions = data["data"]["content_suggestions"]
            assert isinstance(suggestions, list)
            if suggestions:
                assert "title" in suggestions[0]
                assert "category" in suggestions[0]
                assert "trend_score" in suggestions[0]
                
        except requests.exceptions.ConnectionError:
            pytest.skip("API服务未运行，跳过测试")
    
    def test_accounts_list(self, api_base_url):
        """测试账号列表API"""
        try:
            response = requests.get(f"{api_base_url}/api/v1/accounts")
            assert response.status_code == 200
            data = response.json()
            
            # 验证响应结构
            assert data["status"] == "success"
            assert "data" in data
            assert isinstance(data["data"], list)
            
            # 验证账号数据结构
            if data["data"]:
                account = data["data"][0]
                assert "account_id" in account
                assert "nickname" in account
                assert "follower_count" in account
                assert "engagement_rate" in account
                
        except requests.exceptions.ConnectionError:
            pytest.skip("API服务未运行，跳过测试")
    
    def test_account_detail(self, api_base_url):
        """测试账号详情API"""
        try:
            response = requests.get(f"{api_base_url}/api/v1/accounts/acc_001")
            assert response.status_code == 200
            data = response.json()
            
            # 验证响应结构
            assert data["status"] == "success"
            assert "data" in data
            
            # 验证账号详情数据
            account = data["data"]
            assert account["account_id"] == "acc_001"
            assert "nickname" in account
            assert "follower_count" in account
            assert "tags" in account
            assert isinstance(account["tags"], list)
            
        except requests.exceptions.ConnectionError:
            pytest.skip("API服务未运行，跳过测试")
    
    def test_account_detail_not_found(self, api_base_url):
        """测试不存在的账号详情"""
        try:
            response = requests.get(f"{api_base_url}/api/v1/accounts/nonexistent")
            assert response.status_code == 200  # 我们的API返回200但status为error
            data = response.json()
            assert data["status"] == "error"
            assert "不存在" in data["message"]
            
        except requests.exceptions.ConnectionError:
            pytest.skip("API服务未运行，跳过测试")
    
    def test_keywords_list(self, api_base_url):
        """测试关键词列表API"""
        try:
            response = requests.get(f"{api_base_url}/api/v1/keywords")
            assert response.status_code == 200
            data = response.json()
            
            # 验证响应结构
            assert data["status"] == "success"
            assert "data" in data
            assert isinstance(data["data"], list)
            
            # 验证关键词数据结构
            if data["data"]:
                keyword = data["data"][0]
                assert "id" in keyword  # 修复后应该有id字段
                assert "keyword" in keyword
                assert "heat_score" in keyword
                assert "trend_direction" in keyword
                
        except requests.exceptions.ConnectionError:
            pytest.skip("API服务未运行，跳过测试")
    
    def test_add_account(self, api_base_url):
        """测试添加账号API"""
        try:
            response = requests.post(f"{api_base_url}/api/v1/accounts")
            assert response.status_code == 200
            data = response.json()
            
            # 验证响应结构
            assert data["status"] == "success"
            assert "添加成功" in data["message"]
            assert "data" in data
            
        except requests.exceptions.ConnectionError:
            pytest.skip("API服务未运行，跳过测试")
    
    def test_add_keyword(self, api_base_url):
        """测试添加关键词API"""
        try:
            response = requests.post(f"{api_base_url}/api/v1/keywords")
            assert response.status_code == 200
            data = response.json()
            
            # 验证响应结构
            assert data["status"] == "success"
            assert "添加成功" in data["message"]
            
        except requests.exceptions.ConnectionError:
            pytest.skip("API服务未运行，跳过测试")
    
    def test_auth_register(self, api_base_url):
        """测试注册API"""
        try:
            response = requests.post(f"{api_base_url}/api/v1/auth/register")
            assert response.status_code == 200
            data = response.json()
            
            # 验证响应结构
            assert data["status"] == "success"
            assert "注册成功" in data["message"]
            assert "data" in data
            assert "username" in data["data"]
            
        except requests.exceptions.ConnectionError:
            pytest.skip("API服务未运行，跳过测试")
    
    def test_auth_login(self, api_base_url):
        """测试登录API"""
        try:
            response = requests.post(f"{api_base_url}/api/v1/auth/login")
            assert response.status_code == 200
            data = response.json()
            
            # 验证响应结构
            assert data["status"] == "success"
            assert "登录成功" in data["message"]
            assert "data" in data
            assert "access_token" in data["data"]
            assert "user" in data["data"]
            
        except requests.exceptions.ConnectionError:
            pytest.skip("API服务未运行，跳过测试")

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
