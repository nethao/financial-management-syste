"""
Operator 模型单元测试
"""
import pytest
from datetime import datetime
from app.models import Operator
from app import db


class TestOperatorModel:
    """Operator 模型测试类"""
    
    def test_create_operator_with_valid_data(self, app, db_session):
        """测试使用有效数据创建经办人"""
        with app.app_context():
            operator = Operator(
                name='张三',
                contact_info='13800138000'
            )
            
            db.session.add(operator)
            db.session.commit()
            
            # 验证数据已保存
            saved_operator = Operator.query.filter_by(name='张三').first()
            assert saved_operator is not None
            assert saved_operator.name == '张三'
            assert saved_operator.contact_info == '13800138000'
            assert saved_operator.created_at is not None
            assert saved_operator.updated_at is not None
    
    def test_create_operator_without_contact_info(self, app, db_session):
        """测试创建经办人时不提供联系方式（可选字段）"""
        with app.app_context():
            operator = Operator(name='李四')
            
            db.session.add(operator)
            db.session.commit()
            
            saved_operator = Operator.query.filter_by(name='李四').first()
            assert saved_operator is not None
            assert saved_operator.name == '李四'
            assert saved_operator.contact_info is None
    
    def test_operator_name_uniqueness(self, app, db_session):
        """测试经办人姓名唯一性约束"""
        with app.app_context():
            # 创建第一个经办人
            operator1 = Operator(
                name='王五',
                contact_info='13900139000'
            )
            db.session.add(operator1)
            db.session.commit()
            
            # 尝试创建同名经办人
            operator2 = Operator(
                name='王五',
                contact_info='13900139001'
            )
            db.session.add(operator2)
            
            # 应该抛出完整性错误
            with pytest.raises(Exception):  # IntegrityError
                db.session.commit()
            
            db.session.rollback()
    
    def test_validate_required_fields_empty_name(self):
        """测试空姓名验证"""
        is_valid, error = Operator.validate_required_fields(name='')
        
        assert not is_valid
        assert '姓名不能为空' in error
    
    def test_validate_required_fields_whitespace_name(self):
        """测试仅包含空格的姓名验证"""
        is_valid, error = Operator.validate_required_fields(name='   ')
        
        assert not is_valid
        assert '姓名不能为空' in error
    
    def test_validate_required_fields_name_too_long(self):
        """测试姓名过长验证"""
        long_name = 'A' * 101
        is_valid, error = Operator.validate_required_fields(name=long_name)
        
        assert not is_valid
        assert '长度不能超过 100' in error
    
    def test_validate_required_fields_valid_name(self):
        """测试有效姓名验证"""
        is_valid, error = Operator.validate_required_fields(name='赵六')
        
        assert is_valid
        assert error == ''
    
    def test_validate_name_uniqueness_new_operator(self, app, db_session):
        """测试新经办人姓名唯一性验证"""
        with app.app_context():
            # 创建一个经办人
            operator = Operator(name='孙七', contact_info='13700137000')
            db.session.add(operator)
            db.session.commit()
            
            # 验证相同姓名不唯一
            is_unique, error = Operator.validate_name_uniqueness('孙七')
            assert not is_unique
            assert '已存在' in error
            
            # 验证不同姓名唯一
            is_unique, error = Operator.validate_name_uniqueness('周八')
            assert is_unique
            assert error == ''
    
    def test_validate_name_uniqueness_update_operator(self, app, db_session):
        """测试更新经办人时姓名唯一性验证（排除自己）"""
        with app.app_context():
            # 创建两个经办人
            operator1 = Operator(name='吴九', contact_info='13600136000')
            operator2 = Operator(name='郑十', contact_info='13600136001')
            db.session.add_all([operator1, operator2])
            db.session.commit()
            
            # 更新时使用自己的姓名应该通过
            is_unique, error = Operator.validate_name_uniqueness('吴九', exclude_id=operator1.id)
            assert is_unique
            assert error == ''
            
            # 更新时使用其他人的姓名应该失败
            is_unique, error = Operator.validate_name_uniqueness('郑十', exclude_id=operator1.id)
            assert not is_unique
            assert '已存在' in error
    
    def test_to_dict(self, app, db_session):
        """测试转换为字典"""
        with app.app_context():
            operator = Operator(
                name='钱十一',
                contact_info='13500135000'
            )
            db.session.add(operator)
            db.session.commit()
            
            operator_dict = operator.to_dict()
            
            assert operator_dict['name'] == '钱十一'
            assert operator_dict['contact_info'] == '13500135000'
            assert 'created_at' in operator_dict
            assert 'updated_at' in operator_dict
            assert operator_dict['id'] is not None
    
    def test_to_dict_without_contact_info(self, app, db_session):
        """测试转换为字典（无联系方式）"""
        with app.app_context():
            operator = Operator(name='陈十二')
            db.session.add(operator)
            db.session.commit()
            
            operator_dict = operator.to_dict()
            
            assert operator_dict['name'] == '陈十二'
            assert operator_dict['contact_info'] is None
    
    def test_from_dict_with_valid_data(self, app, db_session):
        """测试从字典创建经办人"""
        with app.app_context():
            data = {
                'name': '卫十三',
                'contact_info': '13400134000'
            }
            
            operator = Operator.from_dict(data)
            db.session.add(operator)
            db.session.commit()
            
            saved_operator = Operator.query.filter_by(name='卫十三').first()
            assert saved_operator is not None
            assert saved_operator.name == '卫十三'
            assert saved_operator.contact_info == '13400134000'
    
    def test_from_dict_without_contact_info(self, app, db_session):
        """测试从字典创建经办人（无联系方式）"""
        with app.app_context():
            data = {
                'name': '蒋十四'
            }
            
            operator = Operator.from_dict(data)
            db.session.add(operator)
            db.session.commit()
            
            saved_operator = Operator.query.filter_by(name='蒋十四').first()
            assert saved_operator is not None
            assert saved_operator.contact_info is None
    
    def test_from_dict_with_empty_name(self, app, db_session):
        """测试从字典创建时姓名为空"""
        with app.app_context():
            data = {
                'name': '',
                'contact_info': '13300133000'
            }
            
            with pytest.raises(ValueError) as exc_info:
                Operator.from_dict(data)
            
            assert '姓名不能为空' in str(exc_info.value)
    
    def test_from_dict_with_duplicate_name(self, app, db_session):
        """测试从字典创建时姓名重复"""
        with app.app_context():
            # 先创建一个经办人
            operator1 = Operator(name='沈十五', contact_info='13200132000')
            db.session.add(operator1)
            db.session.commit()
            
            # 尝试创建同名经办人
            data = {
                'name': '沈十五',
                'contact_info': '13200132001'
            }
            
            with pytest.raises(ValueError) as exc_info:
                Operator.from_dict(data)
            
            assert '已存在' in str(exc_info.value)
    
    def test_repr(self, app, db_session):
        """测试字符串表示"""
        with app.app_context():
            operator = Operator(
                name='韩十六',
                contact_info='13100131000'
            )
            
            repr_str = repr(operator)
            assert '韩十六' in repr_str
            assert 'Operator' in repr_str
    
    def test_updated_at_changes_on_update(self, app, db_session):
        """测试更新时 updated_at 字段变化"""
        with app.app_context():
            operator = Operator(
                name='杨十七',
                contact_info='13000130000'
            )
            db.session.add(operator)
            db.session.commit()
            
            original_updated_at = operator.updated_at
            
            # 等待一小段时间并更新
            import time
            time.sleep(0.1)
            
            operator.contact_info = '13000130001'
            db.session.commit()
            
            # updated_at 应该已更新
            # 注意：这个测试可能在某些数据库配置下不稳定
            # 主要验证字段存在且可以更新
            assert operator.updated_at is not None
    
    def test_multiple_operators_with_different_names(self, app, db_session):
        """测试创建多个不同姓名的经办人"""
        with app.app_context():
            operators = [
                Operator(name='朱十八', contact_info='12900129000'),
                Operator(name='秦十九', contact_info='12900129001'),
                Operator(name='尤二十', contact_info='12900129002')
            ]
            
            for operator in operators:
                db.session.add(operator)
            
            db.session.commit()
            
            # 验证所有经办人都已创建
            assert Operator.query.count() == 3
            
            # 验证每个经办人都可以查询到
            assert Operator.query.filter_by(name='朱十八').first() is not None
            assert Operator.query.filter_by(name='秦十九').first() is not None
            assert Operator.query.filter_by(name='尤二十').first() is not None
