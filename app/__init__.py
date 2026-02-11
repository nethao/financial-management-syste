"""
应用程序初始化模块
创建和配置 Flask 应用实例
"""
import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS
from config import get_config

# 初始化扩展
db = SQLAlchemy()
migrate = Migrate()


def create_app(config_name=None):
    """
    应用工厂函数
    
    Args:
        config_name: 配置名称 ('development', 'testing', 'production')
        
    Returns:
        Flask 应用实例
    """
    # 获取项目根目录
    basedir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
    
    # 创建 Flask 应用，指定模板和静态文件路径
    app = Flask(__name__,
                template_folder=os.path.join(basedir, 'templates'),
                static_folder=os.path.join(basedir, 'static'))
    
    # 加载配置
    config = get_config(config_name)
    app.config.from_object(config)
    
    # 初始化扩展
    db.init_app(app)
    migrate.init_app(app, db)
    CORS(app)
    
    # 注册蓝图
    from app.api import auth_bp, payment_records_bp, users_bp, operators_bp, cooperation_units_bp
    # 导入路由以注册到蓝图（必须在导入蓝图之后）
    from app.api import auth_routes, payment_record_routes, user_routes, operator_routes, cooperation_unit_routes
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(payment_records_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(operators_bp)
    app.register_blueprint(cooperation_units_bp)
    
    # 注册错误处理器（稍后实现）
    # register_error_handlers(app)
    
    return app
