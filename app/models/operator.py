"""
Operator 模型
管理经办人信息
"""
from datetime import datetime
from app import db


class Operator(db.Model):
    """
    经办人模型
    
    存储经办人的基本信息和联系方式
    """
    __tablename__ = 'operators'
    
    # 主键
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    
    # 经办人信息
    name = db.Column(db.String(100), unique=True, nullable=False, index=True)
    contact_info = db.Column(db.String(200), nullable=True)
    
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
    #     backref='operator',
    #     lazy='dynamic'
    # )
    
    def __repr__(self):
        return f'<Operator {self.name}>'
    
    def __init__(self, name: str, contact_info: str = None, **kwargs):
        """
        初始化经办人
        
        Args:
            name: 经办人姓名
            contact_info: 联系方式（可选）
            **kwargs: 其他参数
        """
        super().__init__(**kwargs)
        self.name = name
        self.contact_info = contact_info
    
    @staticmethod
    def validate_required_fields(name: str) -> tuple[bool, str]:
        """
        验证必需字段
        
        Args:
            name: 经办人姓名
            
        Returns:
            (is_valid, error_message): 验证结果和错误消息
        """
        if not name or not name.strip():
            return False, "经办人姓名不能为空"
        
        if len(name) > 100:
            return False, "经办人姓名长度不能超过 100 个字符"
        
        return True, ""
    
    @staticmethod
    def validate_name_uniqueness(name: str, exclude_id: int = None) -> tuple[bool, str]:
        """
        验证经办人姓名唯一性
        
        Args:
            name: 经办人姓名
            exclude_id: 排除的经办人 ID（用于更新时）
            
        Returns:
            (is_valid, error_message): 验证结果和错误消息
        """
        query = Operator.query.filter_by(name=name)
        
        # 如果是更新操作，排除当前记录
        if exclude_id is not None:
            query = query.filter(Operator.id != exclude_id)
        
        existing = query.first()
        
        if existing:
            return False, f"经办人姓名 '{name}' 已存在"
        
        return True, ""
    
    def to_dict(self) -> dict:
        """
        将经办人对象转换为字典
        
        Returns:
            dict: 经办人信息字典
        """
        return {
            'id': self.id,
            'name': self.name,
            'contact_info': self.contact_info,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Operator':
        """
        从字典创建经办人对象
        
        Args:
            data: 包含经办人信息的字典
            
        Returns:
            Operator: 经办人实例
            
        Raises:
            ValueError: 如果数据验证失败
        """
        name = data.get('name')
        contact_info = data.get('contact_info')
        
        # 验证必需字段
        is_valid, error_message = cls.validate_required_fields(name)
        if not is_valid:
            raise ValueError(error_message)
        
        # 验证姓名唯一性
        is_unique, error_message = cls.validate_name_uniqueness(name)
        if not is_unique:
            raise ValueError(error_message)
        
        return cls(
            name=name,
            contact_info=contact_info
        )
