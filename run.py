"""
应用程序入口文件
启动 Flask 开发服务器
"""
from flask import render_template, redirect, url_for, session
from app import create_app

# 创建应用实例
app = create_app()


# 前端路由
@app.route('/')
def index():
    """首页 - 重定向到登录或仪表板"""
    if 'token' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login_page'))


@app.route('/login')
def login_page():
    """登录页面"""
    return render_template('login.html')


@app.route('/dashboard')
def dashboard():
    """仪表板页面"""
    # 检查是否已登录
    if 'token' not in session:
        return redirect(url_for('login_page'))
    return render_template('dashboard.html')


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
