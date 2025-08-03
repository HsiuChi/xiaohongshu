import pytest
import requests
import time
import json

class TestE2EAPIFlow:
    """端到端API测试 - 测试完整的用户流程"""
    
    @pytest.fixture
    def api_base_url(self):
        return "http://localhost:8001"
    
    @pytest.fixture
    def session(self):
        """创建一个会话来保持cookies"""
        return requests.Session()
    
    def test_complete_user_flow(self, api_base_url, session):
        """测试完整的用户流程：注册 -> 登录 -> 查看仪表盘 -> 管理账号 -> 管理关键词"""
        
        # 步骤1: 健康检查
        print("🔍 步骤1: 检查API服务状态")
        response = session.get(f"{api_base_url}/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
        print("✅ API服务正常")
        
        # 步骤2: 用户注册
        print("🔍 步骤2: 用户注册")
        register_data = {
            "username": "testuser_e2e",
            "email": "test_e2e@example.com",
            "password": "password123"
        }
        response = session.post(f"{api_base_url}/api/v1/auth/register", json=register_data)
        assert response.status_code == 200
        register_result = response.json()
        assert register_result["status"] == "success"
        assert "注册成功" in register_result["message"]
        print("✅ 用户注册成功")
        
        # 步骤3: 用户登录
        print("🔍 步骤3: 用户登录")
        login_data = {
            "username": "testuser_e2e",
            "password": "password123"
        }
        response = session.post(f"{api_base_url}/api/v1/auth/login", json=login_data)
        assert response.status_code == 200
        login_result = response.json()
        assert login_result["status"] == "success"
        assert "access_token" in login_result["data"]
        print("✅ 用户登录成功")
        
        # 步骤4: 获取仪表盘概览
        print("🔍 步骤4: 获取仪表盘数据")
        response = session.get(f"{api_base_url}/api/v1/dashboard/overview")
        assert response.status_code == 200
        dashboard_data = response.json()
        assert dashboard_data["status"] == "success"
        assert "total_accounts" in dashboard_data["data"]
        assert "total_keywords" in dashboard_data["data"]
        assert dashboard_data["data"]["total_accounts"] >= 0
        print(f"✅ 仪表盘数据获取成功: {dashboard_data['data']['total_accounts']} 个账号, {dashboard_data['data']['total_keywords']} 个关键词")
        
        # 步骤5: 获取推荐数据
        print("🔍 步骤5: 获取AI推荐")
        response = session.get(f"{api_base_url}/api/v1/dashboard/recommendations")
        assert response.status_code == 200
        recommendations = response.json()
        assert recommendations["status"] == "success"
        assert "content_suggestions" in recommendations["data"]
        assert "trending_topics" in recommendations["data"]
        print(f"✅ AI推荐获取成功: {len(recommendations['data']['content_suggestions'])} 条内容建议")
        
        # 步骤6: 获取账号列表
        print("🔍 步骤6: 获取账号列表")
        response = session.get(f"{api_base_url}/api/v1/accounts")
        assert response.status_code == 200
        accounts_data = response.json()
        assert accounts_data["status"] == "success"
        assert isinstance(accounts_data["data"], list)
        print(f"✅ 账号列表获取成功: {len(accounts_data['data'])} 个账号")
        
        # 步骤7: 查看账号详情
        if accounts_data["data"]:
            print("🔍 步骤7: 查看账号详情")
            first_account_id = accounts_data["data"][0]["account_id"]
            response = session.get(f"{api_base_url}/api/v1/accounts/{first_account_id}")
            assert response.status_code == 200
            account_detail = response.json()
            assert account_detail["status"] == "success"
            assert account_detail["data"]["account_id"] == first_account_id
            print(f"✅ 账号详情获取成功: {account_detail['data']['nickname']}")
        
        # 步骤8: 添加新账号
        print("🔍 步骤8: 添加新账号")
        response = session.post(f"{api_base_url}/api/v1/accounts")
        assert response.status_code == 200
        add_account_result = response.json()
        assert add_account_result["status"] == "success"
        assert "添加成功" in add_account_result["message"]
        print("✅ 新账号添加成功")
        
        # 步骤9: 获取关键词列表
        print("🔍 步骤9: 获取关键词列表")
        response = session.get(f"{api_base_url}/api/v1/keywords")
        assert response.status_code == 200
        keywords_data = response.json()
        assert keywords_data["status"] == "success"
        assert isinstance(keywords_data["data"], list)
        print(f"✅ 关键词列表获取成功: {len(keywords_data['data'])} 个关键词")
        
        # 步骤10: 添加新关键词
        print("🔍 步骤10: 添加新关键词")
        response = session.post(f"{api_base_url}/api/v1/keywords")
        assert response.status_code == 200
        add_keyword_result = response.json()
        assert add_keyword_result["status"] == "success"
        assert "添加成功" in add_keyword_result["message"]
        print("✅ 新关键词添加成功")
        
        print("🎉 端到端测试完成！所有功能正常工作")
    
    def test_api_performance(self, api_base_url):
        """测试API性能"""
        print("🔍 测试API响应性能")
        
        endpoints = [
            "/health",
            "/api/v1/dashboard/overview",
            "/api/v1/dashboard/recommendations",
            "/api/v1/accounts",
            "/api/v1/keywords"
        ]
        
        for endpoint in endpoints:
            start_time = time.time()
            response = requests.get(f"{api_base_url}{endpoint}")
            end_time = time.time()
            
            response_time = end_time - start_time
            
            assert response.status_code == 200
            assert response_time < 2.0  # 响应时间应小于2秒
            
            print(f"✅ {endpoint}: {response_time:.3f}s")
        
        print("🎉 性能测试通过！所有API响应时间都在合理范围内")
    
    def test_data_consistency(self, api_base_url):
        """测试数据一致性"""
        print("🔍 测试数据一致性")
        
        # 多次请求同一个端点，验证数据一致性
        endpoint = f"{api_base_url}/api/v1/dashboard/overview"
        
        responses = []
        for i in range(3):
            response = requests.get(endpoint)
            assert response.status_code == 200
            responses.append(response.json())
            time.sleep(0.1)  # 短暂延迟
        
        # 验证数据一致性
        first_response = responses[0]
        for response in responses[1:]:
            assert response["data"]["total_accounts"] == first_response["data"]["total_accounts"]
            assert response["data"]["total_keywords"] == first_response["data"]["total_keywords"]
            assert response["data"]["avg_engagement_rate"] == first_response["data"]["avg_engagement_rate"]
        
        print("✅ 数据一致性测试通过")
    
    def test_error_handling(self, api_base_url):
        """测试错误处理"""
        print("🔍 测试错误处理")
        
        # 测试不存在的账号
        response = requests.get(f"{api_base_url}/api/v1/accounts/nonexistent_account")
        assert response.status_code == 200  # 我们的API返回200但status为error
        error_result = response.json()
        assert error_result["status"] == "error"
        assert "不存在" in error_result["message"]
        print("✅ 不存在账号的错误处理正确")
        
        # 测试不存在的端点
        response = requests.get(f"{api_base_url}/api/v1/nonexistent")
        assert response.status_code == 404
        print("✅ 不存在端点的错误处理正确")
        
        print("🎉 错误处理测试通过")
    
    def test_concurrent_requests(self, api_base_url):
        """测试并发请求"""
        import threading
        import queue
        
        print("🔍 测试并发请求处理")
        
        def make_request(url, result_queue):
            try:
                response = requests.get(url)
                result_queue.put({
                    'status_code': response.status_code,
                    'response_time': response.elapsed.total_seconds(),
                    'success': response.status_code == 200
                })
            except Exception as e:
                result_queue.put({
                    'error': str(e),
                    'success': False
                })
        
        # 创建10个并发请求
        threads = []
        result_queue = queue.Queue()
        url = f"{api_base_url}/api/v1/dashboard/overview"
        
        for i in range(10):
            thread = threading.Thread(target=make_request, args=(url, result_queue))
            threads.append(thread)
            thread.start()
        
        # 等待所有线程完成
        for thread in threads:
            thread.join()
        
        # 收集结果
        results = []
        while not result_queue.empty():
            results.append(result_queue.get())
        
        # 验证结果
        assert len(results) == 10
        successful_requests = [r for r in results if r.get('success', False)]
        assert len(successful_requests) == 10  # 所有请求都应该成功
        
        # 验证响应时间
        avg_response_time = sum(r['response_time'] for r in successful_requests) / len(successful_requests)
        assert avg_response_time < 3.0  # 平均响应时间应小于3秒
        
        print(f"✅ 并发测试通过: 10个并发请求，平均响应时间 {avg_response_time:.3f}s")

if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
