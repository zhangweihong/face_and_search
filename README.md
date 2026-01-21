# 人脸识别与检索系统

基于 Flask + Qdrant + MySQL 的人脸识别与检索 API 系统，支持批量图片入库和人脸检索功能。

## 功能特性

- **批量图片入库**：支持批量上传图片，自动检测人脸并提取特征向量存储到向量数据库
- **人脸检索**：上传人脸图片，在已有图库中快速检索相似人脸
- **可配置阈值**：入库置信度阈值和检索相似度阈值均可通过环境变量配置
- **多数据库支持**：支持 MySQL 和 SQLite 两种关系型数据库

## 技术栈

- **Web 框架**：Flask 3.0
- **人脸识别**：face_recognition（128维特征向量）
- **向量数据库**：Qdrant（Cosine 相似度）
- **关系型数据库**：MySQL 8 / SQLite
- **图像处理**：OpenCV、NumPy

## 项目结构

```
face_and_search/
├── app/
│   ├── __init__.py           # Flask 应用工厂
│   ├── models.py             # 数据模型（SQLAlchemy）
│   ├── routes.py             # API 路由
│   └── services/
│       ├── __init__.py
│       └── face_service.py   # 人脸识别服务
├── config.py                  # 配置文件
├── run.py                     # 启动入口
├── init_mysql.py              # MySQL 初始化脚本
├── requirements.txt           # Python 依赖
├── static/
│   └── uploads/              # 上传文件存储目录
└── README.md                  # 项目文档
```

## 快速开始

### 环境要求

- Python 3.11+
- MySQL 8.0+（可选，默认使用 SQLite）
- Qdrant 向量数据库

### 安装依赖

```bash
pip install -r requirements.txt
```

### 环境变量配置

在运行项目前，请设置必要的环境变量：

```bash
# 数据库配置
export DB_DRIVER="mysql"              # 数据库类型: mysql 或 sqlite
export DB_HOST="localhost"            # MySQL 主机地址
export DB_PORT=3307                   # MySQL 端口
export DB_USER="your_db_user"         # 数据库用户名
export DB_PASSWORD="your_secure_password"  # 数据库密码
export DB_NAME="face_system"          # 数据库名称

# Qdrant 配置
export QDRANT_URL="http://192.168.4.5:6333"  # Qdrant 服务地址

# 安全配置（生产环境请修改）
export SECRET_KEY="your-secret-key-here"     # Flask 密钥
```

Windows (PowerShell)：
```powershell
$env:DB_DRIVER = "mysql"
$env:DB_HOST = "localhost"
$env:DB_PORT = 3307
$env:DB_USER = "your_db_user"
$env:DB_PASSWORD = "your_secure_password"
$env:DB_NAME = "face_system"
$env:QDRANT_URL = "http://192.168.4.5:6333"
$env:SECRET_KEY = "your-secret-key-here"
```

### MySQL 数据库初始化（可选）

如果使用 MySQL 数据库，需要先运行初始化脚本创建数据库和新用户：

```bash
# 设置 root 账号信息
export ROOT_DB_HOST="localhost"
export ROOT_DB_PORT=3307
export ROOT_DB_USER="root"
export ROOT_DB_PASSWORD="your_root_password"

# 运行初始化脚本
python init_mysql.py
```

### 启动服务

```bash
python run.py
```

服务默认运行在 `http://127.0.0.1:5001`

## API 文档

### 1. 批量上传图片

批量上传图片到系统，自动检测人脸并存储特征向量。

**接口地址**：`POST /upload_batch`

**请求参数**：
- `images`：文件列表，支持多个图片文件

**请求示例**：
```bash
curl -X POST -F "images=@photo1.jpg" -F "images=@photo2.jpg" http://127.0.0.1:5001/upload_batch
```

**响应示例**：
```json
{
  "message": "Upload completed",
  "uploaded_images": 2,
  "stored_faces": 5
}
```

### 2. 人脸检索

上传人脸图片，在已有图库中检索相似人脸。

**接口地址**：`POST /search_face`

**请求参数**：
- `image`：人脸图片文件

