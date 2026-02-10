# GitHub 仓库设置指南

## 步骤 1: 在 GitHub 上创建新仓库

1. 访问 https://github.com/new
2. 填写仓库信息：
   - **Repository name**: `financial-management-system`
   - **Description**: `财务管理系统 - 基于 Flask + MySQL 的回款记录管理系统`
   - **Visibility**: 选择 Public 或 Private
   - **不要**勾选 "Initialize this repository with a README"（我们已经有了）
   - **不要**添加 .gitignore 或 license（我们已经有了）

3. 点击 "Create repository"

## 步骤 2: 连接本地仓库到 GitHub

在项目目录下运行以下命令（替换 `your-username` 为你的 GitHub 用户名）：

```bash
# 添加远程仓库
git remote add origin https://github.com/your-username/financial-management-system.git

# 推送代码到 GitHub
git branch -M main
git push -u origin main
```

## 步骤 3: 验证上传

访问你的 GitHub 仓库页面，确认所有文件已成功上传。

## 可选：添加仓库徽章

在 README.md 顶部添加徽章，让项目看起来更专业：

```markdown
# 财务管理系统

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/flask-2.3.0-green.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Tests](https://img.shields.io/badge/tests-117%20passed-brightgreen.svg)
![Coverage](https://img.shields.io/badge/coverage-77%25-yellowgreen.svg)
```

## 可选：设置 GitHub Actions（CI/CD）

创建 `.github/workflows/tests.yml` 文件以自动运行测试：

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    services:
      mysql:
        image: mysql:5.7
        env:
          MYSQL_ROOT_PASSWORD: test_password
          MYSQL_DATABASE: financial_management_test
        ports:
          - 3306:3306
        options: --health-cmd="mysqladmin ping" --health-interval=10s --health-timeout=5s --health-retries=3
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.8'
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
    
    - name: Run tests
      run: |
        pytest --cov=app --cov-report=xml
      env:
        DB_HOST: 127.0.0.1
        DB_PORT: 3306
        DB_USER: root
        DB_PASSWORD: test_password
        DB_NAME: financial_management_test
    
    - name: Upload coverage
      uses: codecov/codecov-action@v2
      with:
        file: ./coverage.xml
```

## 可选：添加 LICENSE 文件

创建 `LICENSE` 文件（MIT License 示例）：

```
MIT License

Copyright (c) 2026 [Your Name]

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## 推荐的仓库设置

在 GitHub 仓库的 Settings 中：

1. **About** 部分：
   - 添加描述：`财务管理系统 - 基于 Flask + MySQL 的回款记录管理系统`
   - 添加标签：`flask`, `mysql`, `python`, `financial-management`, `jwt-authentication`
   - 添加网站（如果有部署）

2. **Features**：
   - ✅ Issues
   - ✅ Projects（如果需要项目管理）
   - ✅ Wiki（如果需要详细文档）

3. **Branches**：
   - 设置 `main` 为默认分支
   - 可选：添加分支保护规则

## 完成！

你的项目现在已经在 GitHub 上了！🎉

仓库地址：`https://github.com/your-username/financial-management-system`
