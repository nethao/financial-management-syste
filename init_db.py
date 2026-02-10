"""
数据库初始化脚本
创建数据库表和初始数据
"""
import sys
import pymysql
from app import create_app, db
from config import get_config


def create_database():
    """创建数据库（如果不存在）"""
    config = get_config()
    
    try:
        # 连接到 MySQL 服务器（不指定数据库）
        connection = pymysql.connect(
            host=config.DB_HOST,
            port=config.DB_PORT,
            user=config.DB_USER,
            password=config.DB_PASSWORD,
            charset='utf8mb4'
        )
        
        with connection.cursor() as cursor:
            # 创建数据库
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS {config.DB_NAME} "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
            print(f"✓ 数据库 '{config.DB_NAME}' 已创建或已存在")
        
        connection.commit()
        connection.close()
        return True
        
    except pymysql.Error as e:
        print(f"✗ 创建数据库失败: {e}")
        return False


def create_tables(app):
    """创建数据库表"""
    with app.app_context():
        try:
            # 导入所有模型（确保它们被注册）
            from app.models.user import User
            from app.models.cooperation_unit import CooperationUnit
            from app.models.operator import Operator
            from app.models.payment_record import PaymentRecord
            
            # 创建所有表
            db.create_all()
            print("✓ 数据库表已创建")
            return True
            
        except Exception as e:
            print(f"✗ 创建数据库表失败: {e}")
            return False


def create_initial_data(app):
    """创建初始数据"""
    with app.app_context():
        try:
            # 导入模型
            from app.models.user import User
            
            # 检查是否已有管理员用户
            admin = User.query.filter_by(username='admin').first()
            if not admin:
                admin = User(
                    username='admin',
                    name='系统管理员',
                    role='admin'
                )
                admin.set_password('admin123')
                db.session.add(admin)
                db.session.commit()
                print("✓ 初始管理员用户已创建 (用户名: admin, 密码: admin123)")
            else:
                print("✓ 管理员用户已存在")
            
            return True
            
        except Exception as e:
            print(f"✗ 创建初始数据失败: {e}")
            db.session.rollback()
            return False


def main():
    """主函数"""
    print("=" * 60)
    print("财务管理系统 - 数据库初始化")
    print("=" * 60)
    print()
    
    # 步骤 1: 创建数据库
    print("步骤 1: 创建数据库...")
    if not create_database():
        print("\n初始化失败！")
        sys.exit(1)
    print()
    
    # 步骤 2: 创建应用实例
    print("步骤 2: 创建应用实例...")
    app = create_app()
    print("✓ 应用实例已创建")
    print()
    
    # 步骤 3: 创建数据库表
    print("步骤 3: 创建数据库表...")
    if not create_tables(app):
        print("\n初始化失败！")
        sys.exit(1)
    print()
    
    # 步骤 4: 创建初始数据
    print("步骤 4: 创建初始数据...")
    if not create_initial_data(app):
        print("\n初始化失败！")
        sys.exit(1)
    print()
    
    print("=" * 60)
    print("✓ 数据库初始化完成！")
    print("=" * 60)


if __name__ == '__main__':
    main()
