"""
PaymentRecord 模型单元测试
测试回款记录模型的核心功能
"""
import pytest
from datetime import datetime, date
from decimal import Decimal
from app.models import PaymentRecord, PaymentStatus, User, UserRole, CooperationUnit, Operator


class TestPaymentRecordModel:
    """PaymentRecord 模型测试类"""
    
    def test_create_payment_record_with_required_fields(self, db_session, sample_user, sample_cooperation_unit, sample_operator):
        """测试创建包含所有必需字段的回款记录"""
        record = PaymentRecord(
            cooperation_unit_id=sample_cooperation_unit.id,
            receivable_amount=Decimal('10000.00'),
            record_date=date(2025, 1, 15),
            recorder_id=sample_user.id,
            payment_status='未回款',
            operator_id=sample_operator.id
        )
        
        db_session.add(record)
        db_session.commit()
        
        # 验证记录已创建
        assert record.id is not None
        assert record.cooperation_unit_id == sample_cooperation_unit.id
        assert record.receivable_amount == Decimal('10000.00')
        assert record.record_date == date(2025, 1, 15)
        assert record.recorder_id == sample_user.id
        assert record.payment_status == PaymentStatus.UNPAID
        assert record.operator_id == sample_operator.id
    
    def test_create_payment_record_with_all_fields(self, db_session, sample_user, sample_cooperation_unit, sample_operator):
        """测试创建包含所有字段的回款记录"""
        record = PaymentRecord(
            cooperation_unit_id=sample_cooperation_unit.id,
            receivable_amount=Decimal('10000.00'),
            record_date=date(2025, 1, 15),
            recorder_id=sample_user.id,
            payment_status='已回款',
            operator_id=sample_operator.id,
            banking_channel='农业银行',
            payment_year_month='2025.01',
            payment_time=datetime(2025, 1, 15, 10, 30, 0),
            actual_payment_amount=Decimal('10000.00'),
            account_balance_status='正常',
            balance_amount=Decimal('0.00'),
            remarks='测试备注'
        )
        
        db_session.add(record)
        db_session.commit()
        
        # 验证所有字段
        assert record.banking_channel == '农业银行'
        assert record.payment_year_month == '2025.01'
        assert record.payment_time == datetime(2025, 1, 15, 10, 30, 0)
        assert record.actual_payment_amount == Decimal('10000.00')
        assert record.account_balance_status == '正常'
        assert record.balance_amount == Decimal('0.00')
        assert record.remarks == '测试备注'
    
    def test_payment_status_enum_constraint(self, db_session, sample_user, sample_cooperation_unit, sample_operator):
        """测试回款状态枚举约束"""
        # 测试有效状态
        record1 = PaymentRecord(
            cooperation_unit_id=sample_cooperation_unit.id,
            receivable_amount=Decimal('10000.00'),
            record_date=date(2025, 1, 15),
            recorder_id=sample_user.id,
            payment_status='已回款',
            operator_id=sample_operator.id
        )
        assert record1.payment_status == PaymentStatus.PAID
        
        record2 = PaymentRecord(
            cooperation_unit_id=sample_cooperation_unit.id,
            receivable_amount=Decimal('10000.00'),
            record_date=date(2025, 1, 15),
            recorder_id=sample_user.id,
            payment_status='未回款',
            operator_id=sample_operator.id
        )
        assert record2.payment_status == PaymentStatus.UNPAID
        
        # 测试无效状态
        with pytest.raises(ValueError, match="无效的回款状态"):
            PaymentRecord(
                cooperation_unit_id=sample_cooperation_unit.id,
                receivable_amount=Decimal('10000.00'),
                record_date=date(2025, 1, 15),
                recorder_id=sample_user.id,
                payment_status='无效状态',
                operator_id=sample_operator.id
            )
    
    def test_foreign_key_relationships(self, db_session, sample_user, sample_cooperation_unit, sample_operator):
        """测试外键关系"""
        record = PaymentRecord(
            cooperation_unit_id=sample_cooperation_unit.id,
            receivable_amount=Decimal('10000.00'),
            record_date=date(2025, 1, 15),
            recorder_id=sample_user.id,
            payment_status='未回款',
            operator_id=sample_operator.id
        )
        
        db_session.add(record)
        db_session.commit()
        
        # 验证关系
        assert record.cooperation_unit == sample_cooperation_unit
        assert record.recorder == sample_user
        assert record.operator == sample_operator
        
        # 验证反向关系
        assert record in sample_cooperation_unit.payment_records
        assert record in sample_user.recorded_payments
        assert record in sample_operator.payment_records
    
    def test_calculate_balance_basic(self, db_session, sample_user, sample_cooperation_unit, sample_operator):
        """测试基本账户结余计算"""
        record = PaymentRecord(
            cooperation_unit_id=sample_cooperation_unit.id,
            receivable_amount=Decimal('10000.00'),
            record_date=date(2025, 1, 15),
            recorder_id=sample_user.id,
            payment_status='已回款',
            operator_id=sample_operator.id,
            actual_payment_amount=Decimal('10000.00')
        )
        
        # 无之前结余：0 + 10000 - 10000 = 0
        balance = record.calculate_balance()
        assert balance == Decimal('0.00')
        
        # 有之前结余：5000 + 10000 - 10000 = 5000
        balance = record.calculate_balance(previous_balance=Decimal('5000.00'))
        assert balance == Decimal('5000.00')
    
    def test_calculate_balance_with_partial_payment(self, db_session, sample_user, sample_cooperation_unit, sample_operator):
        """测试部分回款的结余计算"""
        record = PaymentRecord(
            cooperation_unit_id=sample_cooperation_unit.id,
            receivable_amount=Decimal('10000.00'),
            record_date=date(2025, 1, 15),
            recorder_id=sample_user.id,
            payment_status='未回款',
            operator_id=sample_operator.id,
            actual_payment_amount=Decimal('5000.00')
        )
        
        # 0 + 5000 - 10000 = -5000 (欠款)
        balance = record.calculate_balance()
        assert balance == Decimal('-5000.00')
    
    def test_calculate_balance_with_overpayment(self, db_session, sample_user, sample_cooperation_unit, sample_operator):
        """测试超额回款的结余计算"""
        record = PaymentRecord(
            cooperation_unit_id=sample_cooperation_unit.id,
            receivable_amount=Decimal('10000.00'),
            record_date=date(2025, 1, 15),
            recorder_id=sample_user.id,
            payment_status='已回款',
            operator_id=sample_operator.id,
            actual_payment_amount=Decimal('15000.00')
        )
        
        # 0 + 15000 - 10000 = 5000 (多付)
        balance = record.calculate_balance()
        assert balance == Decimal('5000.00')
    
    def test_calculate_balance_with_no_actual_payment(self, db_session, sample_user, sample_cooperation_unit, sample_operator):
        """测试无实际回款的结余计算"""
        record = PaymentRecord(
            cooperation_unit_id=sample_cooperation_unit.id,
            receivable_amount=Decimal('10000.00'),
            record_date=date(2025, 1, 15),
            recorder_id=sample_user.id,
            payment_status='未回款',
            operator_id=sample_operator.id
        )
        
        # 0 + 0 - 10000 = -10000
        balance = record.calculate_balance()
        assert balance == Decimal('-10000.00')
    
    def test_update_balance_auto_set(self, db_session, sample_user, sample_cooperation_unit, sample_operator):
        """测试自动设置结余金额"""
        record = PaymentRecord(
            cooperation_unit_id=sample_cooperation_unit.id,
            receivable_amount=Decimal('10000.00'),
            record_date=date(2025, 1, 15),
            recorder_id=sample_user.id,
            payment_status='已回款',
            operator_id=sample_operator.id,
            actual_payment_amount=Decimal('8000.00')
        )
        
        # 自动设置结余
        balance = record.update_balance(previous_balance=Decimal('2000.00'))
        
        assert balance == Decimal('0.00')
        assert record.balance_amount == Decimal('0.00')
    
    def test_update_balance_no_auto_set(self, db_session, sample_user, sample_cooperation_unit, sample_operator):
        """测试不自动设置结余金额"""
        record = PaymentRecord(
            cooperation_unit_id=sample_cooperation_unit.id,
            receivable_amount=Decimal('10000.00'),
            record_date=date(2025, 1, 15),
            recorder_id=sample_user.id,
            payment_status='已回款',
            operator_id=sample_operator.id,
            actual_payment_amount=Decimal('8000.00')
        )
        
        # 不自动设置结余
        balance = record.update_balance(previous_balance=Decimal('2000.00'), auto_set=False)
        
        assert balance == Decimal('0.00')
        assert record.balance_amount is None
    
    def test_validate_required_fields_success(self):
        """测试必需字段验证成功"""
        is_valid, error = PaymentRecord.validate_required_fields(
            cooperation_unit_id=1,
            receivable_amount=Decimal('10000.00'),
            record_date=date(2025, 1, 15),
            recorder_id=1,
            payment_status='已回款',
            operator_id=1
        )
        
        assert is_valid is True
        assert error == ""
    
    def test_validate_required_fields_missing_cooperation_unit(self):
        """测试缺少合作单位 ID"""
        is_valid, error = PaymentRecord.validate_required_fields(
            cooperation_unit_id=None,
            receivable_amount=Decimal('10000.00'),
            record_date=date(2025, 1, 15),
            recorder_id=1,
            payment_status='已回款',
            operator_id=1
        )
        
        assert is_valid is False
        assert "合作单位 ID 不能为空" in error
    
    def test_validate_required_fields_invalid_amount(self):
        """测试无效金额"""
        is_valid, error = PaymentRecord.validate_required_fields(
            cooperation_unit_id=1,
            receivable_amount=Decimal('-100.00'),
            record_date=date(2025, 1, 15),
            recorder_id=1,
            payment_status='已回款',
            operator_id=1
        )
        
        assert is_valid is False
        assert "应回款金额必须大于零" in error
    
    def test_validate_required_fields_invalid_status(self):
        """测试无效回款状态"""
        is_valid, error = PaymentRecord.validate_required_fields(
            cooperation_unit_id=1,
            receivable_amount=Decimal('10000.00'),
            record_date=date(2025, 1, 15),
            recorder_id=1,
            payment_status='无效状态',
            operator_id=1
        )
        
        assert is_valid is False
        assert "无效的回款状态" in error
    
    def test_validate_amounts_success(self):
        """测试金额验证成功"""
        is_valid, error = PaymentRecord.validate_amounts(
            receivable_amount=Decimal('10000.00'),
            actual_payment_amount=Decimal('10000.00'),
            balance_amount=Decimal('0.00')
        )
        
        assert is_valid is True
        assert error == ""
    
    def test_validate_amounts_negative_actual_payment(self):
        """测试负数实回款金额"""
        is_valid, error = PaymentRecord.validate_amounts(
            receivable_amount=Decimal('10000.00'),
            actual_payment_amount=Decimal('-100.00'),
            balance_amount=Decimal('0.00')
        )
        
        assert is_valid is False
        assert "实回款金额不能为负数" in error
    
    def test_validate_amounts_negative_balance_allowed(self):
        """测试允许负数结余金额"""
        is_valid, error = PaymentRecord.validate_amounts(
            receivable_amount=Decimal('10000.00'),
            actual_payment_amount=Decimal('5000.00'),
            balance_amount=Decimal('-5000.00')
        )
        
        assert is_valid is True
        assert error == ""
    
    def test_to_dict_basic(self, db_session, sample_user, sample_cooperation_unit, sample_operator):
        """测试转换为字典（基本）"""
        record = PaymentRecord(
            cooperation_unit_id=sample_cooperation_unit.id,
            receivable_amount=Decimal('10000.00'),
            record_date=date(2025, 1, 15),
            recorder_id=sample_user.id,
            payment_status='已回款',
            operator_id=sample_operator.id,
            actual_payment_amount=Decimal('10000.00')
        )
        
        db_session.add(record)
        db_session.commit()
        
        data = record.to_dict()
        
        assert data['cooperation_unit_id'] == sample_cooperation_unit.id
        assert data['receivable_amount'] == 10000.00
        assert data['record_date'] == '2025-01-15'
        assert data['recorder_id'] == sample_user.id
        assert data['payment_status'] == '已回款'
        assert data['operator_id'] == sample_operator.id
        assert data['actual_payment_amount'] == 10000.00
    
    def test_to_dict_with_relations(self, db_session, sample_user, sample_cooperation_unit, sample_operator):
        """测试转换为字典（包含关系）"""
        record = PaymentRecord(
            cooperation_unit_id=sample_cooperation_unit.id,
            receivable_amount=Decimal('10000.00'),
            record_date=date(2025, 1, 15),
            recorder_id=sample_user.id,
            payment_status='已回款',
            operator_id=sample_operator.id
        )
        
        db_session.add(record)
        db_session.commit()
        
        data = record.to_dict(include_relations=True)
        
        assert 'cooperation_unit' in data
        assert data['cooperation_unit']['name'] == sample_cooperation_unit.name
        assert 'recorder' in data
        assert data['recorder']['username'] == sample_user.username
        assert 'operator' in data
        assert data['operator']['name'] == sample_operator.name
    
    def test_from_dict_success(self):
        """测试从字典创建回款记录"""
        data = {
            'cooperation_unit_id': 1,
            'receivable_amount': '10000.00',
            'record_date': '2025-01-15',
            'recorder_id': 1,
            'payment_status': '已回款',
            'operator_id': 1,
            'banking_channel': '农业银行',
            'actual_payment_amount': '10000.00'
        }
        
        record = PaymentRecord.from_dict(data)
        
        assert record.cooperation_unit_id == 1
        assert record.receivable_amount == Decimal('10000.00')
        assert record.record_date == date(2025, 1, 15)
        assert record.recorder_id == 1
        assert record.payment_status == PaymentStatus.PAID
        assert record.operator_id == 1
        assert record.banking_channel == '农业银行'
        assert record.actual_payment_amount == Decimal('10000.00')
    
    def test_from_dict_invalid_date_format(self):
        """测试无效日期格式"""
        data = {
            'cooperation_unit_id': 1,
            'receivable_amount': '10000.00',
            'record_date': '15/01/2025',  # 错误格式
            'recorder_id': 1,
            'payment_status': '已回款',
            'operator_id': 1
        }
        
        with pytest.raises(ValueError, match="记录日期格式必须为 YYYY-MM-DD"):
            PaymentRecord.from_dict(data)
    
    def test_from_dict_missing_required_field(self):
        """测试缺少必需字段"""
        data = {
            'cooperation_unit_id': 1,
            'receivable_amount': '10000.00',
            # 缺少 record_date
            'recorder_id': 1,
            'payment_status': '已回款',
            'operator_id': 1
        }
        
        with pytest.raises(ValueError, match="记录日期不能为空"):
            PaymentRecord.from_dict(data)
    
    def test_repr(self, db_session, sample_user, sample_cooperation_unit, sample_operator):
        """测试字符串表示"""
        record = PaymentRecord(
            cooperation_unit_id=sample_cooperation_unit.id,
            receivable_amount=Decimal('10000.00'),
            record_date=date(2025, 1, 15),
            recorder_id=sample_user.id,
            payment_status='已回款',
            operator_id=sample_operator.id
        )
        
        db_session.add(record)
        db_session.commit()
        
        repr_str = repr(record)
        assert 'PaymentRecord' in repr_str
        assert sample_cooperation_unit.name in repr_str
        assert '已回款' in repr_str
