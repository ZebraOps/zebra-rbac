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
- 🌳 **树形菜单与快捷收藏** — 支持无限层级菜单树、前端动态路由生成及用户级菜单收藏（`/api/favorites`）
- 🏢 **组织架构** — 部门/岗位/职位多维度管理，支持用户多组织归属
- 🚀 **ASGI Web + 同步 ORM** — FastAPI（ASGI）+ SQLAlchemy 2.0 同步 `Session`（`sessionmaker` + `psycopg2-binary`），结构清晰易维护
- 📋 **RESTful API** — 统一 `{code, message, data}` 响应格式，自动校验，内置 Swagger/ReDoc 文档
- 🔄 **数据库初始化与迁移** — 启动 `lifespan`（或 `init_db.py`）基于 ORM 元数据自动建表，并保留 Alembic 迁移链（18 步历史版本）
- 🛡️ **网关集成与缓存联动** — 提供 `/api/authorization` 供 ZebraGateway 实时拉取完整权限，并在权限写操作后自动调用 `POST /__internal/purge-auth-cache` 清空网关缓存
- 🗂️ **资源级范围管控** — `role_repos` / `role_collections` 将角色绑定到 CI/CD 项目与 RAG 知识库集合；`user_grants` 提供**只加不减（allow-only）**的用户级例外授权
- ⚙️ **热生效平台策略** — 密码最小长度与 Token 有效期从平台配置中心按 30s TTL 动态读取，异常自动回落默认值
- 🧪 **完备回归测试** — 122 个 pytest 用例（8 个测试文件），硬锁定独立 `zebra_rbac_test` 测试库

---

## 🛠️ 技术栈

