"""
PaymentRecord 模型
管理回款记录信息
"""
from datetime import datetime, date
from enum import Enum
from decimal import Decimal
from typing import Optional
from app import db


class PaymentStatus(str, Enum):
    """回款状态枚举"""
    PAID = '已回款'  # 已回款
    UNPAID = '未回款'  # 未回款


class PaymentRecord(db.Model):
    """
    回款记录模型
    
    存储回款记录的详细信息，包括金额、日期、状态和相关方
    这是系统的核心模型，连接了所有其他模型
    """
    __tablename__ = 'payment_records'
    
    # 主键
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    
    # 回款信息
    banking_channel = db.Column(db.String(100), nullable=True)  # 回款行
    payment_year_month = db.Column(db.String(20), nullable=True, index=True)  # 回款年月
    payment_time = db.Column(db.DateTime, nullable=True)  # 回款时间
    
    # 金额信息
    actual_payment_amount = db.Column(db.Numeric(15, 2), nullable=True)  # 实回款金额
    receivable_amount = db.Column(db.Numeric(15, 2), nullable=False)  # 应回款金额
    
    # 记录信息
    record_date = db.Column(db.Date, nullable=False, index=True)  # 记录日期
    payment_status = db.Column(db.Enum(PaymentStatus), nullable=False, index=True)  # 回款状态
    
    # 账户结余信息
    account_balance_status = db.Column(db.String(50), nullable=True)  # 账户结余状态
    balance_amount = db.Column(db.Numeric(15, 2), nullable=True)  # 结余金额
    
    # 备注
    remarks = db.Column(db.Text, nullable=True)  # 备注
    
    # 外键关系
    cooperation_unit_id = db.Column(
        db.Integer,
        db.ForeignKey('cooperation_units.id', ondelete='RESTRICT'),
        nullable=False,
        index=True
    )
    recorder_id = db.Column(
        db.Integer,
        db.ForeignKey('users.id', ondelete='RESTRICT'),
        nullable=False
    )
    operator_id = db.Column(
        db.Integer,
        db.ForeignKey('operators.id', ondelete='RESTRICT'),
        nullable=False,
        index=True
    )
    
    # 时间戳
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )
    
    # 关系定义
    cooperation_unit = db.relationship(
        'CooperationUnit',
        backref=db.backref('payment_records', lazy='dynamic'),
        foreign_keys=[cooperation_unit_id]
    )
    
    recorder = db.relationship(
        'User',
        backref=db.backref('recorded_payments', lazy='dynamic'),
        foreign_keys=[recorder_id]
    )
    
    operator = db.relationship(
        'Operator',
        backref=db.backref('payment_records', lazy='dynamic'),
        foreign_keys=[operator_id]
    )
    
    def __repr__(self):
        return (
            f'<PaymentRecord {self.id} - '
            f'{self.cooperation_unit.name if self.cooperation_unit else "N/A"} - '
            f'{self.payment_status.value}>'
        )
    
    def __init__(
        self,
        cooperation_unit_id: int,
        receivable_amount: Decimal,
        record_date: date,
        recorder_id: int,
        payment_status: str,
        operator_id: int,
        banking_channel: Optional[str] = None,
        payment_year_month: Optional[str] = None,
        payment_time: Optional[datetime] = None,
        actual_payment_amount: Optional[Decimal] = None,
        account_balance_status: Optional[str] = None,
        balance_amount: Optional[Decimal] = None,
        remarks: Optional[str] = None,
        **kwargs
    ):
        """
        初始化回款记录
        
        Args:
            cooperation_unit_id: 合作单位 ID
            receivable_amount: 应回款金额
            record_date: 记录日期
            recorder_id: 回款记录人 ID
            payment_status: 回款状态
            operator_id: 经办人 ID
            banking_channel: 回款行（可选）
            payment_year_month: 回款年月（可选）
            payment_time: 回款时间（可选）
            actual_payment_amount: 实回款金额（可选）
            account_balance_status: 账户结余状态（可选）
            balance_amount: 结余金额（可选）
            remarks: 备注（可选）
            **kwargs: 其他参数
        """
        super().__init__(**kwargs)
        
        # 必需字段
        self.cooperation_unit_id = cooperation_unit_id
        self.receivable_amount = receivable_amount
        self.record_date = record_date
        self.recorder_id = recorder_id
        self.operator_id = operator_id
        
        # 处理回款状态枚举
        if isinstance(payment_status, PaymentStatus):
            self.payment_status = payment_status
        elif isinstance(payment_status, str):
            try:
                self.payment_status = PaymentStatus(payment_status)
            except ValueError:
                raise ValueError(
                    f"无效的回款状态: {payment_status}. "
                    f"必须是以下之一: {', '.join([s.value for s in PaymentStatus])}"
                )
        else:
            raise TypeError("payment_status 必须是字符串或 PaymentStatus 枚举")
        
        # 可选字段
        self.banking_channel = banking_channel
        self.payment_year_month = payment_year_month
        self.payment_time = payment_time
        self.actual_payment_amount = actual_payment_amount
        self.account_balance_status = account_balance_status
        self.balance_amount = balance_amount
        self.remarks = remarks
    
    @staticmethod
    def validate_required_fields(
        cooperation_unit_id: int,
        receivable_amount: Decimal,
        record_date: date,
        recorder_id: int,
        payment_status: str,
        operator_id: int
    ) -> tuple[bool, str]:
        """
        验证必需字段
        
        Args:
            cooperation_unit_id: 合作单位 ID
            receivable_amount: 应回款金额
            record_date: 记录日期
            recorder_id: 回款记录人 ID
            payment_status: 回款状态
            operator_id: 经办人 ID
            
        Returns:
            (is_valid, error_message): 验证结果和错误消息
        """
        if cooperation_unit_id is None:
            return False, "合作单位 ID 不能为空"
        
        if not isinstance(cooperation_unit_id, int) or cooperation_unit_id <= 0:
            return False, "合作单位 ID 必须是正整数"
        
        if receivable_amount is None:
            return False, "应回款金额不能为空"
        
        if receivable_amount <= 0:
            return False, "应回款金额必须大于零"
        
        if record_date is None:
            return False, "记录日期不能为空"
        
        if not isinstance(record_date, date):
            return False, "记录日期必须是有效的日期对象"
        
        if recorder_id is None:
            return False, "回款记录人 ID 不能为空"
        
        if not isinstance(recorder_id, int) or recorder_id <= 0:
            return False, "回款记录人 ID 必须是正整数"
        
        if not payment_status:
            return False, "回款状态不能为空"
        
        # 验证回款状态是否有效
        valid_statuses = [s.value for s in PaymentStatus]
        if payment_status not in valid_statuses:
            return False, (
                f"无效的回款状态: {payment_status}. "
                f"必须是以下之一: {', '.join(valid_statuses)}"
            )
        
        if operator_id is None:
            return False, "经办人 ID 不能为空"
        
        if not isinstance(operator_id, int) or operator_id <= 0:
            return False, "经办人 ID 必须是正整数"
        
        return True, ""
    
    @staticmethod
    def validate_amounts(
        receivable_amount: Optional[Decimal],
        actual_payment_amount: Optional[Decimal],
        balance_amount: Optional[Decimal]
    ) -> tuple[bool, str]:
        """
        验证金额字段
        
        Args:
            receivable_amount: 应回款金额
            actual_payment_amount: 实回款金额
            balance_amount: 结余金额
            
        Returns:
            (is_valid, error_message): 验证结果和错误消息
        """
        if receivable_amount is not None and receivable_amount <= 0:
            return False, "应回款金额必须大于零"
        
        if actual_payment_amount is not None and actual_payment_amount < 0:
            return False, "实回款金额不能为负数"
        
        # 结余金额可以为负数（表示欠款）
        
        return True, ""
    
    def calculate_balance(
        self,
        previous_balance: Optional[Decimal] = None
    ) -> Decimal:
        """
        计算账户结余
        
        账户结余 = 之前的结余 + 实回款金额 - 应回款金额
        
        Args:
            previous_balance: 之前的结余金额（可选，默认为 0）
            
        Returns:
            Decimal: 计算后的账户结余
        """
        if previous_balance is None:
            previous_balance = Decimal('0')
        
        actual = self.actual_payment_amount or Decimal('0')
        receivable = self.receivable_amount or Decimal('0')
        
        return previous_balance + actual - receivable
    
    def update_balance(
        self,
        previous_balance: Optional[Decimal] = None,
        auto_set: bool = True
    ) -> Decimal:
        """
        更新账户结余
        
        Args:
            previous_balance: 之前的结余金额（可选，默认为 0）
            auto_set: 是否自动设置 balance_amount 字段（默认为 True）
            
        Returns:
            Decimal: 计算后的账户结余
        """
        new_balance = self.calculate_balance(previous_balance)
        
        if auto_set:
            self.balance_amount = new_balance
        
        return new_balance
    
    def to_dict(self, include_relations: bool = False) -> dict:
        """
        将回款记录对象转换为字典
        
        Args:
            include_relations: 是否包含关联对象的详细信息
            
        Returns:
            dict: 回款记录信息字典
        """
        data = {
            'id': self.id,
            'banking_channel': self.banking_channel,
            'payment_year_month': self.payment_year_month,
            'payment_time': self.payment_time.isoformat() if self.payment_time else None,
            'cooperation_unit_id': self.cooperation_unit_id,
            'actual_payment_amount': float(self.actual_payment_amount) if self.actual_payment_amount else None,
            'receivable_amount': float(self.receivable_amount) if self.receivable_amount else None,
            'record_date': self.record_date.isoformat() if self.record_date else None,
            'recorder_id': self.recorder_id,
            'payment_status': self.payment_status.value,
            'account_balance_status': self.account_balance_status,
            'balance_amount': float(self.balance_amount) if self.balance_amount else None,
            'remarks': self.remarks,
            'operator_id': self.operator_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_relations:
            data['cooperation_unit'] = self.cooperation_unit.to_dict() if self.cooperation_unit else None
            data['recorder'] = self.recorder.to_dict() if self.recorder else None
            data['operator'] = self.operator.to_dict() if self.operator else None
        
        return data
    
    @classmethod
    def from_dict(cls, data: dict) -> 'PaymentRecord':
        """
        从字典创建回款记录对象
        
        Args:
            data: 包含回款记录信息的字典
            
        Returns:
            PaymentRecord: 回款记录实例
            
        Raises:
            ValueError: 如果数据验证失败
        """
        # 提取必需字段
        cooperation_unit_id = data.get('cooperation_unit_id')
        receivable_amount = data.get('receivable_amount')
        record_date = data.get('record_date')
        recorder_id = data.get('recorder_id')
        payment_status = data.get('payment_status')
        operator_id = data.get('operator_id')
        
        # 处理日期字符串
        if isinstance(record_date, str):
            try:
                record_date = datetime.strptime(record_date, '%Y-%m-%d').date()
            except ValueError:
                raise ValueError("记录日期格式必须为 YYYY-MM-DD")
        
        # 处理金额
        if receivable_amount is not None:
            receivable_amount = Decimal(str(receivable_amount))
        
        # 验证必需字段
        is_valid, error_message = cls.validate_required_fields(
            cooperation_unit_id,
            receivable_amount,
            record_date,
            recorder_id,
            payment_status,
            operator_id
        )
        if not is_valid:
            raise ValueError(error_message)
        
        # 提取可选字段
        banking_channel = data.get('banking_channel')
        payment_year_month = data.get('payment_year_month')
        payment_time = data.get('payment_time')
        actual_payment_amount = data.get('actual_payment_amount')
        account_balance_status = data.get('account_balance_status')
        balance_amount = data.get('balance_amount')
        remarks = data.get('remarks')
        
        # 处理回款时间
        if isinstance(payment_time, str):
            try:
                payment_time = datetime.fromisoformat(payment_time)
            except ValueError:
                raise ValueError("回款时间格式无效")
        
        # 处理实回款金额
        if actual_payment_amount is not None:
            actual_payment_amount = Decimal(str(actual_payment_amount))
        
        # 处理结余金额
        if balance_amount is not None:
            balance_amount = Decimal(str(balance_amount))
        
        # 验证金额
        is_valid, error_message = cls.validate_amounts(
            receivable_amount,
            actual_payment_amount,
            balance_amount
        )
        if not is_valid:
            raise ValueError(error_message)
        
        return cls(
            cooperation_unit_id=cooperation_unit_id,
            receivable_amount=receivable_amount,
            record_date=record_date,
            recorder_id=recorder_id,
            payment_status=payment_status,
            operator_id=operator_id,
            banking_channel=banking_channel,
            payment_year_month=payment_year_month,
            payment_time=payment_time,
            actual_payment_amount=actual_payment_amount,
            account_balance_status=account_balance_status,
            balance_amount=balance_amount,
            remarks=remarks
        )
