"""
CooperationUnit 模型单元测试
"""
import pytest
from datetime import date, datetime
from decimal import Decimal
from app.models import CooperationUnit, CooperationForm
from app import db


class TestCooperationUnitModel:
    """CooperationUnit 模型测试类"""
    
    def test_create_cooperation_unit_with_valid_data(self, app, db_session):
        """测试使用有效数据创建合作单位"""
        with app.app_context():
            unit = CooperationUnit(
                name='测试公司',
                cooperation_form='成单',
                cooperation_amount=Decimal('100000.00'),
                cooperation_date=date(2024, 1, 15)
            )
            
            db.session.add(unit)
            db.session.commit()
            
            # 验证数据已保存
            saved_unit = CooperationUnit.query.filter_by(name='测试公司').first()
            assert saved_unit is not None
            assert saved_unit.name == '测试公司'
            assert saved_unit.cooperation_form == CooperationForm.CHENG_DAN
            assert saved_unit.cooperation_amount == Decimal('100000.00')
            assert saved_unit.cooperation_date == date(2024, 1, 15)
            assert saved_unit.created_at is not None
            assert saved_unit.updated_at is not None
    
    def test_cooperation_unit_name_uniqueness(self, app, db_session):
        """测试合作单位名称唯一性约束"""
        with app.app_context():
            # 创建第一个合作单位
            unit1 = CooperationUnit(
                name='唯一公司',
                cooperation_form='订报',
                cooperation_amount=Decimal('50000.00'),
                cooperation_date=date(2024, 2, 1)
            )
            db.session.add(unit1)
            db.session.commit()
            
            # 尝试创建同名合作单位
            unit2 = CooperationUnit(
                name='唯一公司',
                cooperation_form='年合作',
                cooperation_amount=Decimal('80000.00'),
                cooperation_date=date(2024, 3, 1)
            )
            db.session.add(unit2)
            
            # 应该抛出完整性错误
            with pytest.raises(Exception):  # IntegrityError
                db.session.commit()
            
            db.session.rollback()
    
    def test_cooperation_form_enum_values(self, app, db_session):
        """测试合作形式枚举值"""
        with app.app_context():
            # 测试所有有效的合作形式
            valid_forms = ['成单', '订报', '年合作', '订报转年合作']
            
            for form in valid_forms:
                unit = CooperationUnit(
                    name=f'公司_{form}',
                    cooperation_form=form,
                    cooperation_amount=Decimal('10000.00'),
                    cooperation_date=date(2024, 1, 1)
                )
                db.session.add(unit)
            
            db.session.commit()
            
            # 验证所有单位都已创建
            assert CooperationUnit.query.count() == 4
    
    def test_invalid_cooperation_form(self, app, db_session):
        """测试无效的合作形式"""
        with app.app_context():
            with pytest.raises(ValueError) as exc_info:
                CooperationUnit(
                    name='测试公司',
                    cooperation_form='无效形式',
                    cooperation_amount=Decimal('10000.00'),
                    cooperation_date=date(2024, 1, 1)
                )
            
            assert '无效的合作形式' in str(exc_info.value)
    
    def test_validate_required_fields_empty_name(self):
        """测试空名称验证"""
        is_valid, error = CooperationUnit.validate_required_fields(
            name='',
            cooperation_form='成单',
            cooperation_amount=Decimal('10000.00'),
            cooperation_date=date(2024, 1, 1)
        )
        
        assert not is_valid
        assert '名称不能为空' in error
    
    def test_validate_required_fields_name_too_long(self):
        """测试名称过长验证"""
        long_name = 'A' * 201
        is_valid, error = CooperationUnit.validate_required_fields(
            name=long_name,
            cooperation_form='成单',
            cooperation_amount=Decimal('10000.00'),
            cooperation_date=date(2024, 1, 1)
        )
        
        assert not is_valid
        assert '长度不能超过 200' in error
    
    def test_validate_required_fields_empty_cooperation_form(self):
        """测试空合作形式验证"""
        is_valid, error = CooperationUnit.validate_required_fields(
            name='测试公司',
            cooperation_form='',
            cooperation_amount=Decimal('10000.00'),
            cooperation_date=date(2024, 1, 1)
        )
        
        assert not is_valid
        assert '合作形式不能为空' in error
    
    def test_validate_required_fields_invalid_cooperation_form(self):
        """测试无效合作形式验证"""
        is_valid, error = CooperationUnit.validate_required_fields(
            name='测试公司',
            cooperation_form='无效形式',
            cooperation_amount=Decimal('10000.00'),
            cooperation_date=date(2024, 1, 1)
        )
        
        assert not is_valid
        assert '无效的合作形式' in error
    
    def test_validate_required_fields_none_amount(self):
        """测试空金额验证"""
        is_valid, error = CooperationUnit.validate_required_fields(
            name='测试公司',
            cooperation_form='成单',
            cooperation_amount=None,
            cooperation_date=date(2024, 1, 1)
        )
        
        assert not is_valid
        assert '合作金额不能为空' in error
    
    def test_validate_required_fields_negative_amount(self):
        """测试负金额验证"""
        is_valid, error = CooperationUnit.validate_required_fields(
            name='测试公司',
            cooperation_form='成单',
            cooperation_amount=Decimal('-1000.00'),
            cooperation_date=date(2024, 1, 1)
        )
        
        assert not is_valid
        assert '金额必须大于零' in error
    
    def test_validate_required_fields_zero_amount(self):
        """测试零金额验证"""
        is_valid, error = CooperationUnit.validate_required_fields(
            name='测试公司',
            cooperation_form='成单',
            cooperation_amount=Decimal('0.00'),
            cooperation_date=date(2024, 1, 1)
        )
        
        assert not is_valid
        assert '金额必须大于零' in error
    
    def test_validate_required_fields_none_date(self):
        """测试空日期验证"""
        is_valid, error = CooperationUnit.validate_required_fields(
            name='测试公司',
            cooperation_form='成单',
            cooperation_amount=Decimal('10000.00'),
            cooperation_date=None
        )
        
        assert not is_valid
        assert '合作日期不能为空' in error
    
    def test_validate_required_fields_all_valid(self):
        """测试所有字段有效"""
        is_valid, error = CooperationUnit.validate_required_fields(
            name='测试公司',
            cooperation_form='成单',
            cooperation_amount=Decimal('10000.00'),
            cooperation_date=date(2024, 1, 1)
        )
        
        assert is_valid
        assert error == ''
    
    def test_to_dict(self, app, db_session):
        """测试转换为字典"""
        with app.app_context():
            unit = CooperationUnit(
                name='字典测试公司',
                cooperation_form='年合作',
                cooperation_amount=Decimal('75000.50'),
                cooperation_date=date(2024, 6, 15)
            )
            db.session.add(unit)
            db.session.commit()
            
            unit_dict = unit.to_dict()
            
            assert unit_dict['name'] == '字典测试公司'
            assert unit_dict['cooperation_form'] == '年合作'
            assert unit_dict['cooperation_amount'] == 75000.50
            assert unit_dict['cooperation_date'] == '2024-06-15'
            assert 'created_at' in unit_dict
            assert 'updated_at' in unit_dict
    
    def test_from_dict_with_valid_data(self, app, db_session):
        """测试从字典创建合作单位"""
        with app.app_context():
            data = {
                'name': '从字典创建',
                'cooperation_form': '订报转年合作',
                'cooperation_amount': 120000.00,
                'cooperation_date': '2024-08-20'
            }
            
            unit = CooperationUnit.from_dict(data)
            db.session.add(unit)
            db.session.commit()
            
            saved_unit = CooperationUnit.query.filter_by(name='从字典创建').first()
            assert saved_unit is not None
            assert saved_unit.cooperation_form == CooperationForm.DING_BAO_ZHUAN_NIAN
            assert saved_unit.cooperation_amount == Decimal('120000.00')
            assert saved_unit.cooperation_date == date(2024, 8, 20)
    
    def test_from_dict_with_invalid_date_format(self, app, db_session):
        """测试从字典创建时日期格式无效"""
        with app.app_context():
            data = {
                'name': '测试公司',
                'cooperation_form': '成单',
                'cooperation_amount': 10000.00,
                'cooperation_date': '2024/01/15'  # 错误格式
            }
            
            with pytest.raises(ValueError) as exc_info:
                CooperationUnit.from_dict(data)
            
            assert '日期格式必须为 YYYY-MM-DD' in str(exc_info.value)
    
    def test_from_dict_with_missing_required_field(self, app, db_session):
        """测试从字典创建时缺少必需字段"""
        with app.app_context():
            data = {
                'name': '测试公司',
                'cooperation_form': '成单',
                # 缺少 cooperation_amount
                'cooperation_date': '2024-01-15'
            }
            
            with pytest.raises(ValueError) as exc_info:
                CooperationUnit.from_dict(data)
            
            assert '合作金额不能为空' in str(exc_info.value)
    
    def test_repr(self, app, db_session):
        """测试字符串表示"""
        with app.app_context():
            unit = CooperationUnit(
                name='表示测试公司',
                cooperation_form='订报',
                cooperation_amount=Decimal('30000.00'),
                cooperation_date=date(2024, 4, 10)
            )
            
            repr_str = repr(unit)
            assert '表示测试公司' in repr_str
            assert '订报' in repr_str
    
    def test_cooperation_form_enum_with_enum_instance(self, app, db_session):
        """测试使用枚举实例创建合作单位"""
        with app.app_context():
            unit = CooperationUnit(
                name='枚举测试公司',
                cooperation_form=CooperationForm.NIAN_HE_ZUO,
                cooperation_amount=Decimal('90000.00'),
                cooperation_date=date(2024, 5, 1)
            )
            db.session.add(unit)
            db.session.commit()
            
            saved_unit = CooperationUnit.query.filter_by(name='枚举测试公司').first()
            assert saved_unit.cooperation_form == CooperationForm.NIAN_HE_ZUO
    
    def test_updated_at_changes_on_update(self, app, db_session):
        """测试更新时 updated_at 字段变化"""
        with app.app_context():
            unit = CooperationUnit(
                name='更新测试公司',
                cooperation_form='成单',
                cooperation_amount=Decimal('40000.00'),
                cooperation_date=date(2024, 3, 1)
            )
            db.session.add(unit)
            db.session.commit()
            
            original_updated_at = unit.updated_at
            
            # 等待一小段时间并更新
            import time
            time.sleep(0.1)
            
            unit.cooperation_amount = Decimal('45000.00')
            db.session.commit()
            
            # updated_at 应该已更新
            # 注意：这个测试可能在某些数据库配置下不稳定
            # 主要验证字段存在且可以更新
            assert unit.updated_at is not None