| 类别           | 技术 / 版本                                                                                     |
| -------------- | ----------------------------------------------------------------------------------------------- |
| **语言**       | Python 3.11–3.12（`pyproject.toml` 约束 `>=3.11,<3.13`）                                        |
| **Web 框架**   | [FastAPI](https://fastapi.tiangolo.com/) 0.115（ASGI 框架）                                     |
| **ORM**        | [SQLAlchemy](https://www.sqlalchemy.org/) 2.0（同步 `Session` / `sessionmaker`）                |
| **数据库驱动** | [psycopg2-binary](https://www.psycopg.org/) 2.9.10（PostgreSQL 同步驱动）                       |
| **数据库**     | PostgreSQL 16（`zebra_rbac` 库）                                                                |
| **数据校验**   | [Pydantic](https://docs.pydantic.dev/) v2 + pydantic-settings 2.8                               |
| **数据库迁移** | [Alembic](https://alembic.sqlalchemy.org/) 1.15（18 步历史迁移链）                              |
| **认证方式**   | JWT（HS256 算法），[python-jose](https://python-jose.readthedocs.io/) + [passlib](https://passlib.readthedocs.io/) |
| **ASGI 服务器**| [Uvicorn](https://www.uvicorn.org/) 0.34（生产建议 Gunicorn + Uvicorn workers）                 |
| **配置中心**   | Nacos 3.x（可选，默认关闭；`nacos-sdk-python` 3.2.0 + YAML 配置加载）                           |
| **依赖管理**   | pip + requirements.txt / `pyproject.toml`（推荐使用虚拟环境）                                   |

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
cd zebra-rbac
```

### 2. 安装依赖

建议创建虚拟环境（Python 3.11–3.12）：

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate.bat # Windows

pip install -r requirements.txt
```

### 3. 环境变量配置

复制模板文件 `.env.example` 为 `.env` 并填入实际配置（提前在 PostgreSQL 中创建空库 `zebra_rbac`）：

```bash
cp .env.example .env
```

```env
PG_SERVER=127.0.0.1:5432
PG_USER=zebra
PG_PASSWORD=CHANGE_ME
PG_DB=zebra_rbac
SECRET_KEY=change-me-in-production

# 可选：网关权限缓存联动与平台热配置拉取
# ZEBRA_GATEWAY_URL=http://127.0.0.1:4121
# ZEBRA_INTERNAL_TOKEN=your_shared_internal_token

# 可选：Nacos 配置中心 / 服务注册（默认关闭，不设置即跳过）
# NACOS_SERVER_ADDR=localhost:8848
# NACOS_NAMESPACE=
# NACOS_USERNAME=nacos
# NACOS_PASSWORD=nacos
```

> `SECRET_KEY` 须与 [ZebraGateway](https://github.com/ZebraOps/zebra-gateway) 的 `ZEBRA_GW_APP_JWTSECRET` 保持一致。

### 4. 数据库建表与管理员初始化

**新库首次启动无需执行 `alembic upgrade head` 或已废弃的历史脚本 `create_initial_data.py`**（`alembic.ini` 保留给历史库演进，直接对全新空库跑可能因历史迁移顺序/地址报错）：

- 启动 `uvicorn app.main:app` 时，FastAPI `lifespan` 会自动调用 `init_system()`（内部执行 `Base.metadata.create_all` 创建全部 ORM 表并写入基础种子数据）；你也可以提前手动运行 `python init_db.py` 仅建表。
- **关于默认 `admin` 口令（重要安全提示）**：若首次启动时库中尚无 `admin` 用户，`init_system()`（`app/core/init_handler.py`）会自动创建一个兜底超级管理员 `admin`，**初始口令为 `admin`**。非本地开发环境下，请务必：
  1. 在首次启动服务**之前**先执行 `python init_db.py && python create_admin.py` 交互式设置强口令；**或**
  2. 在首次启动服务**之后**立即执行 `python scripts/reset_password.py admin` 重置管理员口令（终端输入不回显）。

### 5. 启动服务

本地无 Nacos 时，直接启动 Uvicorn（最简方式，默认不连接 Nacos）：

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 4122
```

若使用接入了本地 Nacos 的环境，也可运行自带脚本 `./start.sh`（该脚本会自动选择 `venv/bin/python`、导出 `NACOS_SERVER_ADDR=localhost:8848` 等变量并以 `127.0.0.1:4122` 启动 Uvicorn；即使 Nacos 不可用或未导入 `zebra-rbac.yaml`，服务也会自动回退到 `.env` 与内置默认配置）。

---

## 🔧 Nacos 集成（可选，默认关闭）

ZebraRBAC 支持可选接入 Nacos 3.x 用于集中配置与服务注册发现；未设置 `NACOS_SERVER_ADDR` 时完全跳过 Nacos，仅使用环境变量与 `.env`。

### 启用后的行为

- 尝试从 Nacos 读取 `zebra-rbac.yaml`（不存在或连接失败时安全回退到环境变量与默认值，不强制要求预导入）
- 启动时注册临时实例 `zebra-rbac`，关闭时自动注销

### 默认连接参数（仅在配置 `NACOS_SERVER_ADDR` 或使用 `./start.sh` 时生效）

- 控制台地址：`http://localhost:8080`
- 服务连接地址：`localhost:8848`（`NACOS_NAMESPACE` 留空表示 `public` 命名空间）
- 默认账号：`nacos / nacos`

---

## 🔗 API 文档与近期行为变更

启动服务后，访问以下 URL 查看 API 文档：

- **Swagger UI**: [http://localhost:4122/docs](http://localhost:4122/docs)
- **ReDoc**: [http://localhost:4122/redoc](http://localhost:4122/redoc)

### 近期重要行为修复（2026-11）

| 接口 | 变更说明 | 影响 |
|---|---|---|
| `POST /api/login/refresh-token` | 修复 `verify_token` 引用不存在的 `settings.JWT_ALGORITHM` 导致固定 500 的问题 | Token 刷新恢复正常；非法 Token 正确返回 401 而非 500 |
| `GET /api/users/{user_id}/job` | 修复读取不存在的 `user.job` 属性导致 500 的问题，现读取 `user.user_jobs` 并返回列表 | **响应 data 从单对象改为数组**；未分配职位仍返回 404 |
| `GET /api/users`（列表） | 输出 Schema 将 `email` 放宽为 `str`（写入仍严格校验 `EmailStr`），避免历史脏数据（如 `svc-alert@local`）触发 `ResponseValidationError` 导致整页 500 | 单条历史非常规邮箱不再拖垮用户列表查询；新建服务账号请统一使用 `svc-x@example.com` |

## 🌳 目录结构

```
zebra-rbac/
├── app/
│   ├── main.py                   # FastAPI 入口（lifespan 自动初始化、写后清网关缓存中间件、/health）
│   ├── metrics.py                # Prometheus 指标采集中间件与 GET /metrics 端点
│   ├── api/                      # API 路由定义
│   │   ├── dependencies.py       # 依赖注入（JWT 认证、当前活跃用户）
│   │   └── v1/
│   │       ├── router.py         # 路由注册（聚合所有 v1 endpoints）
│   │       └── endpoints/        # 各模块 API 端点
│   │           ├── login.py             # 登录 / Token 刷新 / Swagger 登录
│   │           ├── users.py             # 用户 CRUD、角色/职位查询、个人改密/头像、用户级授权 grants
│   │           ├── roles.py             # 角色 CRUD、菜单/功能/组件/项目(repos)/集合绑定
│   │           ├── menus.py             # 菜单 CRUD（树形层级）
│   │           ├── functions.py         # 功能权限 CRUD（Method + URI）
│   │           ├── components.py        # 组件权限 CRUD（按钮/元素）
│   │           ├── favorites.py         # 用户菜单快捷收藏（/api/favorites）
│   │           ├── groups.py            # 用户组 CRUD
│   │           ├── organizations.py     # 组织 CRUD（部门树）
│   │           ├── positions.py         # 岗位 CRUD
│   │           ├── jobs.py              # 职位 CRUD
│   │           ├── user_organizations.py# 用户-组织关系
│   │           ├── authorization.py     # ⚡ 网关鉴权接口（返回完整权限与资源范围）
│   │           └── route.py             # ⚡ 前端动态路由接口（菜单树）
│   ├── core/                     # 核心配置与基础设施
│   │   ├── authcache.py          # 写操作后异步调用网关 POST /__internal/purge-auth-cache
│   │   ├── config.py             # pydantic-settings 配置（环境变量 / .env / 可选 Nacos）
│   │   ├── config_loader.py      # Nacos YAML 配置解析器
│   │   ├── dependencies.py       # 核心依赖注入
│   │   ├── init_handler.py       # 系统初始化（自动建表、兜底管理员与基础种子数据）
│   │   ├── nacos_client.py       # Nacos SDK 封装
│   │   ├── pagination.py         # 通用分页辅助
│   │   ├── platform_config.py    # 平台动态配置读取客户端（30s TTL 缓存，失败回退默认值）
│   │   └── security.py           # JWT 签发/解析、bcrypt 密码哈希
│   ├── crud/                     # 数据访问层（同步 Session CRUD 操作）
│   ├── db/                       # 数据库连接与建表
│   │   ├── session.py            # SQLAlchemy 2.0 同步 Engine 与 SessionLocal（sessionmaker）
│   │   └── init_db.py            # 导入全部 app.models 并执行 Base.metadata.create_all
│   ├── middleware/               # 中间件
│   │   └── request_timer.py      # 请求耗时记录
│   ├── models/                   # SQLAlchemy ORM 模型（共 19 张表模型）
│   │   ├── user.py / role.py / menu.py / function.py / component.py / favorite.py
│   │   ├── organization.py / position.py / job.py / group.py
│   │   ├── user_role.py / role_menu.py / role_function.py / role_component.py
│   │   ├── role_repo.py          # 角色-CICD 项目范围关联
│   │   ├── role_collection.py    # 角色-RAG 知识库集合范围关联
│   │   ├── user_grant.py         # 用户级单独授权（只加不减 allow-only）
│   │   ├── user_organization.py  # 用户-组织关系
│   │   └── user_job.py           # 用户-职位关系
│   ├── schemas/                  # Pydantic v2 请求/响应 Schema（含统一 ResponseModel）
│   └── utils/                    # 工具函数
├── docs/                         # 本仓库参考文档（configuration.md / errors.md / schema.md）
├── migrations/                   # Alembic 数据库历史迁移（18 步迁移链）
│   ├── env.py
│   └── versions/
│       ├── a0d862cc3361_init.py
│       ├── 230963af0176_function_add_uri.py
│       ├── 49fc84cf0e3e_function_model_change.py
│       ├── a601bfea69c7_菜单移除group关联关系.py
│       └── ...
├── scripts/
│   ├── fix_readonly_role.py      # 只读角色修复脚本
│   └── reset_password.py         # 交互式重置指定用户口令并恢复启用状态
├── tests/                        # pytest 测试套件（8 个测试文件 / 122 个测试函数）
├── conftest.py                   # pytest 引导（硬锁 zebra_rbac_test 测试库、表级隔离）
├── pyproject.toml                # 项目元数据与 Python 版本约束（>=3.11,<3.13）
├── requirements.txt              # Python 依赖清单
├── .env.example                  # 环境变量模板（复制为 .env 使用）
├── start.sh                      # 带 Nacos 默认环境变量的启动脚本
├── init_db.py                    # 独立建表脚本（调用 app.db.init_db.init_db）
├── create_admin.py               # 首次部署交互式创建 admin 账号
├── create_initial_data.py        # 早期历史种子脚本（新库启动走 lifespan 自动初始化即可）
├── LICENSE / NOTICE              # Apache-2.0 开源协议与署名
└── README.md / README.en.md      # 中英文项目文档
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

### 📁 资源级权限（项目与知识库集合）

在三级权限之上，再加一层「资源级」授权：**角色分配到 CI/CD 项目与 RAG 知识库集合，用户只能看到被显式授权的资源**。

| 表 | 作用 |
|---|---|
| `role_repos` | 角色 ↔ CI/CD 项目（只存 `repo_id`，项目实体位于 `zebra_cicd` 库，不建跨库外键） |
| `role_collections` | 角色 ↔ RAG 知识库集合（只存 `collection_id`，与项目范围语义一致） |
| `user_grants` | 用户级单独授权（支持 `repo` / `function` / `menu` / `component` / `collection`），**只加不减（allow-only，不支持负向拒绝规则）** |

口径：
- **默认拒绝** —— 没分配任何项目/集合的普通账号看不到任何项目/集合（`all = false` 且 `data = []`，与常见 PaaS 相反，有意为之）。
- 网关按「角色资源 ∪ 用户授权」求并集（分别通过 `X-Allowed-Repos` / `X-Allowed-Collections` 传给下游），再与功能点权限求交集，两者都过才放行。
- `user_grants` 刻意不做负向拒绝（deny）：一旦存在「角色允许但个人拒绝」的相消规则，每次排查 403 都要拆两层冲突；要收窄某人权限，直接赋予更小角色即可。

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

ZebraRBAC 与 [ZebraGateway](https://github.com/ZebraOps/zebra-gateway) 双向配合：网关向 RBAC 拉取授权快照，RBAC 在任何权限写操作成功后主动通知网关清空缓存。

### 🛡️ `GET /api/authorization`

网关鉴权接口，返回统一 `ResponseModel` 信封包装的当前用户完整权限与资源范围数据：

```json
{
  "code": 200,
  "message": "获取用户权限信息成功",
  "data": {
    "userId": 7,
    "userName": "alice",
    "email": "alice@example.com",
    "nickName": "Alice",
    "avatar": null,
    "roles": {"all": false, "data": ["ops"]},
    "menus": {"all": false, "data": {"/permission": true, "/permission/menus": true}},
    "permissions": {
      "all": false,
      "functions": [
        {"method": "GET", "uri": "/rbac/users"},
        {"method": "PUT", "uri": "/rbac/users/{id}"}
      ],
      "components": {"orgAddBtn": true},
      "component_labels": {"orgAddBtn": "新增组织"}
    },
    "projects": {"all": false, "data": [3, 5]},
    "collections": {"all": false, "data": [11]},
    "grants": {"repo": [], "function": [], "menu": [], "component": [], "collection": []}
  }
}
```

- `all = true` 表示超级管理员（该维度不限），网关直接放行并向下游传 `*`
- `permissions.functions` 用于网关层 API 级别鉴权（URI 存储为网关对外路径，如 `"/rbac/users"`）
- `menus` 和 `permissions.components`（含 `component_labels` 中文说明）用于前端动态渲染与个人中心展示
- `projects` / `collections` 为合并 `role_repos` / `role_collections` 与 `user_grants` 后的资源 ID 列表；`grants` 保留用户级单独授权的原始 ID，方便追溯权限来源

### 🔄 写后自动失效网关权限缓存

`app/main.py` 中的 `invalidate_auth_cache_after_write` 中间件会在每次 `POST` / `PUT` / `PATCH` / `DELETE` 请求成功（状态码 `< 400`，排除 `/access-token`、`/refresh-token`、`/swagger-token`）后，通过 `app/core/authcache.py` 携带请求头 `X-Internal-Token: $ZEBRA_INTERNAL_TOKEN` 异步调用网关 `POST {ZEBRA_GATEWAY_URL}/__internal/purge-auth-cache`（`ZEBRA_GATEWAY_URL` 默认 `http://127.0.0.1:4121`），使角色、功能点、资源范围变更立即生效，无需干等网关 `CacheTTL` 到期。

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

| 前缀 / 路径               | 说明                                                                 |
| ------------------------- | -------------------------------------------------------------------- |
| `GET /health`             | 服务健康检查（无需鉴权）                                             |
| `GET /metrics`            | Prometheus 指标端点（代码中无 IP 过滤与鉴权，须仅限本机/内网访问）   |
| `/api/login`              | 登录 / Token 刷新 / Swagger 登录                                     |
| `/api/users`              | 用户管理（含 `/{id}/roles`、`/{id}/job`、`/{id}/grants`、`/me/password`、`/me/avatar`） |
| `/api/roles`              | 角色管理（含菜单/功能/组件及 `/{id}/repos` 项目范围绑定）            |
| `/api/menus`              | 菜单管理                                                             |
| `/api/functions`          | 功能权限管理                                                         |
| `/api/components`         | 组件权限管理                                                         |
| `/api/favorites`          | 用户菜单快捷收藏管理                                                 |
| `/api/groups`             | 用户组管理                                                           |
| `/api/organizations`      | 组织（部门树）管理                                                   |
| `/api/positions`          | 岗位管理                                                             |
| `/api/jobs`               | 职位管理                                                             |
| `/api/user-organizations` | 用户-组织关系                                                        |
| `/api/authorization`      | 网关鉴权接口                                                         |
| `/api/route`              | 前端动态路由                                                         |

> `PUT /api/users/{id}/grants` **仅覆盖请求体中出现的 `target_type`**，未传入的类型保持原样，避免前端单标签页保存时误清空其余四类授权。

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

- 需要 **Python 3.11–3.12**（`pyproject.toml` 要求 `>=3.11,<3.13`，推荐使用虚拟环境 `venv`）
- 使用 **PostgreSQL 16** 数据库（同步驱动 `postgresql+psycopg2`），需提前创建空数据库 `zebra_rbac`
- 连接字符串格式：`postgresql+psycopg2://user:pass@host:port/db`（由 `PG_SERVER`、`PG_USER`、`PG_PASSWORD`、`PG_DB` 自动拼接）
- **`SECRET_KEY` 必须与 [ZebraGateway](https://github.com/ZebraOps/zebra-gateway) 的 `JWTSecret` 保持一致**，否则网关无法验证 Token
- 生产环境请通过环境变量注入密钥和数据库口令，切勿提交真实 `.env`
- 配套前端 [ZebraAdmin](https://github.com/ZebraOps/zebra-admin)，所有外部业务请求通过 [ZebraGateway](https://github.com/ZebraOps/zebra-gateway) 代理
- 首次启动服务时 FastAPI `lifespan`（或手动运行 `python init_db.py`）会自动建表；**若库中尚无 `admin` 用户，`init_system()` 会创建初始口令为 `admin` 的兜底超管账号**——生产/共享环境请在首次启动前执行 `python init_db.py && python create_admin.py` 交互设置强口令，或在首次启动后立即执行 `python scripts/reset_password.py admin` 修改口令（终端输入不回显）

---

## ☑️ 待办事项

- [ ] 权限校验中间件优化，支持更细粒度的规则配置
- [ ] 支持 OAuth2/SAML 等第三方认证方式
- [ ] 权限操作审计日志功能
- [ ] 完善复杂组合场景的测试覆盖率
- [ ] 性能优化与缓存机制
- [ ] 集成 CI/CD 流程
- [x] 提供英文文档（`README.en.md`）

---

## 📈 可观测性（Prometheus 指标）

`GET /metrics` 暴露 Prometheus 文本格式指标。**注意：代码内对 `/metrics` 未加鉴权或源 IP 过滤**，安全性依赖 Uvicorn 仅绑定 `127.0.0.1:4122`（或容器内网隔离）且网关白名单不对外转发 `/metrics`，请勿将该端口直接暴露到公网。

- `zebra_http_requests_total{service,method,route,status}` —— `route` 为**路由模板**（如 `/api/users/{id}`），未匹配记 `__unmatched__`；绝不把带业务 ID 的真实路径写入标签，防止基数爆炸
- `zebra_http_request_duration_seconds{service,method,route}` —— 请求耗时 Histogram（`/metrics` 自身抓取不计入指标）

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

运行测试（仓库根目录，需本地/测试 PostgreSQL 可达）：

```bash
export PG_SERVER=127.0.0.1:5432
export PG_USER=postgres
export PG_PASSWORD=your_password
pytest -q            # 122 个测试函数 / 8 个测试文件
```

- **122 个测试函数 / 8 个测试文件**（`test_auth.py`、`test_favorites.py`、`test_organizations.py`、`test_regressions_r3_r4_r5.py`、`test_regressions_r6_r7.py`、`test_roles.py`、`test_users.py`、`test_users_default_role.py`），覆盖用户/默认角色/角色/菜单/功能点/组件/收藏/组织 CRUD、JWT 签发与刷新、权限路由树构建、资源范围与 R3–R7 历史缺陷回归。
- **测试库硬隔离（`conftest.py`）**：在导入任何 `app.*` 模块前自动清除 `NACOS_SERVER_ADDR` 并将 `PG_DB` 硬锁定为 `zebra_rbac_test`（导入后二次校验 `settings.PG_DB`、`SQLALCHEMY_DATABASE_URI` 与 `engine.url.database`，不匹配直接 `pytest.exit` 中止，绝不触碰生产库）；每个用例间执行 `TRUNCATE ... RESTART IDENTITY CASCADE`，运行时临时将 bcrypt 轮数降为 4 加速执行。
- 另有三条平台级联调守护：① [zebra-agent](https://github.com/ZebraOps/zebra-agent) 中 `agent_api/provision_agent_user.py` 的最小权限账号负向校验（未授权写接口返回 403 而非 200）；② 网关鉴权与写后清缓存链路联调；③ 每日自检的权限矩阵断言。

## ⚠️ 已知限制

- **本仓测试以单服务 API 与回归为主**，网关↔RBAC 跨服务鉴权链路依赖平台级自检守护。
- **权限点靠手工或同步登记**：新增后端接口若未登记 `functions` 记录，网关按「无权限点 = 拒绝」返回 403；安全但首次排查需留意。
- **岗位与组织不参与鉴权**：`positions` / `user_organizations` 目前仅作人事维度展示。
- **`user_grants` 只加不减（allow-only）**：不支持负向排除某条角色权限；若需收窄权限请调整用户所属角色。
- **Nacos 是可选依赖**：默认不启用，不接也能直接靠 `.env` / 环境变量运行。
- **Alembic 迁移链（18 步）源自早期迁移历史**：在全新空库上初始化请直接启动服务（`lifespan`）或运行 `python init_db.py`，无需跑 `alembic upgrade head`。

---

## 🔐 凭据与配置

本仓库**不含任何真实凭据**：

- `.env` 已加入 `.gitignore`，仓库内仅保留 `.env.example` 模板。
- 本地开发时执行 `cp .env.example .env` 并填入自己的数据库口令与 `SECRET_KEY`。

| 变量 | 用途 |
|---|---|
| `SECRET_KEY` | JWT 签名密钥（RBAC 是签发方，ZebraGateway `ZEBRA_GW_APP_JWTSECRET` 等验签方须与之一致） |
| `PG_SERVER` / `PG_USER` / `PG_PASSWORD` / `PG_DB` | PostgreSQL 16 连接参数（默认库名 `zebra_rbac`） |
| `ZEBRA_INTERNAL_TOKEN` | 内部共享令牌：用于向控制面拉取 `platform_config` 热配置，以及向网关触发权限缓存清空 |
| `ZEBRA_GATEWAY_URL` | 网关内部地址（默认 `http://127.0.0.1:4121`），供写操作后调用 `POST /__internal/purge-auth-cache` |
| `NACOS_*` | 可选 Nacos 配置中心与服务注册参数（不设置 `NACOS_SERVER_ADDR` 则禁用） |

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

- 本仓库参考文档：[docs/configuration.md](./docs/configuration.md)（配置项）、[docs/errors.md](./docs/errors.md)（错误码）、[docs/schema.md](./docs/schema.md)（表结构）
- 平台架构、AI Native 设计、运维手册、路线图：[ZebraAgent/docs](https://github.com/ZebraOps/zebra-agent/tree/main/docs)（ARCHITECTURE / AI-NATIVE / OPERATIONS / ROADMAP）
- 项目门面与一键演示栈：[zebraops](https://github.com/ZebraOps/zebraops)
