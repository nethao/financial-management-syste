"""
用户管理 API 路由
"""
from flask import request, jsonify, g
from app.api import users_bp
from app.utils.decorators import login_required, permission_required
from app.models.user import User
from app import db


@users_bp.route('', methods=['GET'])
@login_required
@permission_required('user', 'view')
def list_users():
    """获取用户列表"""
    users = User.query.all()
    return jsonify({
        'users': [user.to_dict() for user in users]
    }), 200


@users_bp.route('/<int:user_id>', methods=['GET'])
@login_required
@permission_required('user', 'view')
def get_user(user_id):
    """获取单个用户"""
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'not_found', 'message': '用户不存在'}), 404
    
    return jsonify({'user': user.to_dict()}), 200


@users_bp.route('', methods=['POST'])
@login_required
@permission_required('user', 'create')
def create_user():
    """创建用户"""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'invalid_request', 'message': '请提供用户数据'}), 400
    
    username = data.get('username')
    password = data.get('password')
    name = data.get('name')
    role = data.get('role')
    
    if not all([username, password, name, role]):
        return jsonify({'error': 'invalid_request', 'message': '缺少必需字段'}), 400
    
    # 检查用户名是否已存在
    if User.query.filter_by(username=username).first():
        return jsonify({'error': 'duplicate', 'message': '用户名已存在'}), 400
    
    try:
        user = User(username=username, name=name, role=role)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        return jsonify({
            'message': '用户创建成功',
            'user': user.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'creation_failed', 'message': str(e)}), 400


@users_bp.route('/<int:user_id>', methods=['PUT'])
@login_required
@permission_required('user', 'edit')
def update_user(user_id):
    """更新用户"""
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'not_found', 'message': '用户不存在'}), 404
    
    data = request.get_json()
    if not data:
        return jsonify({'error': 'invalid_request', 'message': '请提供用户数据'}), 400
    
    try:
        if 'name' in data:
            user.name = data['name']
        if 'role' in data:
            user.role = data['role']
        if 'password' in data and data['password']:
            user.set_password(data['password'])
        
        db.session.commit()
        
        return jsonify({
            'message': '用户更新成功',
            'user': user.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'update_failed', 'message': str(e)}), 400


@users_bp.route('/<int:user_id>', methods=['DELETE'])
@login_required
@permission_required('user', 'delete')
def delete_user(user_id):
    """删除用户"""
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'not_found', 'message': '用户不存在'}), 404
    
    # 不能删除管理员账户
    if user.username == 'admin':
        return jsonify({'error': 'forbidden', 'message': '不能删除管理员账户'}), 403
    
    # 不能删除自己
    if user.id == g.current_user.id:
        return jsonify({'error': 'forbidden', 'message': '不能删除自己的账户'}), 403
    
    try:
        db.session.delete(user)
        db.session.commit()
        
        return jsonify({'message': '用户删除成功'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'delete_failed', 'message': str(e)}), 400
