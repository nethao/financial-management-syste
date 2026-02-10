"""
应用测试
验证应用实例是否正确创建
"""
import pytest
from app import create_app, db


class TestApp:
    """应用测试类"""
    
    def test_app_creation(self):
        """测试应用创建"""
        app = create_app('testing')
        assert app is not None
        assert app.config['TESTING'] is True
    
    def test_app_has_db(self):
        """测试应用包含数据库实例"""
        app = create_app('testing')
        with app.app_context():
            assert db is not None
    
    def test_app_context(self):
        """测试应用上下文"""
        app = create_app('testing')
        with app.app_context():
            # 在应用上下文中可以访问配置
            assert app.config['TESTING'] is True
    
    def test_test_client(self, client):
        """测试测试客户端"""
        assert client is not None
        # 测试根路径（目前应该返回 404，因为还没有定义路由）
        response = client.get('/')
        assert response.status_code == 404
