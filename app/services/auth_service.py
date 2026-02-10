"""
身份验证服务
处理用户登录、登出和令牌验证
"""
from datetime import datetime, timedelta
from typing import Optional, Tuple
import jwt
from app import db
from app.models.user import User


class TokenBlacklist:
    """
    令牌黑名单
    用于存储已注销的令牌
    
    注意：在生产环境中，应该使用 Redis 或数据库表来存储黑名单
    这里使用内存集合仅用于演示目的
    """
    _blacklist = set()
    
    @classmethod
    def add(cls, token: str) -> None:
        """将令牌添加到黑名单"""
        cls._blacklist.add(token)
    
    @classmethod
    def is_blacklisted(cls, token: str) -> bool:
        """检查令牌是否在黑名单中"""
        return token in cls._blacklist
    
    @classmethod
    def clear(cls) -> None:
        """清空黑名单（主要用于测试）"""
        cls._blacklist.clear()


class AuthToken:
    """
    身份验证令牌
    封装 JWT 令牌和相关信息
    """
    def __init__(self, token: str, user_id: int, username: str, role: str, expires_at: datetime):
        self.token = token
        self.user_id = user_id
        self.username = username
        self.role = role
        self.expires_at = expires_at
    
    def to_dict(self) -> dict:
        """转换为字典格式"""
        return {
            'token': self.token,
            'user_id': self.user_id,
            'username': self.username,
            'role': self.role,
            'expires_at': self.expires_at.isoformat()
        }


