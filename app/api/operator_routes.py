"""
经办人管理 API 路由
提供经办人的 CRUD 操作
"""
from flask import request, jsonify, g
from app import db
from app.models.operator import Operator
from app.utils.decorators import login_required, role_required
from app.api import operators_bp


@operators_bp.route('', methods=['GET'])
@login_required
def get_operators():
    """
    获取经办人列表
    
    Query Parameters:
        - page: 页码（默认 1）
        - per_page: 每页数量（默认 20）
        - search: 搜索关键词（按姓名搜索）
    """
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        search = request.args.get('search', '', type=str)
        
        # 构建查询
        query = Operator.query
        
        if search:
            query = query.filter(Operator.name.like(f'%{search}%'))
        
        # 分页
        pagination = query.order_by(Operator.name).paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
        
        return jsonify({
            'operators': [op.to_dict() for op in pagination.items],
            'total': pagination.total,
            'page': page,
            'per_page': per_page,
            'pages': pagination.pages
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@operators_bp.route('/<int:operator_id>', methods=['GET'])
@login_required
def get_operator(operator_id):
    """获取单个经办人详情"""
    try:
        operator = Operator.query.get(operator_id)
        
        if not operator:
            return jsonify({'error': '经办人不存在'}), 404
        
        return jsonify(operator.to_dict()), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@operators_bp.route('', methods=['POST'])
@login_required
@role_required('admin', 'supervisor')
def create_operator():
    """
    创建经办人
    
    Request Body:
        - name: 经办人姓名（必需）
        - contact_info: 联系方式（可选）
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': '请提供经办人信息'}), 400
        
        # 检查姓名是否已存在
        existing = Operator.query.filter_by(name=data.get('name')).first()
        if existing:
            return jsonify({'error': f"经办人 '{data.get('name')}' 已存在"}), 400
        
        # 创建经办人
        operator = Operator.from_dict(data)
        
        db.session.add(operator)
        db.session.commit()
        
        return jsonify({
            'message': '经办人创建成功',
            'operator': operator.to_dict()
        }), 201
        
    except ValueError as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@operators_bp.route('/<int:operator_id>', methods=['PUT'])
@login_required
@role_required('admin', 'supervisor')
def update_operator(operator_id):
    """
    更新经办人
    
    Request Body:
        - name: 经办人姓名
        - contact_info: 联系方式
    """
    try:
        operator = Operator.query.get(operator_id)
        
        if not operator:
            return jsonify({'error': '经办人不存在'}), 404
        
        data = request.get_json()
        
        if not data:
            return jsonify({'error': '请提供更新信息'}), 400
        
        # 检查姓名唯一性（如果更新了姓名）
        if 'name' in data and data['name'] != operator.name:
            existing = Operator.query.filter_by(name=data['name']).first()
            if existing:
                return jsonify({'error': f"经办人 '{data['name']}' 已存在"}), 400
        
        # 更新字段
        if 'name' in data:
            operator.name = data['name']
        
        if 'contact_info' in data:
            operator.contact_info = data['contact_info']
        
        db.session.commit()
        
        return jsonify({
            'message': '经办人更新成功',
            'operator': operator.to_dict()
        }), 200
        
    except ValueError as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@operators_bp.route('/<int:operator_id>', methods=['DELETE'])
@login_required
@role_required('admin')
def delete_operator(operator_id):
    """删除经办人（仅管理员）"""
    try:
        operator = Operator.query.get(operator_id)
        
        if not operator:
            return jsonify({'error': '经办人不存在'}), 404
        
        # 检查是否有关联的回款记录
        from app.models.payment_record import PaymentRecord
        record_count = PaymentRecord.query.filter_by(operator_id=operator_id).count()
        
        if record_count > 0:
            return jsonify({
                'error': f'无法删除：该经办人有 {record_count} 条关联的回款记录'
            }), 400
        
        db.session.delete(operator)
        db.session.commit()
        
        return jsonify({'message': '经办人删除成功'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
