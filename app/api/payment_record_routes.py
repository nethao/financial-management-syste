"""
回款记录 API 路由
"""
from flask import request, jsonify, g
from app.api import payment_records_bp
from app.utils.decorators import login_required, permission_required
from app.services.payment_record_service import PaymentRecordService
from decimal import Decimal
from datetime import datetime


@payment_records_bp.route('', methods=['GET'])
@login_required
@permission_required('payment_record', 'view')
def list_records():
    """获取回款记录列表"""
    # 获取查询参数
    payment_status = request.args.get('payment_status')
    operator_id = request.args.get('operator_id', type=int)
    cooperation_unit_id = request.args.get('cooperation_unit_id', type=int)
    limit = request.args.get('limit', 20, type=int)
    offset = request.args.get('offset', 0, type=int)
    
    # 查询记录
    records = PaymentRecordService.list_records(
        payment_status=payment_status,
        operator_id=operator_id,
        cooperation_unit_id=cooperation_unit_id,
        limit=limit,
        offset=offset
    )
    
    return jsonify({
        'records': [record.to_dict(include_relations=True) for record in records],
        'total': len(records)
    }), 200


@payment_records_bp.route('/<int:record_id>', methods=['GET'])
@login_required
@permission_required('payment_record', 'view')
def get_record(record_id):
    """获取单个回款记录"""
    record = PaymentRecordService.get_record(record_id)
    
    if not record:
        return jsonify({'error': 'not_found', 'message': '记录不存在'}), 404
    
    # 检查访问权限
    if not g.current_user.can_access_record(record):
        return jsonify({'error': 'permission_denied', 'message': '无权访问此记录'}), 403
    
    return jsonify({'record': record.to_dict(include_relations=True)}), 200


@payment_records_bp.route('', methods=['POST'])
@login_required
@permission_required('payment_record', 'create')
def create_record():
    """创建回款记录"""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'invalid_request', 'message': '请提供记录数据'}), 400
    
    # 解析日期
    record_date_str = data.get('record_date')
    if record_date_str:
        record_date = datetime.strptime(record_date_str, '%Y-%m-%d').date()
    else:
        return jsonify({'error': 'invalid_request', 'message': '缺少记录日期'}), 400
    
    # 创建记录
    success, record, error = PaymentRecordService.create_record(
        cooperation_unit_id=data.get('cooperation_unit_id'),
        receivable_amount=Decimal(str(data.get('receivable_amount', 0))),
        record_date=record_date,
        recorder_id=g.current_user.id,
        payment_status=data.get('payment_status', '未回款'),
        operator_id=data.get('operator_id'),
        banking_channel=data.get('banking_channel'),
        payment_year_month=data.get('payment_year_month'),
        actual_payment_amount=Decimal(str(data.get('actual_payment_amount', 0))) if data.get('actual_payment_amount') else None,
        remarks=data.get('remarks')
    )
    
    if not success:
        return jsonify({'error': 'creation_failed', 'message': error}), 400
    
    return jsonify({
        'message': '创建成功',
        'record': record.to_dict()
    }), 201
