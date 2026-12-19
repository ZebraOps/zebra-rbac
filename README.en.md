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
- 🌳 **Tree-structured Menus** — Support unlimited nested menu hierarchy, auto-generate frontend dynamic routes
- 🏢 **Organization Structure** — Multi-dimensional management (departments/positions/jobs), support user multi-organization membership
- 🚀 **Async Architecture** — FastAPI + SQLAlchemy 2.0 AsyncSession, high-performance async I/O
- 📋 **RESTful API** — Unified response format, auto-validation, Swagger/ReDoc documentation
- 🔄 **Database Migration** — Complete Alembic migration chain (17 revisions)
- 🛡️ **Gateway Integration** — Provides `/api/authorization` endpoint for ZebraGateway, returns complete permission data
- 🗂️ **Resource-level scoping** — `role_repos` / `role_collections` bind roles to CI/CD projects and RAG collections; `user_grants` adds **allow-only** per-user exceptions (no deny rules, by design)
- ⚙️ **Hot-reloadable policy** — password minimum length and access-token lifetime come from platform config (30 s TTL, falls back to code defaults)
- 📊 **Initialization Scripts** — Auto-create tables, admin user, and default permission data
- 🧪 **Test suite** — 107 pytest cases (auth, users, roles, organizations, regression packs) against a hard-locked `zebra_rbac_test` database
- ⚡ **High Extensibility** — Modular design (CRUD/Schemas/Models separation), easy for secondary development

---

## 🛠️ Tech Stack

