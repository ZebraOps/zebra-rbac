<div align="center">
  <h1>Zebra-RBAC</h1>
  <span><a href="./README.md">中文</a> | English</span>
  <br/><br/>
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white" />
  <img src="https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white" />
  <img src="https://img.shields.io/badge/SQLAlchemy-2.0-CC2927?logo=sqlalchemy&logoColor=white" />
  <img src="https://img.shields.io/badge/JWT-HS256-000000?logo=jsonwebtokens&logoColor=white" />
  <img src="https://img.shields.io/badge/License-Apache%202.0-blue" />
</div>

> Part of [ZebraOps](https://github.com/ZebraOps/zebraops) — the platform's identity and permission centre.

---

<!-- zebra-platform-map: identical in all 11 repos; change one, change them all -->
> **ZebraOps platform map (11 public repos, Apache-2.0).** Website <https://zops.org.cn> · Docs <https://zops.org.cn/docs> · One-command full demo: [zebraops](https://github.com/ZebraOps/zebraops) (source: [ZebraDemo](https://github.com/ZebraOps/zebra-demo))

| Repo / Service | Responsibility | Port |
| --- | --- | --- |
| [ZebraGateway](https://github.com/ZebraOps/zebra-gateway) | Single entry: JWT auth, dynamic routes, allowlist, access log | 4121 |
| [**ZebraRBAC**](https://github.com/ZebraOps/zebra-rbac) | Users, departments, roles, permission points, menu tree | 4122 |
| [ZebraCICD](https://github.com/ZebraOps/zebra-cicd) | Applications, builds, releases, K8s clusters and hosts | 4123 |
| [ZebraRAG](https://github.com/ZebraOps/zebra-rag) | Knowledge base, chunking, retrieval, evaluation | 4124 |
| [ZebraAgent](https://github.com/ZebraOps/zebra-agent) | Agent control plane, MCP tool surface, XiaoMa assistant | 4125 / 4126 |
| [ZebraAlert](https://github.com/ZebraOps/zebra-alert) | Alert ingest, normalize, noise control, on-call, incidents | 4127 |
| [ZebraJob](https://github.com/ZebraOps/zebra-job) | Scheduler kernel, multi-step orchestration, approvals, retries | 4128 |
| [ZebraAdmin](https://github.com/ZebraOps/zebra-admin) | Web console (React, the only frontend) | 4120 |
| [ZebraWeb](https://github.com/ZebraOps/zebra-web) | Public website & system docs (static multi-page, bilingual) | — |
| [ZebraDemo](https://github.com/ZebraOps/zebra-demo) | One-command demo stack source (13 containers, seed, acceptance) | 8080 (demo) |
| [zebraops](https://github.com/ZebraOps/zebraops) | Project front door, operations & governance docs, synced demo stack | — |

## 📖 Project Introduction

**Zebra-RBAC** is a versatile permission management microservice designed for multi-application scenarios. It provides comprehensive user, role, permission, and group management capabilities with flexible APIs, well-structured data models, and built-in JWT authentication mechanisms. Seamlessly integrate it into your Python/FastAPI projects.

> Project Repository: [https://github.com/ZebraOps/zebra-rbac](https://github.com/ZebraOps/zebra-rbac)

---

## ✨ Core Features

- 🎯 **Three-Level Permission Model** — Menu permissions (page visibility) + Function permissions (API endpoints) + Component permissions (buttons/elements)
- 🔐 **JWT Authentication** — HS256 algorithm, automatic token generation & validation, seamless integration with ZebraGateway
- 🌳 **Tree-structured Menus & Favorites** — Unlimited nested menu hierarchy, frontend dynamic route generation, and per-user menu shortcuts (`/api/favorites`)
- 🏢 **Organization Structure** — Multi-dimensional management (departments/positions/jobs), support user multi-organization membership
- 🚀 **ASGI Web + Sync SQLAlchemy 2.0** — FastAPI (ASGI) paired with SQLAlchemy 2.0 synchronous `Session` (`sessionmaker` + `psycopg2-binary`)
- 📋 **RESTful API** — Unified `{code, message, data}` response envelope, auto-validation, Swagger/ReDoc documentation
- 🔄 **Auto Schema Init & Migrations** — FastAPI `lifespan` (or `init_db.py`) creates all ORM tables automatically, alongside an 18-revision Alembic migration history
- 🛡️ **Gateway Integration & Cache Purge** — Serves `/api/authorization` for ZebraGateway and automatically triggers `POST /__internal/purge-auth-cache` after permission writes
- 🗂️ **Resource-level scoping** — `role_repos` / `role_collections` bind roles to CI/CD projects and RAG collections; `user_grants` adds **allow-only** per-user exceptions (no deny rules, by design)
- ⚙️ **Hot-reloadable policy** — password minimum length and access-token lifetime come from platform config (30 s TTL, falls back to code defaults)
- 🧪 **Test suite** — 122 pytest cases across 8 test files against a hard-locked `zebra_rbac_test` database
- ⚡ **High Extensibility** — Modular design (CRUD/Schemas/Models separation), easy for secondary development

---

## 🛠️ Tech Stack

| Category           | Technology / Version                                                                             |
| ------------------ | ------------------------------------------------------------------------------------------------ |
| **Language**       | Python 3.11–3.12 (`pyproject.toml` requires `>=3.11,<3.13`)                                      |
| **Web Framework**  | [FastAPI](https://fastapi.tiangolo.com/) 0.115 (ASGI framework)                                  |
| **ORM**            | [SQLAlchemy](https://www.sqlalchemy.org/) 2.0 (synchronous `Session` / `sessionmaker`)           |
| **Database Driver**| [psycopg2-binary](https://www.psycopg.org/) 2.9.10 (PostgreSQL synchronous driver)               |
| **Database**       | PostgreSQL 16 (`zebra_rbac` database)                                                            |
| **Data Validation**| [Pydantic](https://docs.pydantic.dev/) v2 + pydantic-settings 2.8                                |
| **DB Migration**   | [Alembic](https://alembic.sqlalchemy.org/) 1.15 (18-revision migration chain)                    |
| **Authentication** | JWT (HS256 algorithm), [python-jose](https://python-jose.readthedocs.io/) + [passlib](https://passlib.readthedocs.io/) |
| **ASGI Server**    | [Uvicorn](https://www.uvicorn.org/) 0.34 (production: Gunicorn + Uvicorn workers recommended)    |
| **Config Center**  | Nacos 3.x (optional, disabled by default; `nacos-sdk-python` 3.2.0 + YAML config loading)        |
| **Dependency Mgmt**| pip + requirements.txt / `pyproject.toml` (virtual environment recommended)                      |

---

## 🧭 Where ZebraRBAC Sits in ZebraOps

The platform has **eight platform services** (console + gateway + six backend services). If each backend implemented its own authorisation, "system A lets me delete,
system B doesn't" becomes normal. ZebraRBAC collapses authorisation into three layers:

```
user ──< group >── role ──< permission point (Function) ──< menu / component
 │
 └── organisation / position / job (HR dimension, decoupled from authorisation)
```

- **The permission point is the only security boundary**: `method + uri`, where `uri` supports `{id}`
  templates and the gateway matches real paths with the same template.
- **Menu/component permissions only control frontend visibility** — they are not a security boundary.
- **The gateway asks on every request** (results cached for `CacheTTL` seconds). If ZebraRBAC is down,
  the gateway denies — it never fails open.

**How the AI layer plugs in**: the assistant does not touch the database directly; it calls the gateway
over MCP, and the gateway authenticates here. `agent-mcp` is a dedicated least-privilege account
(read-only business access plus `agent:read` / `agent:incident:write`, **no approval rights**); negative
calls must return 403.

---

## ⚡ Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/ZebraOps/zebra-rbac.git
cd zebra-rbac
```

### 2. Install Dependencies

Create a virtual environment (Python 3.11–3.12 recommended):

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate.bat # Windows

pip install -r requirements.txt
```

### 3. Environment Configuration

Copy `.env.example` to `.env` and fill in your PostgreSQL credentials (pre-create an empty `zebra_rbac` database):

```bash
cp .env.example .env
```

```env
PG_SERVER=127.0.0.1:5432
PG_USER=zebra
PG_PASSWORD=CHANGE_ME
PG_DB=zebra_rbac
SECRET_KEY=change-me-in-production

# Optional: Gateway cache invalidation & platform hot-config
# ZEBRA_GATEWAY_URL=http://127.0.0.1:4121
# ZEBRA_INTERNAL_TOKEN=your_shared_internal_token

# Optional: Nacos config center / service registration (disabled by default)
# NACOS_SERVER_ADDR=localhost:8848
# NACOS_NAMESPACE=
# NACOS_USERNAME=nacos
# NACOS_PASSWORD=nacos
```

> `SECRET_KEY` must match [ZebraGateway](https://github.com/ZebraOps/zebra-gateway)'s `ZEBRA_GW_APP_JWTSECRET`.

### 4. Database & Admin Initialization

**On a fresh PostgreSQL database, do NOT run `alembic upgrade head` or legacy `create_initial_data.py`** (`alembic.ini` carries historical migration settings and is not needed to bootstrap a clean schema):

- Starting `uvicorn app.main:app` automatically runs `init_system()` inside FastAPI's `lifespan`, which calls `Base.metadata.create_all` to create all ORM tables and seed baseline records (or run `python init_db.py` beforehand to create the tables explicitly).
- **Default `admin` password warning**: on first startup, if no `admin` user exists yet, `init_system()` (`app/core/init_handler.py`) creates a fallback `admin` superuser with initial password **`admin`**. In any non-dev environment, either:
  1. Run `python init_db.py && python create_admin.py` **before** first startup to set a strong interactive password, **or**
  2. Run `python scripts/reset_password.py admin` **immediately after** first startup to replace the fallback password.

### 5. Start the Service

For standalone local runs (Nacos disabled by default):

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 4122
```

If you run a local Nacos server, you can use `./start.sh` (which prefers `venv/bin/python`, exports `NACOS_SERVER_ADDR=localhost:8848`, and starts Uvicorn on `127.0.0.1:4122`; if Nacos is unreachable or `zebra-rbac.yaml` is absent, the service falls back to `.env` and built-in defaults).

---

## 🔧 Nacos Integration (Optional, Disabled by Default)

ZebraRBAC optionally integrates with Nacos 3.x for centralized configuration and service registration. When `NACOS_SERVER_ADDR` is unset, Nacos is skipped completely.

### Behavior When Enabled

- Attempts to load `zebra-rbac.yaml` from Nacos (falls back cleanly to environment variables and `.env` if Nacos is unavailable or the data ID does not exist — pre-importing `zebra-rbac.yaml` is optional)
- Registers ephemeral instance `zebra-rbac` on startup and deregisters on shutdown

### Default Nacos Endpoints (when `NACOS_SERVER_ADDR` or `./start.sh` is used)

- Console: `http://localhost:8080`
- Service connection address: `localhost:8848` (empty `NACOS_NAMESPACE` uses `public`)
- Default credentials: `nacos / nacos`

---

## 🔗 API Documentation

After starting the service, access the following URLs to view API documentation:

- **Swagger UI**: [http://localhost:4122/docs](http://localhost:4122/docs)
- **ReDoc**: [http://localhost:4122/redoc](http://localhost:4122/redoc)

### Recent behaviour changes (2026-11)

| Endpoint | Change | Impact |
|---|---|---|
| `POST /api/login/refresh-token` | Fixed: `verify_token` referenced a non-existent `settings.JWT_ALGORITHM`, so every token raised `AttributeError` → permanent 500 | Tokens can finally be refreshed; invalid tokens now return 401 instead of 500 |
| `GET /api/users/{user_id}/job` | Fixed: the handler read a non-existent `user.job` → permanent 500. It now reads `user.user_jobs` and returns a list | **The response body changed from one object to an array**; a user with no position still gets a 404 ("user has no position assigned") |
| `GET /api/users` (list) | Fixed: `UserInDB.email` was `EmailStr`, so a single malformed address in the table (e.g. the service account `svc-alert@local`) raised `ResponseValidationError` → the whole page 500'd | The **output** model widened `email` to `str`; **writes still go through `EmailStr`**. Lesson: one dirty row must not make the user list unreadable |
| Service-account emails | New service accounts must use a valid address (`svc-x@example.com`). Historical invalid values have been fixed | The self-checks (permission matrix / critical paths) all depend on `GET /users`; a 500 there turns three checks red at once |

If a client parsed `/users/{id}/job` as an object, it must switch to an array (ZebraAdmin does not call
this endpoint today).

---

## 🌳 Directory Structure

```
zebra-rbac/
├── app/
│   ├── main.py                   # FastAPI entry (lifespan auto-init, gateway cache-purge middleware, /health)
│   ├── metrics.py                # Prometheus middleware & GET /metrics endpoint
│   ├── api/                      # API route definitions
│   │   ├── dependencies.py       # Dependency injection (JWT auth, current active user)
│   │   └── v1/
│   │       ├── router.py         # Route registration (aggregates all v1 endpoints)
│   │       └── endpoints/        # Module API endpoints
│   │           ├── login.py             # Login / Token refresh / Swagger token
│   │           ├── users.py             # User CRUD, roles/job lookup, self password/avatar, user grants
│   │           ├── roles.py             # Role CRUD, menu/function/component/repo/collection bindings
│   │           ├── menus.py             # Menu CRUD (tree hierarchy)
│   │           ├── functions.py         # Function permissions CRUD (Method + URI)
│   │           ├── components.py        # Component permissions CRUD (buttons/elements)
│   │           ├── favorites.py         # Per-user menu shortcuts (/api/favorites)
│   │           ├── groups.py            # User group CRUD
│   │           ├── organizations.py     # Organization CRUD (department tree)
│   │           ├── positions.py         # Position CRUD
│   │           ├── jobs.py              # Job CRUD
│   │           ├── user_organizations.py# User-organization relation
│   │           ├── authorization.py     # ⚡ Gateway auth endpoint (returns full permissions & scopes)
│   │           └── route.py             # ⚡ Frontend dynamic routes endpoint (menu tree)
│   ├── core/                     # Core configuration & infrastructure
│   │   ├── authcache.py          # Async POST /__internal/purge-auth-cache notifier on RBAC writes
│   │   ├── config.py             # pydantic-settings config (env / .env / optional Nacos)
│   │   ├── config_loader.py      # Nacos YAML config loader
│   │   ├── dependencies.py       # FastAPI dependency helpers
│   │   ├── init_handler.py       # System initialization (create tables, fallback admin & seed data)
│   │   ├── nacos_client.py       # Nacos SDK client wrapper
│   │   ├── pagination.py         # Pagination helpers
│   │   ├── platform_config.py    # Hot-reloaded platform settings client (30 s TTL, fallback defaults)
│   │   └── security.py           # JWT encode/decode, bcrypt password hashing
│   ├── crud/                     # Data access layer (synchronous Session CRUD)
│   ├── db/                       # Database configuration
│   │   ├── session.py            # SQLAlchemy 2.0 synchronous Engine & SessionLocal (sessionmaker)
│   │   └── init_db.py            # Imports app.models and runs Base.metadata.create_all
│   ├── middleware/               # Middleware
│   │   └── request_timer.py      # Request duration logging
│   ├── models/                   # SQLAlchemy ORM models (19 tables)
│   │   ├── user.py / role.py / menu.py / function.py / component.py / favorite.py
│   │   ├── organization.py / position.py / job.py / group.py
│   │   ├── user_role.py / role_menu.py / role_function.py / role_component.py
│   │   ├── role_repo.py          # Role-project (CICD resource scope)
│   │   ├── role_collection.py    # Role-RAG collection scope
│   │   ├── user_grant.py         # Per-user allow-only grants
│   │   ├── user_organization.py  # User-organization relation
│   │   └── user_job.py           # User-job relation
│   ├── schemas/                  # Pydantic v2 request/response schemas (incl. ResponseModel)
│   └── utils/                    # Utility functions
├── docs/                         # Repo reference docs (configuration.md / errors.md / schema.md)
├── migrations/                   # Alembic database migrations (18-revision chain)
│   ├── env.py                    # Alembic environment config
│   └── versions/                 # Migration version files
│       ├── a0d862cc3361_init.py
│       ├── 230963af0176_function_add_uri.py
│       ├── 49fc84cf0e3e_function_model_change.py
│       ├── a601bfea69c7_菜单移除group关联关系.py
│       └── ...
├── scripts/
│   ├── fix_readonly_role.py      # Read-only role repair utility
│   └── reset_password.py         # Interactive password reset & account re-enable CLI
├── tests/                        # pytest suite (8 test files / 122 tests)
├── conftest.py                   # pytest bootstrap (env before app import, zebra_rbac_test hard lock)
├── pyproject.toml                # Project metadata & Python constraint (>=3.11,<3.13)
├── pytest.ini                    # pytest settings (testpaths, pythonpath)
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment variable template (copy to .env)
├── start.sh                      # Startup script exporting Nacos defaults
├── init_db.py                    # Standalone table-creation script
├── create_admin.py               # Interactive admin creation script (run before first startup)
├── create_initial_data.py        # Legacy seed script (superseded by lifespan init_system)
├── LICENSE / NOTICE              # Apache License 2.0 & attribution notice
└── README.md / README.en.md      # Bilingual project documentation
```

---

## 📋 Functional Modules

### 👤 User Management

- User creation, update, deletion, status management
- User-role binding, user-organization association
- User grouping

### 🎭 Role Management

- Role creation, update, deletion
- Role binding to menu permissions, function permissions, component permissions

### 🔐 Three-Level Permission Model

| Level                  | Description                              | Association Table | Used By           |
| ---------------------- | ---------------------------------------- | ----------------- | ----------------- |
| Menu Permission        | Control frontend page/menu visibility (tree hierarchy) | `role_menus`      | Frontend dynamic routes |
| Function Permission    | Control API endpoint access (Method + URI) | `role_functions`  | ZebraGateway auth |
| Component Permission   | Control frontend button/element visibility | `role_components` | Frontend component control |

### 🏢 Organization Management

- Organization (department) tree structure
- Position, job management
- User-organization-position-job association

### 📁 Project-level permissions

On top of the three levels, one more **resource-level** scope: roles are bound to projects
(`zebra_cicd.repos`) and knowledge-base collections, so a user only sees what has been granted.

| Table | Purpose |
|---|---|
| `role_repos` | role ↔ project (multi-to-many, stores `repo_id` only — the project lives in the CICD database, so no cross-database FK) |
| `role_collections` | role ↔ RAG collection, same idea |
| `user_grants` | per-user extra grant (`repo` / `function` / `menu` / `component` / `collection`), **allow-only** |

Rules of thumb:

- **Default deny** — an account with no project assignment sees no projects (intentionally the opposite
  of most PaaS products).
- The gateway unions "role projects ∪ user grants", then intersects with function permissions; both must
  pass.
- `user_grants` has no deny rule on purpose: once "the role allows it but this user is denied" exists,
  every 403 investigation turns into untangling two canceling layers. To narrow someone, give them a
  smaller role.

### ⚙️ Platform configuration (`platform_config`, 30 s hot reload)

Two policies that used to be hard-coded are now platform settings:

| Key | Default | Applies to |
|---|---|---|
| `rbac.password.min_length` | 6 | password check in `POST /rbac/users/me/password` (service-local `POST /api/users/me/password`) |
| `rbac.access_token_expire_minutes` | 11520 (8 days) | token lifetime at login |

Implementation: `app/core/platform_config.py` — 30 s TTL cache, falls back to the default on any error,
never blocks login or password change. Without `ZEBRA_INTERNAL_TOKEN` it silently uses the defaults
(no error), which is the first thing to check when "I changed the setting and nothing happened".

---

## 🛡️ Gateway Integration

ZebraRBAC integrates bidirectionally with [ZebraGateway](https://github.com/ZebraOps/zebra-gateway): the gateway queries RBAC for authorization snapshots, and RBAC actively purges the gateway cache whenever permissions change.

### 🔐 `GET /api/authorization`

Gateway authentication endpoint, returns the complete permission payload for the current user:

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
      "component_labels": {"orgAddBtn": "Add organisation"}
    },
    "projects":    {"all": false, "data": [3, 5]},
    "collections": {"all": false, "data": [11]},
    "grants": {"repo": [], "function": [], "menu": [], "component": [], "collection": []}
  }
}
```

- `all = true` in any block means that block is unrestricted (super admin); the gateway allows everything
- `permissions.functions` drives API-level authorisation at the gateway layer (URIs are stored with their gateway prefix, e.g. `"/rbac/users"`)
- `projects` / `collections` are resource scopes: `role_repos` ∪ `role_collections` ∪ per-user grants.
  `all = false` with an empty list means **no access at all** (default-deny, deliberately the opposite of
  most PaaS products)
- `grants` exposes the raw user-level grant ids so "where did this permission come from?" can be answered

### 🔄 Automatic Gateway Auth-Cache Invalidation

After any successful `POST` / `PUT` / `PATCH` / `DELETE` request (`status < 400`, excluding `/access-token`, `/refresh-token`, `/swagger-token`), the `invalidate_auth_cache_after_write` middleware (`app/main.py` + `app/core/authcache.py`) calls `POST {ZEBRA_GATEWAY_URL}/__internal/purge-auth-cache` (default `http://127.0.0.1:4121`) with `X-Internal-Token: $ZEBRA_INTERNAL_TOKEN` so permission updates take effect immediately without waiting for `CacheTTL` expiry.

### 🗺️ `GET /api/route/getUserRoutes`

Frontend dynamic route endpoint, returns visible menu tree for current user:

```json
[
  {
    "name": "permission",
    "path": "/permission",
    "meta": {"title": "Permission Management", "icon": "carbon:user-role", "order": 3, "i18nKey": "route.permission"},
    "children": [...]
  }
]
```

- Automatically completes ancestor menus (if child menu has permission, parent menu auto-visible)
- Frontend generates routes and sidebar dynamically based on this

---

## 📋 API Route Overview

| Prefix / Path             | Description               |
| ------------------------- | ------------------------- |
| `GET /health`             | Health check (unauthenticated) |
| `GET /metrics`            | Prometheus metrics (no IP filter or auth in code — keep port `4122` internal/loopback only) |
| `/api/login`              | Login / Token refresh / Swagger token |
| `/api/users`              | User management (includes `/{id}/roles`, `/{id}/job`, `/{id}/grants`, `/me/password`, `/me/avatar`) |
| `/api/roles`              | Role management (includes `/{id}/repos` for project scoping) |
| `/api/menus`              | Menu management           |
| `/api/functions`          | Function permission mgmt  |
| `/api/components`         | Component permission mgmt |
| `/api/favorites`          | Per-user menu favorites / shortcuts |
| `/api/groups`             | User group management     |
| `/api/organizations`      | Organization management   |
| `/api/positions`          | Position management       |
| `/api/jobs`               | Job management            |
| `/api/user-organizations` | User-organization relation|
| `/api/authorization`      | Gateway auth endpoint     |
| `/api/route`              | Frontend dynamic routes   |

The service is mounted under `/api` (`app.include_router(api_router, prefix="/api")`), so through the
gateway the same paths appear as `/rbac/...`.

`PUT /api/users/{id}/grants` overwrites **only the `target_type` present in the body** — untouched types
keep their rows, otherwise editing one tab in the UI would wipe the other four.

---

## 📝 Usage Examples

### 1. 🔑 Login and Get Token

```bash
curl -X POST http://localhost:4122/api/login/access-token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=<YOUR_ADMIN_PASSWORD>"
```

### 2. 🔐 Get Current User Permissions (Gateway Auth Endpoint)

```bash
curl http://localhost:4122/api/authorization \
  -H "Authorization: Bearer <your_jwt_token>"
```

### 3. 🗂️ Get User Dynamic Menu

```bash
curl http://localhost:4122/api/route/getUserRoutes \
  -H "Authorization: Bearer <your_jwt_token>"
```

For detailed API documentation, visit the `/docs` endpoint.

---

## 🧭 Relationship with Other Zebra Services

```
ZebraAdmin (React 19)         ← Frontend management interface
    │  Ant Design 5 + TailwindCSS 4
    │  Three-level permissions: Dynamic menu + Component permissions
    │
    │  HTTP (all requests through gateway)
    ▼
ZebraGateway (Go + Gin)       ← API Gateway
    │  JWT validation + Function permission check
    │  Dynamic route hot-reload
    │  Calls ZebraRBAC for permissions
    │
    ├──► ZebraRBAC (This Project)     ← Permission Management Center
    │    Python 3.12 + FastAPI 0.115
    │    Provides two key endpoints:
    │      • /api/authorization     ← Gateway auth (returns full permissions)
    │      • /api/route/getUserRoutes ← Frontend dynamic routes (menu tree)
    │
    ├──► ZebraCICD (Go)           ← CI/CD Management
    │
    └──► Other backend services    ← Business services
    ├── PostgreSQL 16          ← Data persistence (6 business databases)
    │   ├── zebra_rbac         ← Permission data
    │   ├── zebra_gateway      ← Route config
    │   └── zebra_{cicd,rag,alert,job}
    ├── GitLab CE 18.5
    ├── Jenkins 2.506
    └── Harbor 2.13
```

### Three-Level Permission Model Details

| Level                  | Description                              | Storage Table     | Validation Point   | Frontend Usage               |
| ---------------------- | ---------------------------------------- | ----------------- | ------------------ | ---------------------------- |
| **Menu Permission**    | Control page/menu visibility (tree)      | `role_menus`      | ZebraRBAC returns  | Dynamic routes + Sidebar     |
| **Function Permission**| Control API endpoint access (Method+URI) | `role_functions`  | ZebraGateway check | None (gateway layer)         |
| **Component Permission**| Control button/element visibility       | `role_components` | ZebraRBAC returns  | `usePermission` Hook control |

**Permission Flow**:

1. User login to ZebraRBAC → Returns JWT Token
2. Frontend calls `/api/route/getUserRoutes` with Token → Gets menu tree, generates dynamic routes
3. Frontend makes business request → ZebraGateway validates JWT → Calls `/api/authorization` for permissions → Checks function permissions
4. Frontend page uses `usePermission` Hook → Controls button show/hide based on component permissions

---

## 📌 Important Notes

- Requires **Python 3.11–3.12** (`pyproject.toml` specifies `>=3.11,<3.13`; virtual environment `venv` recommended)
- Uses **PostgreSQL 16** database (`postgresql+psycopg2`); create an empty `zebra_rbac` database beforehand
- Connection string format: `postgresql+psycopg2://user:pass@host:port/db` (assembled from `PG_SERVER`, `PG_USER`, `PG_PASSWORD`, `PG_DB`)
- **`SECRET_KEY` must match [ZebraGateway](https://github.com/ZebraOps/zebra-gateway)'s `JWTSecret`**, otherwise the gateway cannot verify tokens
- In production, inject sensitive values (keys, database passwords) via environment variables and never commit `.env`
- Works with frontend [ZebraAdmin](https://github.com/ZebraOps/zebra-admin), with all external requests proxied through [ZebraGateway](https://github.com/ZebraOps/zebra-gateway)
- On first startup, FastAPI's `lifespan` (or `python init_db.py`) creates all tables automatically. **If no `admin` user exists yet, `init_system()` creates a fallback `admin` superuser with initial password `admin`** — in non-dev environments, run `python init_db.py && python create_admin.py` *before* first startup or `python scripts/reset_password.py admin` *immediately after* first startup.

---

## ☑️ TODO List

- [ ] Optimize permission validation middleware for fine-grained rule support
- [ ] Support OAuth2/SAML and other third-party authentication methods
- [ ] Permission operation audit logging functionality
- [ ] Broader complex-combination test coverage (current suite covers 122 cases across 8 test files)
- [ ] Performance optimization and caching mechanisms
- [ ] CI/CD pipeline integration

---

## 📈 Observability (Prometheus Metrics)

`GET /metrics` exposes Prometheus text-format metrics (`app/metrics.py`). **Note: there is no IP filter or authentication on `/metrics` in code** — security relies on binding Uvicorn to `127.0.0.1:4122` (or keeping port `4122` internal-only) and not exposing `/metrics` through public gateway routes.

- `zebra_http_requests_total{service,method,route,status}` — `route` uses the **route template** (e.g. `/api/users/{id}`) or `__unmatched__` for unmatched paths, preventing high-cardinality ID explosion.
- `zebra_http_request_duration_seconds{service,method,route}` — Request latency Histogram (scrapes to `/metrics` itself are excluded).

---

## 🤝 Contributing Guide

We welcome contributions in any form! If you have suggestions or find bugs, please submit an Issue.
To contribute code improvements:

1. Fork this repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Submit a Pull Request

---

## 💬 Contact & Support

- **Report Issues**: Please use GitHub Issues
- **Join Discussion**: Participate in GitHub Discussions
- **Submit Feedback**: We welcome Pull Requests of any kind

---

## ⚠️ Known Limitations

- **No load or gateway end-to-end tests in this repo** — API behaviour is covered, but the
  gateway↔RBAC authorisation path is exercised by the platform self-checks, not by pytest.
- **Permission points are registered by hand** — a new endpoint without a `functions` row is denied by the
  gateway ("no permission point = deny"). Safe, but the 403 is hard to explain without knowing this rule.
- **Positions and organisations do not participate in authorisation** — `positions` / `user_organizations`
  are HR presentation only.
- **`user_grants` is allow-only** — there is no deny rule, so "this user must lose one permission" is
  expressed by changing their role.
- **Default-deny project scoping** — an account with no project assignment sees no projects at all. This is
  intentional, and it surprises everyone the first time.
- **Email strictness moved, it did not disappear** — output widened to `str`, but writes are still
  `EmailStr`, and historical rows may hold invalid values. Use `svc-x@example.com` style addresses.
- **Nacos is optional** — disabled by default; without it the service runs cleanly on `.env` / environment variables.
- **Alembic's 18-revision chain predates the PostgreSQL move** — old revisions may carry ordering dependencies;
  when initializing a database from scratch, rely on `lifespan` startup or `python init_db.py` instead of `alembic upgrade head`.

---

## 📄 License

This project is licensed under the Apache License 2.0 — see [LICENSE](./LICENSE) for the full text and
[NOTICE](./NOTICE) for attribution.

---

## 🧪 Testing & Quality

Run from the repository root with PostgreSQL connection variables set:

```bash
export PG_SERVER=127.0.0.1:5432
export PG_USER=postgres
export PG_PASSWORD=your_password
pytest -q         # 122 tests across 8 test files
```

The suite is self-contained and deliberately paranoid (`conftest.py`):

- Environment variables are set **before any `app.*` import** — `NACOS_SERVER_ADDR` is cleared, `app.core.config` instantiates `Settings` at import time, and `app.db.session` builds the engine right after it.
- Connection settings come from standard `PG_SERVER` (or `PG_PORT`), `PG_USER`, and `PG_PASSWORD` environment variables.
- `PG_DB` is hard-locked to `zebra_rbac_test` and re-checked after import (`settings.PG_DB`, `SQLALCHEMY_DATABASE_URI`, and `engine.url.database`); any mismatch aborts the session with `pytest.exit` — a test run can never touch the production database.
- Tables are created from ORM metadata per session, `TRUNCATE ... RESTART IDENTITY CASCADE` runs between tests, bcrypt rounds are lowered to 4 at runtime only, and `TestClient` overrides `get_db` without triggering `lifespan` (no Nacos connection).
- Least-privilege negative-authorization checks for the AI agent account (`agent_api/provision_agent_user.py`) live in [zebra-agent](https://github.com/ZebraOps/zebra-agent).

Coverage across 8 test files: `test_auth.py`, `test_favorites.py`, `test_organizations.py`, `test_regressions_r3_r4_r5.py`, `test_regressions_r6_r7.py`, `test_roles.py`, `test_users.py`, and `test_users_default_role.py`.

---

## 🔐 Credentials & configuration

This repository contains **no real credentials**:

- `.env` is ignored by git; only `.env.example` is tracked. Copy it (`cp .env.example .env`) and fill in your own values.
- Anything sensitive (database password, JWT secret, internal token) is injected through environment variables.

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | JWT signing key — must match ZebraGateway's `ZEBRA_GW_APP_JWTSECRET` |
| `PG_SERVER` / `PG_USER` / `PG_PASSWORD` / `PG_DB` | PostgreSQL 16 connection (`zebra_rbac` database) |
| `ZEBRA_INTERNAL_TOKEN` | Shared internal token for reading platform config (`/internal/settings/effective`) and purging gateway auth cache |
| `ZEBRA_GATEWAY_URL` | Internal gateway base URL (default `http://127.0.0.1:4121`) for `POST /__internal/purge-auth-cache` |
| `NACOS_*` | Optional config centre / service registration (disabled when `NACOS_SERVER_ADDR` is unset) |

---

## 🔗 Related repositories

ZebraOps is open-sourced across 11 public repositories under the GitHub [`ZebraOps`](https://github.com/ZebraOps) organization (Apache-2.0):

| Repository | Role |
|---|---|
| [zebraops](https://github.com/ZebraOps/zebraops) | Project front door, platform docs & synced demo stack |
| [zebra-demo](https://github.com/ZebraOps/zebra-demo) | One-command demo stack source (13 containers / seed / 13-section acceptance) |
| [zebra-admin](https://github.com/ZebraOps/zebra-admin) | Frontend console |
| [zebra-gateway](https://github.com/ZebraOps/zebra-gateway) | Gateway (auth + reverse proxy) |
| [zebra-rbac](https://github.com/ZebraOps/zebra-rbac) | Identity and permission centre (this repo) |
| [zebra-cicd](https://github.com/ZebraOps/zebra-cicd) | Release / Kubernetes execution hub |
| [zebra-rag](https://github.com/ZebraOps/zebra-rag) | Knowledge base and retrieval |
| [zebra-agent](https://github.com/ZebraOps/zebra-agent) | AI layer: MCP tool surface + assistant |
| [zebra-alert](https://github.com/ZebraOps/zebra-alert) | Alert intake and response |
| [zebra-job](https://github.com/ZebraOps/zebra-job) | Scheduler and orchestration |
| [zebra-web](https://github.com/ZebraOps/zebra-web) | Public website & system docs |

## 📚 Documentation

- Repo reference docs: [docs/configuration.md](./docs/configuration.md), [docs/errors.md](./docs/errors.md), [docs/schema.md](./docs/schema.md)
- Platform architecture, AI-native design, operations manual, roadmap: [ZebraAgent/docs](https://github.com/ZebraOps/zebra-agent/tree/main/docs) (ARCHITECTURE / AI-NATIVE / OPERATIONS / ROADMAP)
- Project front door and one-command demo stack: [zebraops](https://github.com/ZebraOps/zebraops)
