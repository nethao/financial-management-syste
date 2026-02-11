"""
合作单位管理 API 路由
提供合作单位的 CRUD 操作
"""
from flask import request, jsonify, g
from app import db
from app.models.cooperation_unit import CooperationUnit
from app.utils.decorators import login_required, role_required
from datetime import datetime
from decimal import Decimal
from app.api import cooperation_units_bp


@cooperation_units_bp.route('', methods=['GET'])
@login_required
def get_cooperation_units():
    """
    获取合作单位列表
    
    Query Parameters:
        - page: 页码（默认 1）
        - per_page: 每页数量（默认 20）
        - search: 搜索关键词（按名称搜索）
    """
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        search = request.args.get('search', '', type=str)
        
        # 构建查询
        query = CooperationUnit.query
        
        if search:
            query = query.filter(CooperationUnit.name.like(f'%{search}%'))
        
        # 分页
        pagination = query.order_by(CooperationUnit.cooperation_date.desc()).paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
        
        return jsonify({
            'units': [unit.to_dict() for unit in pagination.items],
            'total': pagination.total,
            'page': page,
            'per_page': per_page,
            'pages': pagination.pages
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@cooperation_units_bp.route('/<int:unit_id>', methods=['GET'])
@login_required
def get_cooperation_unit(unit_id):
    """获取单个合作单位详情"""
    try:
        unit = CooperationUnit.query.get(unit_id)
        
        if not unit:
            return jsonify({'error': '合作单位不存在'}), 404
        
        return jsonify(unit.to_dict()), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@cooperation_units_bp.route('', methods=['POST'])
@login_required
@role_required('admin', 'supervisor')
def create_cooperation_unit():
    """
    创建合作单位
    
    Request Body:
        - name: 合作单位名称（必需）
        - cooperation_form: 合作形式（必需）
        - cooperation_amount: 合作金额（必需）
        - cooperation_date: 合作日期（必需，格式：YYYY-MM-DD）
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': '请提供合作单位信息'}), 400
        
        # 检查名称是否已存在
        existing = CooperationUnit.query.filter_by(name=data.get('name')).first()
        if existing:
            return jsonify({'error': f"合作单位 '{data.get('name')}' 已存在"}), 400
        
        # 创建合作单位
        unit = CooperationUnit.from_dict(data)
        
        db.session.add(unit)
        db.session.commit()
        
        return jsonify({
            'message': '合作单位创建成功',
            'unit': unit.to_dict()
        }), 201
        
    except ValueError as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@cooperation_units_bp.route('/<int:unit_id>', methods=['PUT'])
@login_required
@role_required('admin', 'supervisor')
def update_cooperation_unit(unit_id):
    """
    更新合作单位
    
    Request Body:
        - name: 合作单位名称
        - cooperation_form: 合作形式
        - cooperation_amount: 合作金额
        - cooperation_date: 合作日期
    """
    try:
        unit = CooperationUnit.query.get(unit_id)
        
        if not unit:
            return jsonify({'error': '合作单位不存在'}), 404
        
        data = request.get_json()
        
        if not data:
            return jsonify({'error': '请提供更新信息'}), 400
        
        # 检查名称唯一性（如果更新了名称）
        if 'name' in data and data['name'] != unit.name:
            existing = CooperationUnit.query.filter_by(name=data['name']).first()
            if existing:
                return jsonify({'error': f"合作单位 '{data['name']}' 已存在"}), 400
        
        # 更新字段
        if 'name' in data:
            unit.name = data['name']
        
        if 'cooperation_form' in data:
            from app.models.cooperation_unit import CooperationForm
            try:
                unit.cooperation_form = CooperationForm(data['cooperation_form'])
            except ValueError:
                return jsonify({'error': f"无效的合作形式: {data['cooperation_form']}"}), 400
        
        if 'cooperation_amount' in data:
            unit.cooperation_amount = Decimal(str(data['cooperation_amount']))
        
        if 'cooperation_date' in data:
            if isinstance(data['cooperation_date'], str):
                unit.cooperation_date = datetime.strptime(data['cooperation_date'], '%Y-%m-%d').date()
            else:
                unit.cooperation_date = data['cooperation_date']
        
        db.session.commit()
        
        return jsonify({
            'message': '合作单位更新成功',
            'unit': unit.to_dict()
        }), 200
        
    except ValueError as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@cooperation_units_bp.route('/<int:unit_id>', methods=['DELETE'])
@login_required
@role_required('admin')
def delete_cooperation_unit(unit_id):
    """删除合作单位（仅管理员）"""
    try:
        unit = CooperationUnit.query.get(unit_id)
        
        if not unit:
            return jsonify({'error': '合作单位不存在'}), 404
        
        # 检查是否有关联的回款记录
        from app.models.payment_record import PaymentRecord
        record_count = PaymentRecord.query.filter_by(cooperation_unit_id=unit_id).count()
        
        if record_count > 0:
            return jsonify({
                'error': f'无法删除：该合作单位有 {record_count} 条关联的回款记录'
            }), 400
        
        db.session.delete(unit)
        db.session.commit()
        
        return jsonify({'message': '合作单位删除成功'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
