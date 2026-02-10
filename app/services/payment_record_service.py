"""
回款记录服务
处理回款记录的业务逻辑
"""
from typing import List, Optional, Tuple
from decimal import Decimal
from datetime import date
from app import db
from app.models.payment_record import PaymentRecord, PaymentStatus
from app.models.user import User


class PaymentRecordService:
    """回款记录服务"""
    
    @staticmethod
    def create_record(
        cooperation_unit_id: int,
        receivable_amount: Decimal,
        record_date: date,
        recorder_id: int,
        payment_status: str,
        operator_id: int,
        **kwargs
    ) -> Tuple[bool, Optional[PaymentRecord], Optional[str]]:
        """创建回款记录"""
        try:
            # 验证必需字段
            is_valid, error = PaymentRecord.validate_required_fields(
                cooperation_unit_id, receivable_amount, record_date,
                recorder_id, payment_status, operator_id
            )
            if not is_valid:
                return False, None, error
            
            # 创建记录
            record = PaymentRecord(
                cooperation_unit_id=cooperation_unit_id,
                receivable_amount=receivable_amount,
                record_date=record_date,
                recorder_id=recorder_id,
                payment_status=payment_status,
                operator_id=operator_id,
                **kwargs
            )
            
            db.session.add(record)
            db.session.commit()
            
            return True, record, None
            
        except Exception as e:
            db.session.rollback()
            return False, None, str(e)
    
    @staticmethod
    def get_record(record_id: int) -> Optional[PaymentRecord]:
        """获取单个记录"""
        return PaymentRecord.query.get(record_id)
    
    @staticmethod
    def list_records(
        payment_status: Optional[str] = None,
        operator_id: Optional[int] = None,
        cooperation_unit_id: Optional[int] = None,
        limit: int = 20,
        offset: int = 0
    ) -> List[PaymentRecord]:
        """列出记录（支持筛选）"""
        query = PaymentRecord.query
        
        if payment_status:
            query = query.filter_by(payment_status=PaymentStatus(payment_status))
        if operator_id:
            query = query.filter_by(operator_id=operator_id)
        if cooperation_unit_id:
            query = query.filter_by(cooperation_unit_id=cooperation_unit_id)
        
        return query.order_by(PaymentRecord.record_date.desc()).limit(limit).offset(offset).all()
    
    @staticmethod
    def update_record(
        record_id: int,
        **updates
    ) -> Tuple[bool, Optional[PaymentRecord], Optional[str]]:
        """更新记录"""
        try:
            record = PaymentRecord.query.get(record_id)
            if not record:
                return False, None, "记录不存在"
            
            # 更新字段
            for key, value in updates.items():
                if hasattr(record, key):
                    setattr(record, key, value)
            
            db.session.commit()
            return True, record, None
            
        except Exception as e:
            db.session.rollback()
            return False, None, str(e)
    
    @staticmethod
    def delete_record(record_id: int) -> Tuple[bool, Optional[str]]:
        """删除记录"""
        try:
            record = PaymentRecord.query.get(record_id)
            if not record:
                return False, "记录不存在"
            
            db.session.delete(record)
            db.session.commit()
            return True, None
            
        except Exception as e:
            db.session.rollback()
            return False, str(e)
