"""
权限装饰器
用于 Flask 路由的权限检查
"""
from functools import wraps
from flask import request, jsonify, current_app
from app.models.user import User, UserRole
from app.services.auth_service import AuthService


def get_auth_service():
    """
    获取身份验证服务实例
    
    Returns:
        AuthService: 身份验证服务实例
    """
    return AuthService(
        secret_key=current_app.config['JWT_SECRET_KEY'],
        token_expires_delta=current_app.config['JWT_ACCESS_TOKEN_EXPIRES']
    )


def get_token_from_request():
    """
    从请求中提取 JWT 令牌
    
    支持两种方式：
    1. Authorization header: "Bearer <token>"
    2. Query parameter: ?token=<token>
    
    Returns:
        str: JWT 令牌，如果未找到则返回 None
    """
    # 从 Authorization header 中提取
    auth_header = request.headers.get('Authorization')
    if auth_header and auth_header.startswith('Bearer '):
        return auth_header[7:]  # 移除 "Bearer " 前缀
    
    # 从查询参数中提取
    token = request.args.get('token')
    if token:
        return token
    
    return None


def login_required(f):
    """
    要求用户登录的装饰器
    
    验证请求中的 JWT 令牌，如果有效则将用户对象添加到 g.current_user
    
    Usage:
        @app.route('/api/protected')
        @login_required
        def protected_route():
            return jsonify({'user': g.current_user.username})
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # 提取令牌
        token = get_token_from_request()
        if not token:
            return jsonify({
                'error': 'authentication_required',
                'message': '请先登录'
            }), 401
        
        # 验证令牌
        auth_service = get_auth_service()
        is_valid, user, error = auth_service.verify_token(token)
        
        if not is_valid:
            return jsonify({
                'error': 'authentication_failed',
                'message': error or '身份验证失败'
            }), 401
        
        # 将用户对象存储到 Flask g 对象中
        from flask import g
        g.current_user = user
        g.current_token = token
        
        return f(*args, **kwargs)
    
    return decorated_function


def role_required(*allowed_roles):
    """
    要求特定角色的装饰器
    
    Args:
        *allowed_roles: 允许的角色列表（UserRole 枚举值或字符串）
    
    Usage:
        @app.route('/api/admin-only')
        @login_required
        @role_required(UserRole.ADMIN)
        def admin_route():
            return jsonify({'message': 'Admin access granted'})
        
        @app.route('/api/staff-only')
        @login_required
        @role_required(UserRole.ADMIN, UserRole.SUPERVISOR)
        def staff_route():
            return jsonify({'message': 'Staff access granted'})
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            from flask import g
            
            # 确保用户已登录
            if not hasattr(g, 'current_user') or not g.current_user:
                return jsonify({
                    'error': 'authentication_required',
                    'message': '请先登录'
                }), 401
            
            # 转换角色为字符串进行比较
            allowed_role_strs = set()
            for role in allowed_roles:
                if isinstance(role, UserRole):
                    allowed_role_strs.add(role.value)
                else:
                    allowed_role_strs.add(str(role))
            
            # 检查用户角色
            user_role = g.current_user.role.value if isinstance(g.current_user.role, UserRole) else str(g.current_user.role)
            
            if user_role not in allowed_role_strs:
                return jsonify({
                    'error': 'permission_denied',
                    'message': '您没有权限执行此操作'
                }), 403
            
            return f(*args, **kwargs)
        
        return decorated_function
    
    return decorator


def permission_required(resource: str, action: str):
    """
    要求特定权限的装饰器
    
    使用 AuthService.check_permission 方法检查权限
    
    Args:
        resource: 资源类型（如 'payment_record', 'cooperation_unit'）
        action: 操作类型（如 'view', 'create', 'update', 'delete'）
    
    Usage:
        @app.route('/api/payment-records', methods=['POST'])
        @login_required
        @permission_required('payment_record', 'create')
        def create_payment_record():
            return jsonify({'message': 'Record created'})
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            from flask import g
            
            # 确保用户已登录
            if not hasattr(g, 'current_user') or not g.current_user:
                return jsonify({
                    'error': 'authentication_required',
                    'message': '请先登录'
                }), 401
            
            # 检查权限
            auth_service = get_auth_service()
            if not auth_service.check_permission(g.current_user, resource, action):
                return jsonify({
                    'error': 'permission_denied',
                    'message': f'您没有权限{action} {resource}'
                }), 403
            
            return f(*args, **kwargs)
        
        return decorated_function
    
    return decorator


def operator_access_required(record_id_param='record_id'):
    """
    要求经办人访问权限的装饰器
    
    验证经办人只能访问自己的记录
    管理员、财务主管和查看者可以访问所有记录
    
    Args:
        record_id_param: 路由参数中记录 ID 的名称（默认 'record_id'）
    
    Usage:
        @app.route('/api/payment-records/<int:record_id>')
        @login_required
        @operator_access_required('record_id')
        def get_payment_record(record_id):
            return jsonify({'record': record})
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            from flask import g
            from app.models.payment_record import PaymentRecord
            
            # 确保用户已登录
            if not hasattr(g, 'current_user') or not g.current_user:
                return jsonify({
                    'error': 'authentication_required',
                    'message': '请先登录'
                }), 401
            
            # 获取记录 ID
            record_id = kwargs.get(record_id_param)
            if not record_id:
                return jsonify({
                    'error': 'invalid_request',
                    'message': '缺少记录 ID'
                }), 400
            
            # 查找记录
            record = PaymentRecord.query.get(record_id)
            if not record:
                return jsonify({
                    'error': 'resource_not_found',
                    'message': '回款记录不存在'
                }), 404
            
            # 检查访问权限
            if not g.current_user.can_access_record(record):
                return jsonify({
                    'error': 'permission_denied',
                    'message': '您没有权限访问此记录'
                }), 403
            
            # 将记录添加到 g 对象中，供路由函数使用
            g.current_record = record
            
            return f(*args, **kwargs)
        
        return decorated_function
    
    return decorator


def operator_modify_required(record_id_param='record_id'):
    """
    要求经办人修改权限的装饰器
    
    验证经办人只能修改自己的记录
    管理员可以修改所有记录
    财务主管和查看者不能修改记录
    
    Args:
        record_id_param: 路由参数中记录 ID 的名称（默认 'record_id'）
    
    Usage:
        @app.route('/api/payment-records/<int:record_id>', methods=['PUT'])
        @login_required
        @operator_modify_required('record_id')
        def update_payment_record(record_id):
            return jsonify({'message': 'Record updated'})
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            from flask import g
            from app.models.payment_record import PaymentRecord
            
            # 确保用户已登录
            if not hasattr(g, 'current_user') or not g.current_user:
                return jsonify({
                    'error': 'authentication_required',
                    'message': '请先登录'
                }), 401
            
            # 获取记录 ID
            record_id = kwargs.get(record_id_param)
            if not record_id:
                return jsonify({
                    'error': 'invalid_request',
                    'message': '缺少记录 ID'
                }), 400
            
            # 查找记录
            record = PaymentRecord.query.get(record_id)
            if not record:
                return jsonify({
                    'error': 'resource_not_found',
                    'message': '回款记录不存在'
                }), 404
            
            # 检查修改权限
            if not g.current_user.can_modify_record(record):
                return jsonify({
                    'error': 'permission_denied',
                    'message': '您没有权限修改此记录'
                }), 403
            
            # 将记录添加到 g 对象中，供路由函数使用
            g.current_record = record
            
            return f(*args, **kwargs)
        
        return decorated_function
    
    return decorator
