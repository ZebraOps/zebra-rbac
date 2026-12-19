<div align="center">
  <h1>Zebra-RBAC</h1>
  <span>中文 | <a href="./README.en.md">English</a></span>
  <br/><br/>
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white" />
  <img src="https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white" />
  <img src="https://img.shields.io/badge/SQLAlchemy-2.0-CC2927?logo=sqlalchemy&logoColor=white" />
  <img src="https://img.shields.io/badge/JWT-HS256-000000?logo=jsonwebtokens&logoColor=white" />
  <img src="https://img.shields.io/badge/License-Apache%202.0-blue" />
</div>

---

<!-- zebra-platform-map: 各仓库同一份，改一处要跟着改其余 10 个 -->
> **ZebraOps 平台仓库导航（11 个公开仓，Apache-2.0）。** 官网 <https://zops.org.cn> · 系统文档 <https://zops.org.cn/docs> · 一条命令起全套演示见 [zebraops](https://github.com/ZebraOps/zebraops)（源仓 [ZebraDemo](https://github.com/ZebraOps/zebra-demo)）

| 仓库 / 服务 | 职责 | 端口 |
| --- | --- | --- |
| [ZebraGateway](https://github.com/ZebraOps/zebra-gateway) | 唯一入口：JWT 认证、动态路由、白名单、访问日志 | 4121 |
| [**ZebraRBAC**](https://github.com/ZebraOps/zebra-rbac) | 用户 / 部门 / 角色 / 权限点 / 菜单树 | 4122 |
| [ZebraCICD](https://github.com/ZebraOps/zebra-cicd) | 应用、构建、发布、K8s 集群与主机 | 4123 |
| [ZebraRAG](https://github.com/ZebraOps/zebra-rag) | 知识库、切片、检索、评测 | 4124 |
| [ZebraAgent](https://github.com/ZebraOps/zebra-agent) | 智能体控制面、MCP 工具面、小马助手 | 4125 / 4126 |
| [ZebraAlert](https://github.com/ZebraOps/zebra-alert) | 告警接入、归一、降噪、值班、事件 | 4127 |
| [ZebraJob](https://github.com/ZebraOps/zebra-job) | 调度内核、多步编排、审批、重试 | 4128 |
| [ZebraAdmin](https://github.com/ZebraOps/zebra-admin) | 管理控制台（React，唯一前端） | 4120 |
| [ZebraWeb](https://github.com/ZebraOps/zebra-web) | 对外官网与系统文档（静态多页，双语） | — |
| [ZebraDemo](https://github.com/ZebraOps/zebra-demo) | 一键演示栈源仓（13 容器编排、种子、验收） | 8080 (demo) |
| [zebraops](https://github.com/ZebraOps/zebraops) | 项目门面、架构与运维总文档、同步演示栈 | — |

## 📖 项目简介

**Zebra-RBAC** 是一个适用于多应用场景的权限管理微服务，支持通用的用户、角色、权限、分组管理。具备灵活的接口、自带完善的数据模型，以及内置的 JWT 鉴权机制，可无缝集成到 Python/FastAPI 项目中。

> 项目主页：[https://github.com/ZebraOps/zebra-rbac](https://github.com/ZebraOps/zebra-rbac)

---

## ✨ 核心特性

- 🎯 **三级权限模型** — 菜单权限（页面可见性）+ 功能权限（API 接口）+ 组件权限（按钮/元素）
- 🔐 **JWT 认证** — HS256 算法，Token 自动生成与验证，与 ZebraGateway 无缝集成
- 🌳 **树形菜单** — 支持无限层级菜单树，前端动态路由自动生成
- 🏢 **组织架构** — 部门/岗位/职位多维度管理，支持用户多组织归属
- 🚀 **异步架构** — FastAPI + SQLAlchemy 2.0 AsyncSession，高性能异步 I/O
- 📋 **RESTful API** — 统一响应格式，自动校验，Swagger/ReDoc 文档
- 🔄 **数据库迁移** — Alembic 完整迁移链（17 步）
- 🛡️ **网关集成** — 提供 `/api/authorization` 接口供 ZebraGateway 调用，返回完整权限数据
- 📊 **初始化脚本** — 自动建表、创建管理员、导入默认权限数据
- ⚡ **高扩展性** — 模块化设计（CRUD/Schemas/Models 分离），易于二次开发

---

## 🛠️ 技术栈

| 类别           | 技术 / 版本                                                                                     |
| -------------- | ----------------------------------------------------------------------------------------------- |
| **语言**       | Python 3.12                                                                                     |
| **Web 框架**   | [FastAPI](https://fastapi.tiangolo.com/) 0.115（异步 ASGI 框架）                               |
| **ORM**        | [SQLAlchemy](https://www.sqlalchemy.org/) 2.0 + AsyncSession（异步会话）                       |
| **数据库驱动** | [psycopg2-binary](https://www.psycopg.org/) 2.9.10（PostgreSQL 驱动）                          |
| **数据库**     | PostgreSQL 16（`zebra_rbac` 库）                                                                |
| **数据校验**   | [Pydantic](https://docs.pydantic.dev/) v2 + pydantic-settings 2.7                              |
| **数据库迁移** | [Alembic](https://alembic.sqlalchemy.org/) 1.15（17 步迁移链）                                 |
| **认证方式**   | JWT（HS256 算法），[python-jose](https://python-jose.readthedocs.io/) + [passlib](https://passlib.readthedocs.io/) |
| **ASGI 服务器**| [Uvicorn](https://www.uvicorn.org/) 0.34（生产建议 Gunicorn + Uvicorn workers）                |
| **配置中心**   | Nacos 3.x（`nacos-sdk-python` 3.2.0 + YAML 配置加载）                                          |
| **依赖管理**   | pip + requirements.txt（推荐使用虚拟环境）                                                      |

---

## 🧭 在 ZebraOps 中的位置

平台有 **8 个平台服务**（控制台 + 网关 + 6 个后端服务），如果每个后端都自己实现权限，就会出现「A 系统能删、B 系统不能删」的不一致。ZebraRBAC 把权限收敛成三层：

```
用户 ──< 组 >── 角色 ──< 权限点(Function) ──< 菜单/组件
 │
 └── 组织 / 岗位（人事维度，与鉴权解耦）
```

- **权限点是唯一的安全边界**：`method + uri`，uri 支持 `{id}` 模板，网关用同一套模板匹配真实路径。
- **菜单/组件权限只管前端可见性**，不是安全边界。
- **网关每个请求实时来问一次**（结果缓存 `CacheTTL` 秒）；RBAC 挂了网关拒绝，不放行。

**AI 层的接入方式**：小马不直连数据库，它经 MCP 调用网关，网关再来这里鉴权。`agent-mcp` 是一个专用最小权限账号（只读业务 + `agent:read` / `agent:incident:write`，**无审批权**），负向接口必须返回 403。

---

## ⚡ 快速开始

### 1. 获取代码

```bash
git clone https://github.com/ZebraOps/zebra-rbac.git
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

# 可选：Nacos 配置中心 / 服务注册
NACOS_SERVER_ADDR=localhost:8848
NACOS_NAMESPACE=
NACOS_USERNAME=nacos
NACOS_PASSWORD=nacos
```

> `SECRET_KEY` 须与 ZebraGateway 的 `JWTSecret` 保持一致。
>
> `NACOS_NAMESPACE` 为空字符串时表示使用默认 `public` 命名空间。

### 4. 初始化数据库

```bash
alembic upgrade head
python init_db.py
python create_admin.py
python create_initial_data.py
```

### 5. 启动服务

推荐使用项目自带启动脚本：

```bash
./start.sh
```

启动脚本会自动：

- 优先使用项目内 `venv/bin/python`
- 注入 Nacos 连接参数
- 以 `127.0.0.1:4122` 启动 Uvicorn

如果需要手动启动，可执行：

```bash
export NACOS_SERVER_ADDR=localhost:8848
export NACOS_NAMESPACE=
export NACOS_USERNAME=nacos
export NACOS_PASSWORD=nacos

venv/bin/python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 4122
```

> 如果 Nacos 中尚未导入 `zebra-rbac.yaml`，服务仍可启动，但会回退到 `.env` 和默认配置。

---

## 🔧 Nacos 集成

ZebraRBAC 已接入 Nacos 3.x，用于统一配置管理和服务注册发现。

### 当前行为

- 从 Nacos 读取 `zebra-rbac.yaml`
- 启动时注册服务 `zebra-rbac`
- 关闭时自动注销实例
- 当 Nacos 不可用或配置不存在时，回退到环境变量和默认值

### Nacos 控制台

- 控制台地址: `http://localhost:8080`
- 服务连接地址: `localhost:8848`
- 默认账号: `nacos / nacos`

### 配置导入

请先在 Nacos 中导入 `zebra-rbac.yaml`，再启动服务。

---

## 🔗 API 文档

启动服务后，访问以下 URL 查看 API 文档：

- **Swagger UI**: [http://localhost:4122/docs](http://localhost:4122/docs)
- **ReDoc**: [http://localhost:4122/redoc](http://localhost:4122/redoc)

## 🌳 目录结构

```
ZebraRBAC/
├── app/
│   ├── main.py                   # FastAPI 入口（lifespan、CORS、路由挂载）
│   ├── api/                      # API 路由定义
│   │   ├── dependencies.py       # 依赖注入（JWT 认证、当前用户）
│   │   └── v1/
│   │       ├── router.py         # 路由注册（聚合所有 endpoints）
│   │       └── endpoints/        # 各模块 API 端点
│   │           ├── login.py             # 登录 / Token 刷新
│   │           ├── users.py             # 用户 CRUD
│   │           ├── roles.py             # 角色 CRUD
│   │           ├── menus.py             # 菜单 CRUD（树形层级）
│   │           ├── functions.py         # 功能权限 CRUD（Method + URI）
│   │           ├── components.py        # 组件权限 CRUD（按钮/元素）
│   │           ├── groups.py            # 用户组 CRUD
│   │           ├── organizations.py     # 组织 CRUD（部门）
│   │           ├── positions.py         # 岗位 CRUD
│   │           ├── jobs.py              # 职位 CRUD
│   │           ├── user_organizations.py# 用户-组织关系
│   │           ├── authorization.py     # ⚡ 网关鉴权接口（返回完整权限）
│   │           └── route.py             # ⚡ 前端动态路由接口（菜单树）
│   ├── core/                     # 核心配置
│   │   ├── config.py             # pydantic-settings 配置（.env 自动读取）
│   │   ├── security.py           # JWT 加密/解密、密码哈希
│   │   ├── dependencies.py       # FastAPI 依赖注入（数据库会话）
│   │   └── init_handler.py       # 系统初始化（建表、默认数据）
│   ├── crud/                     # 数据访问层（CRUD 操作）
│   │   ├── base.py               # 基础 CRUD 类（泛型）
│   │   ├── user.py / role.py / menu.py / function.py / component.py
│   │   ├── organization.py / position.py / job.py / group.py
│   │   └── user_organization.py
│   ├── db/                       # 数据库配置
│   │   ├── session.py            # AsyncSession 工厂（async_sessionmaker）
│   │   └── init_db.py            # 数据库初始化（导入所有模型）
│   ├── middleware/               # 中间件
│   │   └── request_timer.py      # 请求耗时记录
│   ├── models/                   # SQLAlchemy ORM 模型
│   │   ├── user.py / role.py / menu.py / function.py / component.py
│   │   ├── organization.py / position.py / job.py / group.py
│   │   ├── user_role.py          # 多对多关联表
│   │   ├── role_menu.py          # 角色-菜单权限
│   │   ├── role_function.py      # 角色-功能权限
│   │   ├── role_component.py     # 角色-组件权限
│   │   ├── user_organization.py  # 用户-组织关系
│   │   └── user_job.py           # 用户-职位关系
│   ├── schemas/                  # Pydantic 请求/响应 Schema
│   │   ├── response.py           # 统一响应格式
│   │   ├── token.py              # JWT Token Schema
│   │   └── [各模块].py           # 请求/响应数据模型
│   └── utils/                    # 工具函数
├── migrations/                   # Alembic 数据库迁移
│   ├── env.py                    # Alembic 环境配置
│   └── versions/                 # 迁移版本文件（17 步迁移链）
│       ├── a0d862cc3361_init.py  # 初始化表结构
│       ├── 230963af0176_function_add_uri.py
│       ├── 49fc84cf0e3e_function_model_change.py
│       ├── a601bfea69c7_菜单移除group关联关系.py
│       └── ...
├── alembic.ini                   # Alembic 配置文件
├── requirements.txt              # Python 依赖清单
├── .env                          # 环境变量配置（需手动创建，不入 git）
├── init_db.py                    # 数据库初始化脚本（建表 + 默认数据）
├── create_admin.py               # 创建管理员账号（口令运行脚本时输入）
├── create_initial_data.py        # 导入初始权限数据
├── LICENSE                       # Apache-2.0 开源协议
└── README.md                     # 项目文档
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

### 📁 项目级权限（新增）

在三级权限之上，再加一层「资源级」授权：**角色分配到项目，用户只能看到自己名下的项目**。

| 表 | 作用 |
|---|---|
| `role_repos` | 角色 ↔ 项目（repos 表）多对多 |
| `user_grants` | 用户级单独授权（绕过角色的例外，正负向都支持） |

口径：**默认拒绝** —— 没分配任何项目的账号看不到任何项目（与常见 PaaS 相反，有意为之）。
网关按「角色项目 ∪ 用户授权」求并集，再与功能点权限求交集，两者都过才放行。

### ⚙️ 平台配置（`platform_config`，30 秒热生效）

两处原本写死在代码里的策略，现在是平台可配项：

| 配置项 | 默认 | 生效位置 |
|---|---|---|
| `rbac.password.min_length` | 6 | `POST /rbac/users/me/password`（服务内 `POST /api/users/me/password`）改密码校验 |
| `rbac.access_token_expire_minutes` | 11520（8 天） | 登录签发 token 的过期时间 |

读取实现 `app/core/platform_config.py`：30s TTL 缓存，读不到就回落默认值，不阻塞登录/改密。

### 🏢 组织管理

- 组织（部门）树形结构
- 岗位、职位管理
- 用户-组织-岗位-职位关联

## 🚪 网关集成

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
curl -X POST http://localhost:4122/api/login/access-token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=<你的管理员口令>"
```

### 2. 🔐 获取当前用户权限（网关鉴权接口）

```bash
curl http://localhost:4122/api/authorization \
  -H "Authorization: Bearer <your_jwt_token>"
```

### 3. 🗂️ 获取用户动态菜单

```bash
curl http://localhost:4122/api/route/getUserRoutes \
  -H "Authorization: Bearer <your_jwt_token>"
```

详细的 API 文档请访问 `/docs` 端点。

---

## 🧭 与其他 Zebra 服务的关系

```
ZebraAdmin (React 19)         ← 前端管理界面
    │  Ant Design 5 + TailwindCSS 4
    │  三级权限：动态菜单 + 组件权限
    │
    │  HTTP (所有请求经过网关)
    ▼
ZebraGateway (Go + Gin)       ← API 网关
    │  JWT 验证 + 功能权限校验
    │  动态路由热更新
    │  调用 ZebraRBAC 获取权限
    │
    ├──► ZebraRBAC (本项目)       ← 权限管理中心
    │    Python 3.12 + FastAPI 0.115
    │    提供两个关键接口：
    │      • /api/authorization     ← 网关鉴权（返回完整权限）
    │      • /api/route/getUserRoutes ← 前端动态路由（菜单树）
    │
    ├──► ZebraCICD (Go)           ← CI/CD 管理
    │
    └──► 其他后端服务               ← 业务服务
    ├── PostgreSQL 16          ← 数据持久化（6 个业务库）
    │   ├── zebra_rbac         ← 权限数据
    │   ├── zebra_gateway      ← 路由配置
    │   └── zebra_{cicd,rag,alert,job}
    ├── GitLab CE 18.5
    ├── Jenkins 2.506
    └── Harbor 2.13
```

### 三级权限模型详解

| 级别         | 说明                           | 存储表            | 校验位置          | 前端使用                     |
| ------------ | ------------------------------ | ----------------- | ----------------- | ---------------------------- |
| **菜单权限** | 控制页面/菜单可见性（树形层级）| `role_menus`      | ZebraRBAC 返回    | 动态路由 + 侧边栏            |
| **功能权限** | 控制 API 接口访问（Method+URI）| `role_functions`  | ZebraGateway 校验 | 无（网关层拦截）             |
| **组件权限** | 控制按钮/元素可见性            | `role_components` | ZebraRBAC 返回    | `usePermission` Hook 控制    |

**权限流转流程**：

1. 用户登录 ZebraRBAC → 返回 JWT Token
2. 前端携带 Token 调用 `/api/route/getUserRoutes` → 获取菜单树，动态生成路由
3. 前端发起业务请求 → ZebraGateway 验证 JWT → 调用 `/api/authorization` 获取权限 → 校验功能权限
4. 前端页面使用 `usePermission` Hook → 根据组件权限控制按钮显示/隐藏

---

## 📌 注意事项

- 需要 **Python 3.12** 及以上版本（推荐使用虚拟环境 venv）
- 使用 **PostgreSQL 16** 数据库（`postgresql+psycopg2`），需提前创建 `zebra_rbac` 数据库
- 连接字符串格式：`postgresql+psycopg2://user:pass@host/db`
- **`SECRET_KEY` 必须与 ZebraGateway 的 `JWTSecret` 保持一致**，否则网关无法验证 Token
- 生产环境请修改 `.env` 文件中的敏感信息（密钥、数据库密码等），通过环境变量注入
- 配套前端 [ZebraAdmin](../ZebraAdmin)，所有请求通过 [ZebraGateway](../ZebraGateway) 代理
- 首次启动前需执行：`alembic upgrade head` → `python init_db.py` → `python create_admin.py`
- 管理员账号：`admin`。**初始口令不写进仓库**，首次部署时用 `create_admin.py` 交互设置；
  忘记口令用 `python scripts/reset_password.py admin` 重置（口令只在终端输入，不回显）

---

## ☑️ 待办事项

- [ ] 权限校验中间件优化，支持更细粒度的规则配置
- [ ] 支持 OAuth2/SAML 等第三方认证方式
- [ ] 权限操作审计日志功能
- [ ] 完善单元测试覆盖率
- [ ] 性能优化与缓存机制
- [ ] 集成 CI/CD 流程
- [x] 提供英文文档（`README.en.md`）

---

## 📈 可观测性（Prometheus 指标）

`GET /metrics` 暴露 Prometheus 文本格式指标。只绑 `127.0.0.1`，由内网监控栈
（VictoriaMetrics）抓取，**故意不加鉴权**——但要保证别把端口暴露出去。

- `zebra_http_requests_total{service,method,route,status}` —— `route` 是**路由模板**
  （`/api/users/{id}`），未匹配记 `__unmatched__`；带 ID 的真实路径绝不能当标签（基数爆炸）
- `zebra_http_request_duration_seconds{service,method,route}` —— Histogram

> `/metrics` 与授权接口本身都不经网关白名单暴露给外部，只有监控栈在本机抓。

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

本项目采用 Apache License 2.0，详见 [LICENSE](./LICENSE) 与 [NOTICE](./NOTICE)。

## 🧪 测试与质量现状

**107 个测试函数**（`pytest tests -q`，建独立 `zebra_rbac_test` 库），覆盖用户/角色/菜单/功能点/组件/组织/岗位 CRUD、JWT 签发与验签、权限路由树构建、数据范围等。另有三条线守护：① `agent_api/provision_agent_user.py` 负向权限校验（未授权返回 403 而非 200）；② 网关鉴权链路联调；③ 每日自检的权限矩阵（每个接口的功能点权限断言）。

## ⚠️ 已知限制

- **测试覆盖以 CRUD 与鉴权为主**，复杂权限组合场景仍靠手工回归。
- **权限点靠人肉登记**：新增接口忘了登记，网关按「无权限点 = 拒绝」处理，表现为 403；安全但难排查。
- **岗位不参与鉴权**：`positions` / `user_organizations` 目前只做人事展示。
- **Nacos 是可选依赖**：不接也能跑，走 `start.sh` 导出的默认值。
- **Alembic 迁移链 17 步且从 MySQL 迁来**，历史迁移在新库上可能有顺序依赖，重建库建议直接 `init_db.py`。

---

## 🔐 凭据与配置

本仓库**不含任何真实凭据**：

- `.env` / `deploy/local/stack.env` 已从版本库移除并加入 `.gitignore`，只保留 `.env.example` / `stack.env.example` 模板。
- 配置文件中的 `SECRET_KEY`、`DATABASEURL` 等敏感字段已清空，由环境变量注入。
- 需要本地运行时：`cp .env.example .env` 后填自己的值。

| 变量 | 用途 |
|---|---|
| `SECRET_KEY` | JWT 签名密钥（RBAC 是签发方，Gateway / RAG 等验签方需与之一致） |
| `PG_SERVER` / `PG_USER` / `PG_PASSWORD` / `PG_DB` | PostgreSQL 16 连接（`zebra_rbac` 库） |
| `ZEBRA_INTERNAL_TOKEN` | 向控制面拉取 `platform_config` 热配置的内部令牌 |

## 🔗 相关仓库

全平台共 11 个公开仓库，以 Apache-2.0 协议托管在 GitHub [`ZebraOps`](https://github.com/ZebraOps) 组织：

| 仓库 | 角色 |
|---|---|
| [zebraops](https://github.com/ZebraOps/zebraops) | 项目门面 + 平台总文档 + 同步演示栈 |
| [zebra-demo](https://github.com/ZebraOps/zebra-demo) | 一键演示栈源仓（13 容器编排 / 种子 / 13 段验收） |
| [zebra-admin](https://github.com/ZebraOps/zebra-admin) | 前端控制台 |
| [zebra-gateway](https://github.com/ZebraOps/zebra-gateway) | 网关（鉴权 + 反代） |
| [zebra-rbac](https://github.com/ZebraOps/zebra-rbac) | 身份与权限中心（本仓库） |
| [zebra-cicd](https://github.com/ZebraOps/zebra-cicd) | 发布 / K8s 执行中枢 |
| [zebra-rag](https://github.com/ZebraOps/zebra-rag) | 知识库与检索 |
| [zebra-agent](https://github.com/ZebraOps/zebra-agent) | AI 层：MCP 工具面 + 小马助手 |
| [zebra-alert](https://github.com/ZebraOps/zebra-alert) | 告警接入与响应 |
| [zebra-job](https://github.com/ZebraOps/zebra-job) | 调度与编排 |
| [zebra-web](https://github.com/ZebraOps/zebra-web) | 对外官网与系统文档 |

## 📚 文档

- 平台架构、AI Native 设计、运维手册、路线图：`ZebraAgent/docs/`（ARCHITECTURE / AI-NATIVE / OPERATIONS / ROADMAP）
- 项目门面与一键演示栈：`../zebraops`
