<div align="center">
  <h1>Zebra-RBAC</h1>
  <span>中文 | <a href="./README.en.md">English</a></span>
  <br/><br/>
  <img src="https://img.shields.io/badge/Python-3.8+-3776AB?logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white" />
  <img src="https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white" />
  <img src="https://img.shields.io/badge/JWT-HS256-000000?logo=jsonwebtokens&logoColor=white" />
  <img src="https://img.shields.io/badge/License-MIT-green" />
</div>

---

## 📖 项目简介

**Zebra-RBAC** 是一个适用于多应用场景的权限管理微服务，支持通用的用户、角色、权限、分组管理。具备灵活的接口、自带完善的数据模型，以及内置的 JWT 鉴权机制，可无缝集成到 Python/FastAPI 项目中。

> 项目主页：[https://github.com/ZebraOps/ZebraRBAC](https://github.com/ZebraOps/ZebraRBAC)

---

## ✨ 核心特性

- **用户/角色/权限分组** - 支持多系统、跨部门复杂权限组织结构
- **RESTful API** - 统一易用 API 规范，自动化文档
- **高扩展性** - 基于 FastAPI 设计，便于二次开发和集成
- **安全认证** - 支持 JWT 登录认证和权限校验
- **数据库迁移** - 内置 Alembic 迁移脚本及多环境适配
- **自动文档** - Swagger/ReDoc 自动生成，快速集成

---

## 🛠️ 技术栈

- **后端框架**：FastAPI
- **ORM**：SQLAlchemy
- **数据校验**：Pydantic v2 + pydantic-settings
- **数据库迁移**：Alembic
- **数据库**：PostgreSQL（`zebra_rbac`）
- **认证方式**：JWT（HS256）
- **运行环境**：Python 3.8+
- **开发服务器**：Uvicorn

---

## ⚡ 快速开始

### 1. 获取代码

```bash
git clone https://github.com/ZebraOps/ZebraRBAC.git
cd ZebraRBAC
```

### 2. 安装依赖

建议创建虚拟环境（可选）

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate.bat # Windows

pip install -r requirements.txt
```

### 3. 环境变量配置

在项目根目录创建 `.env` 文件：

```env
PG_SERVER=localhost:5432
PG_USER=postgres
PG_PASSWORD=your_password
PG_DB=zebra_rbac
SECRET_KEY=dev-only-change-me=
```

> `SECRET_KEY` 须与 ZebraGateway 的 `JWTSecret` 保持一致。

### 4. 初始化数据库

```bash
alembic upgrade head
python init_db.py
python create_admin.py
python create_initial_data.py
```

### 5. 启动服务

```bash
uvicorn app.main:app --reload --host 192.168.10.118 --port 8000
```

---

## 🔗 API 文档

启动服务后，访问以下 URL 查看 API 文档：

- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## 🌳 目录结构

```
ZebraRBAC/
├── app/
│   ├── main.py      # FastAPI 入口（lifespan、CORS、路由挂载）
│   ├── api/         # API 路由定义
│   │   └── v1/
│   │       ├── router.py       # 路由注册
│   │       └── endpoints/      # 各模块端点
│   │           ├── login.py          # 登录 / Token 刷新
│   │           ├── users.py          # 用户 CRUD
│   │           ├── roles.py          # 角色 CRUD
│   │           ├── menus.py          # 菜单 CRUD
│   │           ├── functions.py      # 功能权限 CRUD
│   │           ├── components.py     # 组件权限 CRUD
│   │           ├── groups.py         # 用户组 CRUD
│   │           ├── organizations.py  # 组织 CRUD
│   │           ├── positions.py      # 岗位 CRUD
│   │           ├── jobs.py           # 职位 CRUD
│   │           ├── user_organizations.py  # 用户-组织关系
│   │           ├── authorization.py  # 网关鉴权接口
│   │           └── route.py          # 前端动态路由接口
│   ├── core/        # 项目核心配置（Settings、JWT、初始化）
│   ├── crud/        # 数据库 CRUD 操作
│   ├── db/          # 数据库会话配置
│   ├── middleware/   # 中间件（请求计时等）
│   ├── models/      # SQLAlchemy 数据模型
│   │   ├── user.py / role.py / menu.py / function.py / component.py
│   │   ├── organization.py / position.py / job.py / group.py
│   │   └── user_role.py / role_menu.py / role_function.py / role_component.py
│   ├── schemas/     # Pydantic 请求/响应模型
│   └── utils/       # 工具函数
├── migrations/      # Alembic 数据库迁移文件
├── alembic.ini      # Alembic 配置文件
├── requirements.txt # 依赖清单
├── .env             # 环境变量（不入版本库）
├── init_db.py       # 数据库初始化脚本
├── create_admin.py  # 管理员创建脚本
├── create_initial_data.py # 初始数据脚本
└── README.md
```

---

## 📋 功能模块

### 👤 用户管理

- 用户创建、更新、删除、状态管理
- 用户-角色绑定、用户-组织关联
- 用户分组

### 🎭 角色管理

- 角色创建、更新、删除
- 角色绑定菜单权限、功能权限、组件权限

### 🔐 三级权限模型

| 级别     | 说明                                    | 关联表            |
| -------- | --------------------------------------- | ----------------- |
| 菜单权限 | 控制前端页面/菜单可见性（支持树形层级） | `role_menus`      |
| 功能权限 | 控制 API 接口访问（Method + URI）       | `role_functions`  |
| 组件权限 | 控制前端按钮/元素可见性                 | `role_components` |

### 🏢 组织管理

- 组织（部门）树形结构
- 岗位、职位管理
- 用户-组织-岗位-职位关联

## � 网关集成

ZebraRBAC 提供两个关键接口供 [ZebraGateway](../ZebraGateway) 调用：

### 🛡️ `GET /api/authorization`

网关鉴权接口，返回当前用户的完整权限数据：

```json
{
  "all": false,
  "functions": [
    {"method": "GET", "uri": "/api/users"},
    {"method": "POST", "uri": "/api/users"}
  ],
  "menus": [...],
  "components": {"orgAddBtn": true, ...}
}
```

- `all = true` 表示超级管理员，网关直接放行
- `functions` 用于网关层 API 级别鉴权
- `menus` 和 `components` 用于前端动态渲染

### 🗺️ `GET /api/route/getUserRoutes`

前端动态路由接口，返回当前用户可见的菜单树：

```json
[
  {
    "name": "permission",
    "path": "/permission",
    "meta": {"title": "权限管理", "icon": "carbon:user-role", "order": 3, "i18nKey": "route.permission"},
    "children": [...]
  }
]
```

- 自动补全祖先菜单（子菜单有权限则父菜单自动可见）
- 前端据此动态生成路由和侧边栏

## 📋 API 路由一览

| 前缀                      | 说明          |
| ------------------------- | ------------- |
| `/api/login`              | 登录 / Token  |
| `/api/users`              | 用户管理      |
| `/api/roles`              | 角色管理      |
| `/api/menus`              | 菜单管理      |
| `/api/functions`          | 功能权限管理  |
| `/api/components`         | 组件权限管理  |
| `/api/groups`             | 用户组管理    |
| `/api/organizations`      | 组织管理      |
| `/api/positions`          | 岗位管理      |
| `/api/jobs`               | 职位管理      |
| `/api/user-organizations` | 用户-组织关系 |
| `/api/authorization`      | 网关鉴权接口  |
| `/api/route`              | 前端动态路由  |

---

## 📝 使用示例

### 1. 🔑 登录获取 Token

```bash
curl -X POST http://localhost:8000/api/login/access-token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=admin123"
```

### 2. 🔐 获取当前用户权限（网关鉴权接口）

```bash
curl http://localhost:8000/api/authorization \
  -H "Authorization: Bearer <your_jwt_token>"
```

### 3. 🗂️ 获取用户动态菜单

```bash
curl http://localhost:8000/api/route/getUserRoutes \
  -H "Authorization: Bearer <your_jwt_token>"
```

详细的 API 文档请访问 `/docs` 端点。

---

## 📌 注意事项

- 需要 Python 3.8 及以上版本
- 使用 PostgreSQL 数据库（`postgresql+psycopg2`），需提前创建 `zebra_rbac` 数据库
- `SECRET_KEY` 必须与 ZebraGateway 的 `JWTSecret` 保持一致，否则网关无法验证 Token
- 生产环境请修改 `.env` 文件中的敏感信息（密钥、数据库密码等）
- 配套前端 [ZebraAdmin](../ZebraAdmin)，所有请求通过 [ZebraGateway](../ZebraGateway) 代理

---

## ☑️ 待办事项

- [ ] 权限校验中间件优化，支持更细粒度的规则配置
- [ ] 支持 OAuth2/SAML 等第三方认证方式
- [ ] 权限操作审计日志功能
- [ ] 完善单元测试覆盖率
- [ ] 性能优化与缓存机制
- [ ] 集成 CI/CD 流程
- [ ] 提供英文文档

---

## 🤝 贡献指南

欢迎任何形式的贡献！如果你有建议或发现 bug，请提交 Issue。  
如果你想提交代码改进，请：

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 提交 Pull Request

---


## 💬 联系方式

- **提交问题**：请使用 GitHub Issues
- **讨论建议**：欢迎在 GitHub Discussions 中参与交流
- **贡献反馈**：感谢任何形式的 Pull Request

---

## 📄 License

本项目采用 MIT 许可证，详见 [LICENSE](./LICENSE) 文件。
