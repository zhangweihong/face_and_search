"""
MySQL 数据库初始化脚本
用于创建数据库和新用户。请根据实际情况修改配置。
"""

import pymysql

ROOT_HOST = os.environ.get('ROOT_DB_HOST') or 'localhost'
ROOT_PORT = int(os.environ.get('ROOT_DB_PORT') or 3307)
ROOT_USER = os.environ.get('ROOT_DB_USER') or 'root'
ROOT_PASSWORD = os.environ.get('ROOT_DB_PASSWORD') or ''

NEW_USER = os.environ.get('DB_USER') or 'face_user'
NEW_PASSWORD = os.environ.get('DB_PASSWORD') or ''
DATABASE_NAME = os.environ.get('DB_NAME') or 'face_system'

print("=" * 60)
print("MySQL 数据库初始化脚本")
print("=" * 60)

if not ROOT_PASSWORD:
    print("\n⚠️  警告: 未设置 root 密码 (ROOT_DB_PASSWORD)")
    print("请通过环境变量设置 root 密码后重试")
    exit(1)

try:
    print("\n【步骤 1】连接 MySQL (root 用户)")
    print("-" * 60)
    conn = pymysql.connect(
        host=ROOT_HOST,
        port=ROOT_PORT,
        user=ROOT_USER,
        password=ROOT_PASSWORD,
        charset='utf8mb4'
    )
    print(f"✅ 成功连接到 MySQL {ROOT_HOST}:{ROOT_PORT}")
    
    cursor = conn.cursor()
    
    print("\n【步骤 2】创建数据库")
    print("-" * 60)
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DATABASE_NAME} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
    print(f"✅ 数据库 '{DATABASE_NAME}' 创建成功或已存在")
    
    if NEW_USER and NEW_PASSWORD:
        print("\n【步骤 3】创建新用户并授权")
        print("-" * 60)
        cursor.execute(f"CREATE USER IF NOT EXISTS '{NEW_USER}'@'%' IDENTIFIED BY '{NEW_PASSWORD}'")
        cursor.execute(f"GRANT ALL PRIVILEGES ON {DATABASE_NAME}.* TO '{NEW_USER}'@'%'")
        cursor.execute("FLUSH PRIVILEGES")
        print(f"✅ 用户 '{NEW_USER}' 创建成功并已授权")
        
        print("\n【步骤 4】测试新用户连接")
        print("-" * 60)
        test_conn = pymysql.connect(
            host=ROOT_HOST,
            port=ROOT_PORT,
            user=NEW_USER,
            password=NEW_PASSWORD,
            database=DATABASE_NAME,
            charset='utf8mb4'
        )
        test_conn.close()
        print(f"✅ 新用户 '{NEW_USER}' 连接测试成功")
    else:
        print("\n⚠️  未设置新用户信息，跳过用户创建")
    
    conn.close()
    
    print("\n" + "=" * 60)
    print("✅ MySQL 初始化完成！")
    print("=" * 60)
    print(f"\n数据库信息:")
    print(f"  - 数据库名: {DATABASE_NAME}")
    if NEW_USER:
        print(f"  - 用户名: {NEW_USER}")
        print(f"  - 密码: (已设置)")
    print(f"  - 地址: {ROOT_HOST}:{ROOT_PORT}")
    print("\n请在运行服务前设置以下环境变量:")
    print(f"  export DB_USER={NEW_USER}")
    print(f"  export DB_PASSWORD=<your_password>")
    
except pymysql.Error as e:
    print(f"\n❌ 错误: {e}")
    exit(1)
