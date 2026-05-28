# Week 1 Error Log

## Day 1：项目初始化

### 1. 今日目标

完成 Agentic RAG 客服系统项目的后端基础初始化，主要包括：

- 创建项目目录结构；
- 创建 Conda 虚拟环境；
- 安装 FastAPI 后端基础依赖；
- 创建 FastAPI 应用入口；
- 实现 `/api/health` 健康检查接口；
- 启动 Uvicorn 服务；
- 确认 Swagger 页面和健康检查接口可以正常访问。

---

### 2. 已完成内容

- 已创建项目根目录：`customer-agent-rag`
- 已创建后端目录：`backend`
- 已创建应用目录：`backend/app`
- 已创建接口目录：`backend/app/api`
- 已创建数据目录：`data/raw`、`data/processed`、`data/vector_db`、`data/outputs`
- 已创建文档目录：`docs`
- 已创建 Conda 虚拟环境：`customer-agent`
- 已安装基础依赖：
  - `fastapi`
  - `uvicorn`
  - `pandas`
  - `python-dotenv`
  - `pydantic`
- 已生成依赖文件：`backend/requirements.txt`
- 已创建配置模板文件：`backend/.env.example`
- 已创建 FastAPI 入口文件：`backend/app/main.py`
- 已创建健康检查接口文件：`backend/app/api/health.py`
- 已配置 CORS 中间件
- 已注册健康检查路由：`/api/health`
- 已成功启动后端服务
- 已成功访问 Swagger 页面：`http://127.0.0.1:8000/docs`
- 已成功访问健康检查接口：`http://127.0.0.1:8000/api/health`

---

### 3. 遇到的问题

#### 问题 1：`type nul > 文件名` 不理解

一开始不清楚以下命令的含义：

```bat
type nul > README.md
type nul > .gitignore
type nul > docs\design.md


# Day 2 数据读取与清洗记录

## 已完成

- [x] 放置原始数据到 data/raw/
- [x] 解压 KownledgeBase.zip 到 data/raw/KownledgeBase/
- [x] 实现 loader.py
- [x] 实现 cleaner.py
- [x] 实现 preprocess_manuals.py
- [x] 生成 questions_clean.jsonl
- [x] 生成 manuals_clean.jsonl
- [x] 生成 data_overview.json

## 数据统计

- question_count: 400
- submission_example_count: 400
- manual_txt_count: 21

## 今日遇到的问题

1. KownledgeBase 初始为 zip 压缩包，需要先解压为目录后才能递归读取 txt。
2. 原始问题文本中存在多余引号、逗号和换行。
3. 原始手册文本存在 ["..."] 外层包装。
4. 原始手册文本中存在字面量 \n，需要还原为真正换行。
5. 运行 preprocess_manuals.py 时出现 ModuleNotFoundError: No module named 'app'。
6. Windows 终端打印中文时出现乱码。

## 解决方式

1. 将 KownledgeBase.zip 解压到 data/raw/KownledgeBase/。
2. 在 cleaner.py 中对问题文本逐行清洗，去除多余引号和行尾逗号。
3. 在 cleaner.py 中使用 ast.literal_eval 解析手册中的列表字符串包装。
4. 使用 cleaned.replace("\\n", "\n") 将字面量换行符还原为真实换行。
5. 使用 python -m scripts.preprocess_manuals 运行预处理脚本，解决模块导入路径问题。
6. 使用 chcp 65001 和 Get-Content -Encoding UTF8 解决终端中文显示问题。

## 今日掌握的技能

- 使用 pathlib 管理项目路径
- 使用 pandas 读取 CSV
- 使用 fallback 机制处理中文编码
- 使用 rglob 递归读取 txt 文件
- 使用 cleaner 模块清洗问题文本和手册文本
- 使用 JSONL 保存中间数据
- 理解 raw 数据和 processed 数据分层
- 理解 loader.py、cleaner.py、preprocess_manuals.py 的职责划分

## 明日任务

Day 3：Chunk 切分与 metadata 设计。