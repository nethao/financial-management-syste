"""
API 蓝图模块
"""
from flask import Blueprint

# 创建蓝图
auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')
payment_records_bp = Blueprint('payment_records', __name__, url_prefix='/api/payment-records')
users_bp = Blueprint('users', __name__, url_prefix='/api/users')
operators_bp = Blueprint('operators', __name__, url_prefix='/api/operators')
cooperation_units_bp = Blueprint('cooperation_units', __name__, url_prefix='/api/cooperation-units')

__all__ = ['auth_bp', 'payment_records_bp', 'users_bp', 'operators_bp', 'cooperation_units_bp']
