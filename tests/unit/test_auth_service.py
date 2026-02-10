"""
AuthService 单元测试
测试身份验证服务的功能
"""
import pytest
from datetime import datetime, timedelta
from app.services.auth_service import AuthService, TokenBlacklist
from app.models.user import User, UserRole


class TestAuthService:
    """AuthService 测试类"""
    
    @pytest.fixture(autouse=True)
    def setup(self, db_session):
        """每个测试前的设置"""
        # 清空令牌黑名单
        TokenBlacklist.clear()
        
        # 创建测试用户
        self.test_user = User(
            username='testuser',
            role=UserRole.OPERATOR,
            name='Test User'
        )
        self.test_user.set_password('TestPass123!')
        db_session.add(self.test_user)
        db_session.commit()
        
        # 创建 AuthService 实例
        self.auth_service = AuthService(
            secret_key='test-secret-key',
            token_expires_delta=timedelta(hours=1)
        )
    
    def test_login_success(self, db_session):
        """测试成功登录"""
        success, auth_token, error = self.auth_service.login('testuser', 'TestPass123!')
        
        assert success is True
        assert auth_token is not None
        assert error is None
        assert auth_token.user_id == self.test_user.id
        assert auth_token.username == 'testuser'
        assert auth_token.role == 'operator'
        assert auth_token.token is not None
        assert isinstance(auth_token.expires_at, datetime)
    
    def test_login_invalid_username(self, db_session):
        """测试使用无效用户名登录"""
        success, auth_token, error = self.auth_service.login('nonexistent', 'TestPass123!')
        
        assert success is False
        assert auth_token is None
        assert error == "用户名或密码错误"
    
    def test_login_invalid_password(self, db_session):
        """测试使用无效密码登录"""
        success, auth_token, error = self.auth_service.login('testuser', 'WrongPassword')
        
        assert success is False
        assert auth_token is None
        assert error == "用户名或密码错误"
    
    def test_login_empty_username(self, db_session):
        """测试空用户名"""
        success, auth_token, error = self.auth_service.login('', 'TestPass123!')
        
        assert success is False
        assert auth_token is None
        assert error == "用户名和密码不能为空"
    
    def test_login_empty_password(self, db_session):
        """测试空密码"""
        success, auth_token, error = self.auth_service.login('testuser', '')
        
        assert success is False
        assert auth_token is None
        assert error == "用户名和密码不能为空"
    
    def test_verify_token_success(self, db_session):
        """测试成功验证令牌"""
        # 先登录获取令牌
        success, auth_token, _ = self.auth_service.login('testuser', 'TestPass123!')
        assert success is True
        
        # 验证令牌
        is_valid, user, error = self.auth_service.verify_token(auth_token.token)
        
        assert is_valid is True
        assert user is not None
        assert error is None
        assert user.id == self.test_user.id
        assert user.username == 'testuser'
    
    def test_verify_token_empty(self, db_session):
        """测试验证空令牌"""
        is_valid, user, error = self.auth_service.verify_token('')
        
        assert is_valid is False
        assert user is None
        assert error == "令牌不能为空"
    
    def test_verify_token_invalid(self, db_session):
        """测试验证无效令牌"""
        is_valid, user, error = self.auth_service.verify_token('invalid-token')
        
        assert is_valid is False
        assert user is None
        assert error == "令牌无效"
    
    def test_verify_token_expired(self, db_session):
        """测试验证过期令牌"""
        # 创建一个立即过期的 AuthService
        expired_service = AuthService(
            secret_key='test-secret-key',
            token_expires_delta=timedelta(seconds=-1)  # 负数表示已过期
        )
        
        # 登录获取过期令牌
        success, auth_token, _ = expired_service.login('testuser', 'TestPass123!')
        assert success is True
        
        # 验证令牌应该失败
        is_valid, user, error = self.auth_service.verify_token(auth_token.token)
        
        assert is_valid is False
        assert user is None
        assert error == "令牌已过期"
    
    def test_logout_success(self, db_session):
        """测试成功登出"""
        # 先登录获取令牌
        success, auth_token, _ = self.auth_service.login('testuser', 'TestPass123!')
        assert success is True
        
        # 登出
        success, error = self.auth_service.logout(auth_token.token)
        
        assert success is True
        assert error is None
        
        # 验证令牌应该失败（已在黑名单中）
        is_valid, user, error = self.auth_service.verify_token(auth_token.token)
        assert is_valid is False
        assert error == "令牌已失效"
    
    def test_logout_empty_token(self, db_session):
        """测试使用空令牌登出"""
        success, error = self.auth_service.logout('')
        
        assert success is False
        assert error == "令牌不能为空"
    
    def test_logout_invalid_token(self, db_session):
        """测试使用无效令牌登出"""
        success, error = self.auth_service.logout('invalid-token')
        
        assert success is False
        assert error == "令牌无效"
    
    def test_token_blacklist(self, db_session):
        """测试令牌黑名单机制"""
        # 登录获取令牌
        success, auth_token, _ = self.auth_service.login('testuser', 'TestPass123!')
        assert success is True
        
        token = auth_token.token
        
        # 令牌应该有效
        assert not TokenBlacklist.is_blacklisted(token)
        is_valid, _, _ = self.auth_service.verify_token(token)
        assert is_valid is True
        
        # 登出后令牌应该在黑名单中
        self.auth_service.logout(token)
        assert TokenBlacklist.is_blacklisted(token)
        
        # 验证应该失败
        is_valid, _, error = self.auth_service.verify_token(token)
        assert is_valid is False
        assert error == "令牌已失效"
    
    def test_token_contains_user_info(self, db_session):
        """测试令牌包含用户信息"""
        # 登录获取令牌
        success, auth_token, _ = self.auth_service.login('testuser', 'TestPass123!')
        assert success is True
        
        # 获取令牌载荷
        payload = self.auth_service.get_token_payload(auth_token.token)
        
        assert payload is not None
        assert payload['user_id'] == self.test_user.id
        assert payload['username'] == 'testuser'
        assert payload['role'] == 'operator'
        assert 'exp' in payload  # 过期时间
        assert 'iat' in payload  # 签发时间
    
    def test_token_to_dict(self, db_session):
        """测试 AuthToken 转换为字典"""
        success, auth_token, _ = self.auth_service.login('testuser', 'TestPass123!')
        assert success is True
        
        token_dict = auth_token.to_dict()
        
        assert 'token' in token_dict
        assert 'user_id' in token_dict
        assert 'username' in token_dict
        assert 'role' in token_dict
        assert 'expires_at' in token_dict
        assert token_dict['user_id'] == self.test_user.id
        assert token_dict['username'] == 'testuser'
        assert token_dict['role'] == 'operator'
    
    def test_check_permission_admin(self, db_session):
        """测试管理员权限检查"""
        admin_user = User(
            username='admin',
            role=UserRole.ADMIN,
            name='Admin User'
        )
        admin_user.set_password('AdminPass123!')
        db_session.add(admin_user)
        db_session.commit()
        
        # 管理员应该拥有所有权限
        assert self.auth_service.check_permission(admin_user, 'payment_record', 'view')
        assert self.auth_service.check_permission(admin_user, 'payment_record', 'create')
        assert self.auth_service.check_permission(admin_user, 'payment_record', 'update')
        assert self.auth_service.check_permission(admin_user, 'payment_record', 'delete')
    
    def test_check_permission_none_user(self, db_session):
        """测试空用户权限检查"""
        assert not self.auth_service.check_permission(None, 'payment_record', 'view')
    
    def test_multiple_logins_different_tokens(self, db_session):
        """测试多次登录生成不同的令牌"""
        success1, auth_token1, _ = self.auth_service.login('testuser', 'TestPass123!')
        success2, auth_token2, _ = self.auth_service.login('testuser', 'TestPass123!')
        
        assert success1 is True
        assert success2 is True
        # 由于签发时间（包含微秒）不同，令牌应该不同
        assert auth_token1.token != auth_token2.token
    
    def test_logout_does_not_affect_other_tokens(self, db_session):
        """测试登出不影响其他令牌"""
        # 生成两个令牌
        success1, auth_token1, _ = self.auth_service.login('testuser', 'TestPass123!')
        success2, auth_token2, _ = self.auth_service.login('testuser', 'TestPass123!')
        
        assert success1 is True
        assert success2 is True
        
        # 确保两个令牌不同
        assert auth_token1.token != auth_token2.token
        
        # 登出第一个令牌
        self.auth_service.logout(auth_token1.token)
        
        # 第一个令牌应该无效
        is_valid1, _, _ = self.auth_service.verify_token(auth_token1.token)
        assert is_valid1 is False
        
        # 第二个令牌应该仍然有效
        is_valid2, _, _ = self.auth_service.verify_token(auth_token2.token)
        assert is_valid2 is True


class TestTokenBlacklist:
    """TokenBlacklist 测试类"""
    
    def test_add_and_check(self):
        """测试添加和检查黑名单"""
        TokenBlacklist.clear()
        
        token = 'test-token-123'
        assert not TokenBlacklist.is_blacklisted(token)
        
        TokenBlacklist.add(token)
        assert TokenBlacklist.is_blacklisted(token)
    
    def test_clear(self):
        """测试清空黑名单"""
        TokenBlacklist.clear()
        
        TokenBlacklist.add('token1')
        TokenBlacklist.add('token2')
        assert TokenBlacklist.is_blacklisted('token1')
        assert TokenBlacklist.is_blacklisted('token2')
        
        TokenBlacklist.clear()
        assert not TokenBlacklist.is_blacklisted('token1')
        assert not TokenBlacklist.is_blacklisted('token2')
