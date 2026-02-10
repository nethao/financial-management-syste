"""
User 模型单元测试
测试用户模型的核心功能
"""
import pytest
from app.models.user import User, UserRole


class TestUserModel:
    """User 模型测试类"""
    
    def test_user_creation(self, db_session):
        """测试创建用户"""
        user = User(
            username='testuser',
            role=UserRole.OPERATOR,
            name='Test User'
        )
        user.set_password('Test@123')
        
        db_session.add(user)
        db_session.commit()
        
        assert user.id is not None
        assert user.username == 'testuser'
        assert user.role == UserRole.OPERATOR
        assert user.name == 'Test User'
        assert user.password_hash is not None
        assert user.created_at is not None
        assert user.updated_at is not None
    
    def test_password_hashing(self, db_session):
        """测试密码哈希功能"""
        user = User(
            username='testuser',
            role=UserRole.OPERATOR,
            name='Test User'
        )
        password = 'SecurePass@123'
        user.set_password(password)
        
        # 密码哈希不应该等于明文密码
        assert user.password_hash != password
        
        # 应该能够验证正确的密码
        assert user.check_password(password) is True
        
        # 应该拒绝错误的密码
        assert user.check_password('WrongPassword') is False
    
    def test_password_complexity_validation(self):
        """测试密码复杂度验证"""
        # 有效密码
        valid, msg = User.validate_password_complexity('Valid@Pass123')
        assert valid is True
        assert msg == ""
        
        # 太短
        valid, msg = User.validate_password_complexity('Short1!')
        assert valid is False
        assert "8 个字符" in msg
        
        # 缺少大写字母
        valid, msg = User.validate_password_complexity('lowercase@123')
        assert valid is False
        assert "大写字母" in msg
        
        # 缺少小写字母
        valid, msg = User.validate_password_complexity('UPPERCASE@123')
        assert valid is False
        assert "小写字母" in msg
        
        # 缺少数字
        valid, msg = User.validate_password_complexity('NoNumbers@')
        assert valid is False
        assert "数字" in msg
        
        # 缺少特殊字符
        valid, msg = User.validate_password_complexity('NoSpecial123')
        assert valid is False
        assert "特殊字符" in msg
        
        # 空密码
        valid, msg = User.validate_password_complexity('')
        assert valid is False
        assert "不能为空" in msg
    
    def test_set_password_with_invalid_password(self):
        """测试使用无效密码设置密码"""
        user = User(
            username='testuser',
            role=UserRole.OPERATOR,
            name='Test User'
        )
        
        with pytest.raises(ValueError) as exc_info:
            user.set_password('weak')
        
        assert "8 个字符" in str(exc_info.value)
    
    def test_check_password_with_empty_values(self):
        """测试空密码验证"""
        user = User(
            username='testuser',
            role=UserRole.OPERATOR,
            name='Test User'
        )
        
        # 未设置密码哈希
        assert user.check_password('anypassword') is False
        
        # 设置密码后检查空字符串
        user.set_password('Valid@Pass123')
        assert user.check_password('') is False
    
    def test_user_roles(self):
        """测试用户角色枚举"""
        assert UserRole.ADMIN.value == 'admin'
        assert UserRole.SUPERVISOR.value == 'supervisor'
        assert UserRole.OPERATOR.value == 'operator'
        assert UserRole.VIEWER.value == 'viewer'
    
    def test_admin_permissions(self):
        """测试管理员权限"""
        admin = User(
            username='admin',
            role=UserRole.ADMIN,
            name='Admin User'
        )
        
        # 管理员应该拥有所有权限
        assert admin.has_permission('view_all_records') is True
        assert admin.has_permission('create_records') is True
        assert admin.has_permission('delete_records') is True
        assert admin.has_permission('any_permission') is True
    
    def test_supervisor_permissions(self):
        """测试财务主管权限"""
        supervisor = User(
            username='supervisor',
            role=UserRole.SUPERVISOR,
            name='Supervisor User'
        )
        
        # 财务主管可以查看和审核
        assert supervisor.has_permission('view_all_records') is True
        assert supervisor.has_permission('view_reports') is True
        assert supervisor.has_permission('audit_records') is True
        
        # 财务主管不能创建或修改
        assert supervisor.has_permission('create_records') is False
        assert supervisor.has_permission('update_own_records') is False
    
    def test_operator_permissions(self):
        """测试经办人权限"""
        operator = User(
            username='operator',
            role=UserRole.OPERATOR,
            name='Operator User'
        )
        
        # 经办人可以查看和修改自己的记录
        assert operator.has_permission('view_own_records') is True
        assert operator.has_permission('create_records') is True
        assert operator.has_permission('update_own_records') is True
        
        # 经办人不能查看所有记录
        assert operator.has_permission('view_all_records') is False
    
    def test_viewer_permissions(self):
        """测试查看者权限"""
        viewer = User(
            username='viewer',
            role=UserRole.VIEWER,
            name='Viewer User'
        )
        
        # 查看者可以查看报表和记录
        assert viewer.has_permission('view_reports') is True
        assert viewer.has_permission('view_all_records') is True
        
        # 查看者不能创建或修改
        assert viewer.has_permission('create_records') is False
        assert viewer.has_permission('update_own_records') is False
    
    def test_username_uniqueness(self, db_session):
        """测试用户名唯一性约束"""
        user1 = User(
            username='duplicate',
            role=UserRole.OPERATOR,
            name='User 1'
        )
        user1.set_password('Valid@Pass123')
        db_session.add(user1)
        db_session.commit()
        
        user2 = User(
            username='duplicate',
            role=UserRole.OPERATOR,
            name='User 2'
        )
        user2.set_password('Valid@Pass456')
        db_session.add(user2)
        
        with pytest.raises(Exception):  # SQLAlchemy IntegrityError
            db_session.commit()
    
    def test_to_dict(self):
        """测试转换为字典"""
        user = User(
            username='testuser',
            role=UserRole.OPERATOR,
            name='Test User'
        )
        user.set_password('Valid@Pass123')
        
        # 不包含敏感信息
        data = user.to_dict()
        assert data['username'] == 'testuser'
        assert data['role'] == 'operator'
        assert data['name'] == 'Test User'
        assert 'password_hash' not in data
        
        # 包含敏感信息
        data_sensitive = user.to_dict(include_sensitive=True)
        assert 'password_hash' in data_sensitive
        assert data_sensitive['password_hash'] == user.password_hash
    
    def test_user_repr(self):
        """测试用户字符串表示"""
        user = User(
            username='testuser',
            role=UserRole.OPERATOR,
            name='Test User'
        )
        
        repr_str = repr(user)
        assert 'testuser' in repr_str
        assert 'operator' in repr_str
