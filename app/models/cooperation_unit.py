"""
CooperationUnit 模型
管理合作单位信息
"""
from datetime import datetime, date
from enum import Enum
from decimal import Decimal
from app import db


class CooperationForm(str, Enum):
    """合作形式枚举"""
    CHENG_DAN = '成单'  # 成单
    DING_BAO = '订报'  # 订报
    NIAN_HE_ZUO = '年合作'  # 年合作
    DING_BAO_ZHUAN_NIAN = '订报转年合作'  # 订报转年合作


class CooperationUnit(db.Model):
    """
    合作单位模型
    
    存储合作单位的基本信息和合作详情
    """
    __tablename__ = 'cooperation_units'
    
    # 主键
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    
    # 合作单位信息
    name = db.Column(db.String(200), unique=True, nullable=False, index=True)
    cooperation_form = db.Column(db.Enum(CooperationForm), nullable=False)
    cooperation_amount = db.Column(db.Numeric(15, 2), nullable=False)
    cooperation_date = db.Column(db.Date, nullable=False, index=True)
    
    # 时间戳
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )
    
    # 关系 - 将在 PaymentRecord 模型实现后添加
    # payment_records = db.relationship(
    #     'PaymentRecord',
    #     backref='cooperation_unit',
    #     lazy='dynamic',
    #     cascade='all, delete-orphan'
    # )
    
    def __repr__(self):
        return f'<CooperationUnit {self.name} ({self.cooperation_form.value})>'
    
    def __init__(self, name: str, cooperation_form: str, cooperation_amount: Decimal, 
                 cooperation_date: date, **kwargs):
        """
        初始化合作单位
        
        Args:
            name: 合作单位名称
            cooperation_form: 合作形式
            cooperation_amount: 合作金额
            cooperation_date: 合作日期
            **kwargs: 其他参数
        """
        super().__init__(**kwargs)
        self.name = name
        
        # 处理合作形式枚举
        if isinstance(cooperation_form, CooperationForm):
            self.cooperation_form = cooperation_form
        elif isinstance(cooperation_form, str):
            # 尝试从字符串值创建枚举
            try:
                self.cooperation_form = CooperationForm(cooperation_form)
            except ValueError:
                raise ValueError(
                    f"无效的合作形式: {cooperation_form}. "
                    f"必须是以下之一: {', '.join([f.value for f in CooperationForm])}"
                )
        else:
            raise TypeError("cooperation_form 必须是字符串或 CooperationForm 枚举")
        
        self.cooperation_amount = cooperation_amount
        self.cooperation_date = cooperation_date
    
    @staticmethod
    def validate_required_fields(name: str, cooperation_form: str, 
                                 cooperation_amount: Decimal, cooperation_date: date) -> tuple[bool, str]:
        """
        验证必需字段
        
        Args:
            name: 合作单位名称
            cooperation_form: 合作形式
            cooperation_amount: 合作金额
            cooperation_date: 合作日期
            
        Returns:
            (is_valid, error_message): 验证结果和错误消息
        """
        if not name or not name.strip():
            return False, "合作单位名称不能为空"
        
        if len(name) > 200:
            return False, "合作单位名称长度不能超过 200 个字符"
        
        if not cooperation_form:
            return False, "合作形式不能为空"
        
        # 验证合作形式是否有效
        valid_forms = [f.value for f in CooperationForm]
        if cooperation_form not in valid_forms:
            return False, f"无效的合作形式: {cooperation_form}. 必须是以下之一: {', '.join(valid_forms)}"
        
        if cooperation_amount is None:
            return False, "合作金额不能为空"
        
        if cooperation_amount <= 0:
            return False, "合作金额必须大于零"
        
        if cooperation_date is None:
            return False, "合作日期不能为空"
        
        if not isinstance(cooperation_date, date):
            return False, "合作日期必须是有效的日期对象"
        
        return True, ""
    
    def to_dict(self) -> dict:
        """
        将合作单位对象转换为字典
        
        Returns:
            dict: 合作单位信息字典
        """
        return {
            'id': self.id,
            'name': self.name,
            'cooperation_form': self.cooperation_form.value,
            'cooperation_amount': float(self.cooperation_amount) if self.cooperation_amount else None,
            'cooperation_date': self.cooperation_date.isoformat() if self.cooperation_date else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'CooperationUnit':
        """
        从字典创建合作单位对象
        
        Args:
            data: 包含合作单位信息的字典
            
        Returns:
            CooperationUnit: 合作单位实例
            
        Raises:
            ValueError: 如果数据验证失败
        """
        name = data.get('name')
        cooperation_form = data.get('cooperation_form')
        cooperation_amount = data.get('cooperation_amount')
        cooperation_date = data.get('cooperation_date')
        
        # 处理日期字符串
        if isinstance(cooperation_date, str):
            from datetime import datetime
            try:
                cooperation_date = datetime.strptime(cooperation_date, '%Y-%m-%d').date()
            except ValueError:
                raise ValueError("合作日期格式必须为 YYYY-MM-DD")
        
        # 处理金额
        if cooperation_amount is not None:
            cooperation_amount = Decimal(str(cooperation_amount))
        
        # 验证必需字段
        is_valid, error_message = cls.validate_required_fields(
            name, cooperation_form, cooperation_amount, cooperation_date
        )
        if not is_valid:
            raise ValueError(error_message)
        
        return cls(
            name=name,
            cooperation_form=cooperation_form,
            cooperation_amount=cooperation_amount,
            cooperation_date=cooperation_date
        )
