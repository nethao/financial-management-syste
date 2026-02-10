"""
API 蓝图模块
"""
from flask import Blueprint

# 创建蓝图
auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')
payment_records_bp = Blueprint('payment_records', __name__, url_prefix='/api/payment-records')

# 导入路由
from app.api import auth_routes, payment_record_routes

__all__ = ['auth_bp', 'payment_records_bp']