class AuthService:
    """
    身份验证服务
    处理用户登录、登出和令牌验证
    """
    
    def __init__(self, secret_key: str, token_expires_delta: timedelta = None):
        """
        初始化身份验证服务
        
        Args:
            secret_key: JWT 签名密钥
            token_expires_delta: 令牌过期时间（默认 1 小时）
        """
        self.secret_key = secret_key
        self.token_expires_delta = token_expires_delta or timedelta(hours=1)
        self.algorithm = 'HS256'
    
    def login(self, username: str, password: str) -> Tuple[bool, Optional[AuthToken], Optional[str]]:
        """
        用户登录
        
        Args:
            username: 用户名
            password: 密码
            
        Returns:
            (success, auth_token, error_message): 
                - success: 登录是否成功
                - auth_token: 身份验证令牌（成功时）
                - error_message: 错误消息（失败时）
        """
        # 验证输入
        if not username or not password:
            return False, None, "用户名和密码不能为空"
        
        # 查找用户
        user = User.query.filter_by(username=username).first()
        if not user:
            return False, None, "用户名或密码错误"
        
        # 验证密码
        if not user.check_password(password):
            return False, None, "用户名或密码错误"
        
        # 生成令牌
        expires_at = datetime.utcnow() + self.token_expires_delta
        # 使用微秒级时间戳确保令牌唯一性
        issued_at = datetime.utcnow()
        payload = {
            'user_id': user.id,
            'username': user.username,
            'role': user.role.value,
            'exp': expires_at,
            'iat': issued_at,
            'iat_microsecond': issued_at.microsecond  # 添加微秒确保唯一性
        }
        
        token = jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
        
        auth_token = AuthToken(
            token=token,
            user_id=user.id,
            username=user.username,
            role=user.role.value,
            expires_at=expires_at
        )
        
        return True, auth_token, None
    
    def logout(self, token: str) -> Tuple[bool, Optional[str]]:
        """
        用户登出
        将令牌添加到黑名单
        
        Args:
            token: JWT 令牌
            
        Returns:
            (success, error_message):
                - success: 登出是否成功
                - error_message: 错误消息（失败时）
        """
        if not token:
            return False, "令牌不能为空"
        
        # 验证令牌是否有效
        is_valid, user, error = self.verify_token(token)
        if not is_valid:
            return False, error
        
        # 将令牌添加到黑名单
        TokenBlacklist.add(token)
        
        return True, None
    
    def verify_token(self, token: str) -> Tuple[bool, Optional[User], Optional[str]]:
        """
        验证令牌
        
        Args:
            token: JWT 令牌
            
        Returns:
            (is_valid, user, error_message):
                - is_valid: 令牌是否有效
                - user: 用户对象（有效时）
                - error_message: 错误消息（无效时）
        """
        if not token:
            return False, None, "令牌不能为空"
        
        # 检查令牌是否在黑名单中
        if TokenBlacklist.is_blacklisted(token):
            return False, None, "令牌已失效"
        
        try:
            # 解码令牌
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            
            # 提取用户信息
            user_id = payload.get('user_id')
            if not user_id:
                return False, None, "令牌格式无效"
            
            # 查找用户
            user = User.query.get(user_id)
            if not user:
                return False, None, "用户不存在"
            
            return True, user, None
            
        except jwt.ExpiredSignatureError:
            return False, None, "令牌已过期"
        except jwt.InvalidTokenError:
            return False, None, "令牌无效"
        except Exception as e:
            return False, None, f"令牌验证失败: {str(e)}"
    
    def get_token_payload(self, token: str) -> Optional[dict]:
        """
        获取令牌载荷（不验证签名）
        主要用于调试和测试
        
        Args:
            token: JWT 令牌
            
        Returns:
            令牌载荷字典，如果解码失败则返回 None
        """
        try:
            payload = jwt.decode(
                token,
                self.secret_key,
                algorithms=[self.algorithm],
                options={'verify_signature': False}
            )
            return payload
        except Exception:
            return None
    
    def check_permission(self, user: User, resource: str, action: str, record=None) -> bool:
        """
        检查用户是否有权限执行特定操作
        
        实现基于角色的访问控制（RBAC）：
        - 管理员：拥有所有权限
        - 财务主管：可以查看所有数据，但不能修改
        - 经办人：只能查看和修改自己的记录
        - 查看者：只能查看报表和汇总数据
        
        Args:
            user: 用户对象
            resource: 资源类型（如 'payment_record', 'cooperation_unit', 'operator', 'user'）
            action: 操作类型（如 'view', 'view_all', 'create', 'update', 'delete', 'manage'）
            record: 可选的记录对象，用于检查数据隔离（经办人只能访问自己的记录）
            
        Returns:
            是否有权限
        """
        if not user:
            return False
        
        from app.models.user import UserRole
        
        # 管理员拥有所有权限
        if user.role == UserRole.ADMIN:
            return True
        
        # 定义权限矩阵
        # 格式：{角色: {资源: {允许的操作集合}}}
        permission_matrix = {
            UserRole.SUPERVISOR: {
                'payment_record': {'view', 'view_all', 'audit'},
                'cooperation_unit': {'view', 'view_all'},
                'operator': {'view', 'view_all'},
                'user': {'view'},
                'report': {'view', 'export'},
            },
            UserRole.OPERATOR: {
                'payment_record': {'view', 'create', 'update'},  # 仅限自己的记录
                'cooperation_unit': {'view'},
                'operator': {'view'},
                'report': {'view'},
            },
            UserRole.VIEWER: {
                'payment_record': {'view', 'view_all'},
                'cooperation_unit': {'view', 'view_all'},
                'operator': {'view', 'view_all'},
                'report': {'view', 'export'},
            }
        }
        
        # 获取用户角色的权限
        role_permissions = permission_matrix.get(user.role, {})
        resource_permissions = role_permissions.get(resource, set())
        
        # 检查基本权限
        if action not in resource_permissions:
            return False
        
        # 对于经办人，需要额外检查数据隔离
        if user.role == UserRole.OPERATOR and resource == 'payment_record':
            # 如果提供了记录对象，检查是否是自己的记录
            if record is not None:
                # 检查记录的 operator_id 是否匹配用户 ID
                # 注意：这里假设 User 和 Operator 是关联的
                # 在实际实现中，可能需要通过 User 找到对应的 Operator
                if hasattr(record, 'operator_id'):
                    # 这里需要根据实际的数据模型关系来判断
                    # 暂时返回 True，具体逻辑在 User.can_access_record 中实现
                    return user.can_access_record(record)
            
            # 如果没有提供记录对象，允许操作（例如创建新记录或查看列表）
            # 但在实际创建时需要确保 operator_id 设置为当前用户
            if action in ('create', 'view', 'update'):
                return True
            
            # 其他情况需要提供记录对象
            return False
        
        return True
