"""
User 模型
管理用户账户、身份验证和授权
"""
from datetime import datetime
from enum import Enum
import re
import bcrypt
from app import db


class UserRole(str, Enum):
    """用户角色枚举"""
    ADMIN = 'admin'  # 管理员：完整系统管理权限
    SUPERVISOR = 'supervisor'  # 财务主管：查看所有数据并审核
    OPERATOR = 'operator'  # 经办人：管理自己的记录
    VIEWER = 'viewer'  # 查看者：只读访问


class User(db.Model):
    """
    用户模型
    
    存储用户账户信息、角色和身份验证凭据
    """
    __tablename__ = 'users'
    
    # 主键
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    
    # 用户信息
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum(UserRole), nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    
    # 时间戳
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )
    
    # 关系 - 将在 PaymentRecord 模型实现后添加
    # payment_records = db.relationship(
    #     'PaymentRecord',
    #     foreign_keys='PaymentRecord.recorder_id',
    #     backref='recorder',
    #     lazy='dynamic'
    # )
    
    def __repr__(self):
        return f'<User {self.username} ({self.role.value})>'
    
    @staticmethod
    def validate_password_complexity(password: str) -> tuple[bool, str]:
        """
        验证密码复杂度
        
        密码要求：
        - 最少 8 个字符
        - 至少包含一个大写字母
        - 至少包含一个小写字母
        - 至少包含一个数字
        - 至少包含一个特殊字符
        
        Args:
            password: 要验证的密码
            
        Returns:
            (is_valid, error_message): 验证结果和错误消息
        """
        if not password:
            return False, "密码不能为空"
        
        if len(password) < 8:
            return False, "密码长度必须至少为 8 个字符"
        
        if not re.search(r'[A-Z]', password):
            return False, "密码必须包含至少一个大写字母"
        
        if not re.search(r'[a-z]', password):
            return False, "密码必须包含至少一个小写字母"
        
        if not re.search(r'\d', password):
            return False, "密码必须包含至少一个数字"
        
        # 特殊字符：任何非字母数字字符
        if not re.search(r'[^A-Za-z0-9]', password):
            return False, "密码必须包含至少一个特殊字符"
        
        return True, ""
    
    def set_password(self, password: str) -> None:
        """
        设置用户密码（使用 bcrypt 哈希）
        
        Args:
            password: 明文密码
            
        Raises:
            ValueError: 如果密码不符合复杂度要求
        """
        is_valid, error_message = self.validate_password_complexity(password)
        if not is_valid:
            raise ValueError(error_message)
        
        # 使用 bcrypt 生成密码哈希
        password_bytes = password.encode('utf-8')
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password_bytes, salt)
        self.password_hash = hashed.decode('utf-8')
    
    def check_password(self, password: str) -> bool:
        """
        验证密码是否正确
        
        Args:
            password: 要验证的明文密码
            
        Returns:
            bool: 密码是否匹配
        """
        if not password or not self.password_hash:
            return False
        
        password_bytes = password.encode('utf-8')
        hash_bytes = self.password_hash.encode('utf-8')
        
        try:
            return bcrypt.checkpw(password_bytes, hash_bytes)
        except Exception:
            return False
    
    def has_permission(self, permission: str) -> bool:
        """
        检查用户是否具有特定权限
        
        Args:
            permission: 权限名称
            
        Returns:
            bool: 是否具有权限
        """
        # 管理员拥有所有权限
        if self.role == UserRole.ADMIN:
            return True
        
        # 根据角色和权限类型判断
        permission_map = {
            UserRole.SUPERVISOR: {
                'view_all_records',
                'view_reports',
                'audit_records'
            },
            UserRole.OPERATOR: {
                'view_own_records',
                'create_records',
                'update_own_records'
            },
            UserRole.VIEWER: {
                'view_reports',
                'view_all_records'
            }
        }
        
        return permission in permission_map.get(self.role, set())
    
    def can_access_record(self, record) -> bool:
        """
        检查用户是否可以访问特定回款记录
        
        Args:
            record: PaymentRecord 实例
            
        Returns:
            bool: 是否可以访问
        """
        # 管理员和财务主管可以访问所有记录
        if self.role in (UserRole.ADMIN, UserRole.SUPERVISOR, UserRole.VIEWER):
            return True
        
        # 经办人只能访问自己的记录
        if self.role == UserRole.OPERATOR:
            return record.operator_id == self.id
        
        return False
    
    def can_modify_record(self, record) -> bool:
        """
        检查用户是否可以修改特定回款记录
        
        Args:
            record: PaymentRecord 实例
            
        Returns:
            bool: 是否可以修改
        """
        # 管理员可以修改所有记录
        if self.role == UserRole.ADMIN:
            return True
        
        # 经办人只能修改自己的记录
        if self.role == UserRole.OPERATOR:
            return record.operator_id == self.id
        
        # 财务主管和查看者不能修改记录
        return False
    
    def to_dict(self, include_sensitive=False) -> dict:
        """
        将用户对象转换为字典
        
        Args:
            include_sensitive: 是否包含敏感信息（如密码哈希）
            
        Returns:
            dict: 用户信息字典
        """
        data = {
            'id': self.id,
            'username': self.username,
            'role': self.role.value,
            'name': self.name,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_sensitive:
            data['password_hash'] = self.password_hash
        
        return data
