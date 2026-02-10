"""
身份验证 API 路由
"""
from flask import request, jsonify, g
from app.api import auth_bp
from app.services.auth_service import AuthService
from app.utils.decorators import login_required, get_auth_service


@auth_bp.route('/login', methods=['POST'])
def login():
    """用户登录"""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'invalid_request', 'message': '请提供登录信息'}), 400
    
    username = data.get('username')
    password = data.get('password')
    
    auth_service = get_auth_service()
    success, auth_token, error = auth_service.login(username, password)
    
    if not success:
        return jsonify({'error': 'authentication_failed', 'message': error}), 401
    
    return jsonify({
        'message': '登录成功',
        'token': auth_token.token,
        'user': {
            'id': auth_token.user_id,
            'username': auth_token.username,
            'role': auth_token.role
        },
        'expires_at': auth_token.expires_at.isoformat()
    }), 200


@auth_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    """用户登出"""
    auth_service = get_auth_service()
    success, error = auth_service.logout(g.current_token)
    
    if not success:
        return jsonify({'error': 'logout_failed', 'message': error}), 400
    
    return jsonify({'message': '登出成功'}), 200


@auth_bp.route('/me', methods=['GET'])
@login_required
def get_current_user():
    """获取当前用户信息"""
    return jsonify({
        'user': g.current_user.to_dict()
    }), 200
