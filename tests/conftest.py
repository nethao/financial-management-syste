"""
pytest 配置文件
定义测试夹具和配置
"""
import pytest
from datetime import date, timedelta
from decimal import Decimal
from app import create_app, db
from app.models import User, UserRole, CooperationUnit, Operator
from app.services.auth_service import AuthService, TokenBlacklist


@pytest.fixture(scope='session')
def app():
    """创建测试应用实例"""
    app = create_app('testing')
    return app


@pytest.fixture(scope='function')
def client(app):
    """创建测试客户端"""
    return app.test_client()


@pytest.fixture(scope='function')
def db_session(app):
    """创建数据库会话"""
    with app.app_context():
        # 创建所有表
        db.create_all()
        
        yield db.session
        
        # 清理
        db.session.remove()
        db.drop_all()
        
        # 清空令牌黑名单
        TokenBlacklist.clear()


@pytest.fixture(scope='function')
def runner(app):
    """创建 CLI 测试运行器"""
    return app.test_cli_runner()


@pytest.fixture
def auth_service(app):
    """创建身份验证服务实例"""
    with app.app_context():
        return AuthService(
            secret_key=app.config['JWT_SECRET_KEY'],
            token_expires_delta=app.config['JWT_ACCESS_TOKEN_EXPIRES']
        )


@pytest.fixture
def sample_user(db_session):
    """创建示例用户"""
    user = User(
        username='testuser',
        role=UserRole.OPERATOR,
        name='测试用户'
    )
    user.set_password('Test@1234')
    db_session.add(user)
    db_session.commit()
    return user


@pytest.fixture
def sample_cooperation_unit(db_session):
    """创建示例合作单位"""
    unit = CooperationUnit(
        name='测试合作单位',
        cooperation_form='成单',
        cooperation_amount=Decimal('50000.00'),
        cooperation_date=date(2025, 1, 1)
    )
    db_session.add(unit)
    db_session.commit()
    return unit


@pytest.fixture
def sample_operator(db_session):
    """创建示例经办人"""
    operator = Operator(
        name='测试经办人',
        contact_info='test@example.com'
    )
    db_session.add(operator)
    db_session.commit()
    return operator