| Category           | Technology / Version                                                                             |
| ------------------ | ------------------------------------------------------------------------------------------------ |
| **Language**       | Python 3.12                                                                                      |
| **Web Framework**  | [FastAPI](https://fastapi.tiangolo.com/) 0.115 (async ASGI framework)                           |
| **ORM**            | [SQLAlchemy](https://www.sqlalchemy.org/) 2.0 + AsyncSession (async session)                    |
| **Database Driver**| [psycopg2-binary](https://www.psycopg.org/) 2.9.10 (PostgreSQL driver)                          |
| **Database**       | PostgreSQL 16 (`zebra_rbac` database)                                                            |
| **Data Validation**| [Pydantic](https://docs.pydantic.dev/) v2 + pydantic-settings 2.7                               |
| **DB Migration**   | [Alembic](https://alembic.sqlalchemy.org/) 1.15 (17-revision migration chain)                       |
| **Authentication** | JWT (HS256 algorithm), [python-jose](https://python-jose.readthedocs.io/) + [passlib](https://passlib.readthedocs.io/) |
| **ASGI Server**    | [Uvicorn](https://www.uvicorn.org/) 0.34 (production: Gunicorn + Uvicorn workers recommended)   |
| **Config Center**  | Nacos 3.x (`nacos-sdk-python` 3.2.0 + YAML-based config loading)                                |
| **Dependency Mgmt**| pip + requirements.txt (virtual environment recommended)                                         |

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
cd ZebraRBAC
```

### 2. Install Dependencies

We recommend creating a virtual environment (optional)

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate.bat # Windows

pip install -r requirements.txt
```

### 3. Environment Configuration

Create a `.env` file in the project root:

```env
PG_SERVER=localhost:5432
PG_USER=postgres
PG_PASSWORD=your_password
PG_DB=zebra_rbac
SECRET_KEY=dev-only-change-me=

# Optional: Nacos config center / service registration
NACOS_SERVER_ADDR=localhost:8848
NACOS_NAMESPACE=
NACOS_USERNAME=nacos
NACOS_PASSWORD=nacos
```

> `SECRET_KEY` must match ZebraGateway's JWT secret.
>
> Leaving `NACOS_NAMESPACE` empty uses the default `public` namespace.
>
> In the local compose stack PostgreSQL is published on **15432**, not 5432 (`deploy/local/stack.env`).
> The test suite reads `deploy/.env` first, then `deploy/local/stack.env`, so it picks up the real port —
> the default `5432` only applies when neither file is present.

### 4. Initialize Database

```bash
alembic upgrade head
python init_db.py
python create_admin.py
python create_initial_data.py
```

### 5. Start the Service

Recommended: use the bundled startup script.

```bash
./start.sh
```

The script will automatically:

- Prefer the project virtual environment at `venv/bin/python`
- Inject Nacos connection variables
- Start Uvicorn on `127.0.0.1:4122`

If you want to start it manually:

```bash
export NACOS_SERVER_ADDR=localhost:8848
export NACOS_NAMESPACE=
export NACOS_USERNAME=nacos
export NACOS_PASSWORD=nacos

venv/bin/python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 4122
```

> If `zebra-rbac.yaml` has not been imported into Nacos yet, the service still starts and falls back to `.env` values and built-in defaults.

---

## 🔧 Nacos Integration

ZebraRBAC is integrated with Nacos 3.x for centralized configuration and service registration/discovery.

### Current Behavior

- Loads `zebra-rbac.yaml` from Nacos
- Registers the `zebra-rbac` service on startup
- Deregisters the instance on shutdown
- Falls back to environment variables and defaults when Nacos is unavailable or config is missing

### Nacos Endpoints

- Console: `http://localhost:8080`
- Service connection address: `localhost:8848`
- Default credentials: `nacos / nacos`

### Config Import

Import `zebra-rbac.yaml` into Nacos before starting the service.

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
ZebraRBAC/
├── app/
│   ├── main.py                   # FastAPI entry (lifespan, CORS, route mounting)
│   ├── api/                      # API route definitions
│   │   ├── dependencies.py       # Dependency injection (JWT auth, current user)
│   │   └── v1/
│   │       ├── router.py         # Route registration (aggregate all endpoints)
│   │       └── endpoints/        # Module API endpoints
│   │           ├── login.py             # Login / Token refresh
│   │           ├── users.py             # User CRUD
│   │           ├── roles.py             # Role CRUD
│   │           ├── menus.py             # Menu CRUD (tree hierarchy)
│   │           ├── functions.py         # Function permissions CRUD (Method + URI)
│   │           ├── components.py        # Component permissions CRUD (buttons/elements)
│   │           ├── groups.py            # User group CRUD
│   │           ├── organizations.py     # Organization CRUD (departments)
│   │           ├── positions.py         # Position CRUD
│   │           ├── jobs.py              # Job CRUD
│   │           ├── user_organizations.py# User-organization relation
│   │           ├── authorization.py     # ⚡ Gateway auth endpoint (returns full permissions)
│   │           └── route.py             # ⚡ Frontend dynamic routes endpoint (menu tree)
│   ├── core/                     # Core configuration
│   │   ├── config.py             # pydantic-settings config (.env auto-read)
│   │   ├── security.py           # JWT encrypt/decrypt, password hash
│   │   ├── dependencies.py       # FastAPI dependency injection (DB session)
│   │   └── init_handler.py       # System initialization (create tables, default data)
│   ├── crud/                     # Data access layer (CRUD operations)
│   │   ├── base.py               # Base CRUD class (generic)
│   │   ├── user.py / role.py / menu.py / function.py / component.py
│   │   ├── organization.py / position.py / job.py / group.py
│   │   └── user_organization.py
│   ├── db/                       # Database configuration
│   │   ├── session.py            # AsyncSession factory (async_sessionmaker)
│   │   └── init_db.py            # Database initialization (import all models)
│   ├── middleware/               # Middleware
│   │   └── request_timer.py      # Request duration logging
│   ├── models/                   # SQLAlchemy ORM models
│   │   ├── user.py / role.py / menu.py / function.py / component.py
│   │   ├── organization.py / position.py / job.py / group.py
│   │   ├── user_role.py          # Many-to-many relation table
│   │   ├── role_menu.py          # Role-menu permission
│   │   ├── role_function.py      # Role-function permission
│   │   ├── role_component.py     # Role-component permission
│   │   ├── role_repo.py          # Role-project (resource scope)
│   │   ├── role_collection.py    # Role-RAG collection scope
│   │   ├── user_grant.py         # Per-user allow-only grants
│   │   ├── user_organization.py  # User-organization relation
│   │   └── user_job.py           # User-job relation
│   ├── schemas/                  # Pydantic request/response schemas
│   │   ├── response.py           # Unified response format
│   │   ├── token.py              # JWT Token schema
│   │   └── [modules].py          # Request/response data models
│   └── utils/                    # Utility functions
├── migrations/                   # Alembic database migrations
│   ├── env.py                    # Alembic environment config
│   └── versions/                 # Migration version files (17-revision chain)
│       ├── a0d862cc3361_init.py  # Initialize table structure
│       ├── 230963af0176_function_add_uri.py
│       ├── 49fc84cf0e3e_function_model_change.py
│       ├── a601bfea69c7_remove_menu_group_relation.py
│       └── ...
├── alembic.ini                   # Alembic configuration file
├── conftest.py                   # pytest bootstrap (env before app import, test DB lock)
├── pytest.ini                    # pytest settings (testpaths, pythonpath)
├── tests/                        # pytest suite (auth / users / roles / orgs / regressions)
├── requirements.txt              # Python dependencies
├── .env                          # Environment variables (create manually, not in git)
├── init_db.py                    # Database initialization script (create tables + default data)
├── create_admin.py               # Create admin account (password prompted at runtime)
├── create_initial_data.py        # Import initial permission data
├── LICENSE                       # Apache License 2.0
├── NOTICE                        # Attribution notice
├── README.md                     # Project documentation (Chinese)
└── README.en.md                  # Project documentation (English)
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

ZebraRBAC provides two key endpoints for [ZebraGateway](../ZebraGateway) to call:

### 🔐 `GET /api/authorization`

Gateway authentication endpoint, returns the complete permission payload for the current user:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "userId": 7, "userName": "alice", "nickName": "Alice", "email": "alice@example.com",
    "roles": {"all": false, "data": ["ops"]},
    "menus": {"all": false, "data": {"/permission": true, "/permission/menus": true}},
    "permissions": {
      "all": false,
      "functions": [
        {"method": "GET", "uri": "/api/users"},
        {"method": "PUT", "uri": "/api/users/{id}"}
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
- `permissions.functions` drives API-level authorisation at the gateway layer
- `projects` / `collections` are resource scopes: `role_repos` ∪ `role_collections` ∪ per-user grants.
  `all = false` with an empty list means **no access at all** (default-deny, deliberately the opposite of
  most PaaS products)
- `grants` exposes the raw user-level grant ids so "where did this permission come from?" can be answered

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

| Prefix                    | Description               |
| ------------------------- | ------------------------- |
| `/api/login`              | Login / Token refresh     |
| `/api/users`              | User management (includes `/{id}/roles`, `/{id}/job`, `/{id}/grants`, `/me/password`, `/me/avatar`) |
| `/api/roles`              | Role management (includes `/{id}/repos` for project scoping) |
| `/api/menus`              | Menu management           |
| `/api/functions`          | Function permission mgmt  |
| `/api/components`         | Component permission mgmt |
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

- Requires **Python 3.12** or higher (virtual environment venv recommended)
- Uses **PostgreSQL 16** database (`postgresql+psycopg2`); create the `zebra_rbac` database beforehand
- Connection string format: `postgresql+psycopg2://user:pass@host/db`
- **`SECRET_KEY` must match ZebraGateway's `JWTSecret`**, otherwise the gateway cannot verify tokens
- In production, update sensitive information in `.env` file (keys, database passwords, etc.) via environment variables
- Works with frontend [ZebraAdmin](../ZebraAdmin), all requests proxied through [ZebraGateway](../ZebraGateway)
- Before first startup, execute: `alembic upgrade head` → `python init_db.py` → `python create_admin.py`
- Admin account: `admin`. **The initial password is not stored in the repo**; set it interactively
  with `create_admin.py`, or reset it with `python scripts/reset_password.py admin`.

---

## ☑️ TODO List

- [ ] Optimize permission validation middleware for fine-grained rule support
- [ ] Support OAuth2/SAML and other third-party authentication methods
- [ ] Permission operation audit logging functionality
- [ ] Broader unit test coverage (the current suite covers auth, users, roles, organizations and the R1–R7 regression packs)
- [ ] Performance optimization and caching mechanisms
- [ ] CI/CD pipeline integration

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
- **Nacos is optional** — without it the service runs on `.env` plus `start.sh` defaults.
- **Alembic's 17-revision chain predates the PostgreSQL move** — old revisions may carry ordering dependencies;
  when rebuilding a database from scratch, prefer `init_db.py`.

---

## 📄 License

This project is licensed under the Apache License 2.0 — see [LICENSE](./LICENSE) for the full text and
[NOTICE](./NOTICE) for attribution.

---

## 🧪 Testing & Quality

Run from the repository root:

```bash
pytest            # 107 tests, ~40 s on a local PostgreSQL
```

The suite is self-contained and deliberately paranoid (`conftest.py`):

- Environment variables are set **before any `app.*` import** — `app.core.config` instantiates `Settings`
  at import time, and `app.db.session` builds the engine right after it.
- Connection settings come from `$ZEBRA_DEPLOY_ENV` (default `F:/code/ZebraAgent/deploy/.env`), then from
  the sibling `deploy/local/stack.env` — that is where the local PostgreSQL port (**15432**) lives.
  Without it the fixtures would try 5432 and every test would die with `OperationalError`; that is exactly
  why the suite used to report 107 errors and had never actually run.
- `PG_DB` is hard-locked to `zebra_rbac_test` and re-checked after import (Settings, SQLAlchemy URI and
  `engine.url.database`); any mismatch aborts the session with `pytest.exit` — a test run can never touch
  the production database.
- Tables are created from ORM metadata per session, `TRUNCATE ... RESTART IDENTITY CASCADE` between tests,
  bcrypt rounds lowered to 4 at runtime only, and the `TestClient` overrides `get_db` without triggering
  the lifespan (so no Nacos connection).

Coverage by file: `test_auth.py`, `test_users.py`, `test_roles.py`, `test_organizations.py`, plus the
`test_regressions_r3_r4_r5.py` / `test_regressions_r6_r7.py` packs that pin the fixed defects.

---

## 🔐 Credentials & configuration

This repository contains **no real credentials**:

- `.env` is ignored by git; only `.env.example` is tracked. Copy it and fill in your own values.
- Anything sensitive (database password, JWT secret) is injected through environment variables.

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | JWT signing key — must match ZebraGateway's `JWTSecret` |
| `PG_SERVER` / `PG_USER` / `PG_PASSWORD` / `PG_DB` | PostgreSQL 16 connection (`zebra_rbac` database) |
| `ZEBRA_INTERNAL_TOKEN` | Lets the service read platform config (`/internal/settings/effective`); without it the defaults are used silently |
| `NACOS_*` | Optional config centre / service registration |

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

- Platform architecture, AI-native design, operations manual, roadmap: `ZebraAgent/docs/` (ARCHITECTURE / AI-NATIVE / OPERATIONS / ROADMAP)
- Project front door and one-command demo stack: `../zebraops`
