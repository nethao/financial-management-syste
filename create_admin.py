#!/usr/bin/env python3
"""
创建管理员用户脚本
"""
from app import create_app, db
from app.models.user import User

app = create_app()
with app.app_context():
    admin = User.query.filter_by(username="admin").first()
    if not admin:
        admin = User(
            username="admin",
            name="System Administrator",
            role="admin"
        )
        admin.set_password("Admin@123456")
        db.session.add(admin)
        db.session.commit()
        print("✓ Admin user created successfully")
        print("  Username: admin")
        print("  Password: Admin@123456")
    else:
        print("✓ Admin user already exists")
