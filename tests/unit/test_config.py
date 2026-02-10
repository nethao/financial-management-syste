"""
配置测试
验证应用配置是否正确加载
"""
import pytest
from config.config import get_config, DevelopmentConfig, TestingConfig, ProductionConfig


class TestConfig:
    """配置测试类"""
    
    def test_development_config(self):
        """测试开发环境配置"""
        config = get_config('development')
        assert config == DevelopmentConfig
        assert config.DEBUG is True
        assert config.TESTING is False
    
    def test_testing_config(self):
        """测试测试环境配置"""
        config = get_config('testing')
        assert config == TestingConfig
        assert config.TESTING is True
        assert config.DEBUG is True
        assert 'sqlite' in config.SQLALCHEMY_DATABASE_URI
    
    def test_production_config(self):
        """测试生产环境配置"""
        config = get_config('production')
        assert config == ProductionConfig
        assert config.DEBUG is False
        assert config.TESTING is False
    
    def test_default_config(self):
        """测试默认配置"""
        config = get_config()
        assert config == DevelopmentConfig
    
    def test_invalid_config(self):
        """测试无效配置名称返回默认配置"""
        config = get_config('invalid')
        assert config == DevelopmentConfig