**请求示例**：
```bash
curl -X POST -F "image=@selfie.jpg" http://127.0.0.1:5001/search_face
```

**响应示例**：
```json
{
  "message": "Search completed",
  "results": [
    {
      "id": 1,
      "filename": "abc123_original.jpg",
      "filepath": "static/uploads/abc123_original.jpg",
      "url": "/static/uploads/abc123_original.jpg"
    }
  ]
}
```

### 3. 获取配置

查看当前系统配置。

**接口地址**：`GET /config`

**响应示例**：
```json
{
  "database": {
    "driver": "mysql"
  },
  "qdrant_url": "http://192.168.4.5:6333",
  "qdrant_collection": "face_collection",
  "confidence_threshold": 0.8,
  "search_threshold": 0.6,
  "vector_size": 128
}
```

### 4. 健康检查

检查服务是否正常运行。

**接口地址**：`GET /health`

**响应示例**：
```json
{
  "status": "ok"
}
```

## 配置说明

所有配置项均可通过环境变量设置。

### 数据库配置

| 环境变量 | 默认值 | 说明 |
|---------|--------|------|
| `DB_DRIVER` | `mysql` | 数据库驱动，可选 `mysql` 或 `sqlite` |
| `DB_HOST` | `localhost` | MySQL 主机地址 |
| `DB_PORT` | `3307` | MySQL 端口 |
| `DB_USER` | - | 数据库用户名（必填） |
| `DB_PASSWORD` | - | 数据库密码（必填） |
| `DB_NAME` | `face_system` | 数据库名称 |

### Qdrant 配置

| 环境变量 | 默认值 | 说明 |
|---------|--------|------|
| `QDRANT_URL` | `http://192.168.4.5:6333` | Qdrant 服务地址 |
| `QDRANT_COLLECTION` | `face_collection` | 向量集合名称 |

### 阈值配置

| 环境变量 | 默认值 | 说明 |
|---------|--------|------|
| `FACE_CONFIDENCE_THRESHOLD` | `0.8` | 入库置信度阈值（>=0.8的人脸才入库） |
| `FACE_SEARCH_THRESHOLD` | `0.6` | 检索相似度阈值（>=0.6的结果才返回） |
| `FACE_VECTOR_SIZE` | `128` | 人脸向量维度 |

### 其他配置

| 环境变量 | 默认值 | 说明 |
|---------|--------|------|
| `SECRET_KEY` | `dev-secret-key-...` | Flask 密钥，生产环境请修改 |
| `UPLOAD_FOLDER` | `static/uploads` | 上传文件存储目录 |
| `MAX_CONTENT_LENGTH` | `16777216` | 最大上传大小（16MB） |

## 核心逻辑

### 入库流程（/upload_batch）

1. 接收批量图片文件，保存到本地存储目录
2. 在 SQLite/MySQL 数据库中记录图片元数据（ID、文件名、路径）
3. 使用 face_recognition 检测图片中所有人脸
4. 过滤检测置信度低于阈值的人脸（默认>=0.8）
5. 提取有效人脸的 128 维特征向量
6. 将特征向量存储到 Qdrant 向量数据库，Payload 包含对应图片的 ID

### 检索流程（/search_face）

1. 接收用户上传的人脸图片
2. 提取图片中人脸的主特征向量
3. 在 Qdrant 中进行向量检索，设置相似度阈值（默认>=0.6）
4. 从检索结果的 Payload 中获取匹配的 `image_id`
5. 根据 `image_id` 查询关系型数据库获取原图信息
6. 去重后返回匹配图片的 URL 列表

## 测试

项目提供了 API 测试脚本：

```bash
python test_api.py
```

测试脚本会依次执行：
1. 上传测试图片（original.jpg）
2. 人脸检索测试（face1.png）
3. 验证检索结果是否包含匹配的原始图片

## 安全建议

1. **数据库密码**：请使用强密码，不要使用默认密码
2. **SECRET_KEY**：生产环境请使用复杂的随机字符串
3. **环境变量**：敏感信息通过环境变量传递，不要硬编码在代码中
4. **访问控制**：生产环境请配置适当的访问控制和 HTTPS

## License

MIT License
