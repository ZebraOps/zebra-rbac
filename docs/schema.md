# 数据模型（本仓库）

所属库：`zebra_rbac`。迁移方式：Alembic（17 步迁移，`migrations/`）。

## 表

| 表 | 说明 |
|---|---|
| `users` | 用户（`email` 写入走 EmailStr 校验） |
| `organizations` | 组织 / 部门 |
| `positions` | 岗位 |
| `jobs` | 职位 |
| `groups` | 用户组 |
| `roles` | 角色 |
| `functions` | 功能点（`method + uri`，网关鉴权的来源） |
| `menus` | 菜单树 |
| `components` | 组件 / 按钮权限 |
| `user_roles` / `user_organizations` | 用户↔角色、用户↔组织 |
| `role_functions` / `role_menus` / `role_components` | 角色↔权限点/菜单/组件 |
| `role_collections` | 角色↔知识库集合（集合级数据权限） |
| `role_repos` / `user_grants` | 项目级数据范围 |

## 要点

- 约 19 个 ORM 模型，17 步 Alembic 迁移。
- `getUserRoutes` 由 `menus` + 授权拼出用户可见菜单树（祖先自动补全）。
- 无跨库外键：功能点/菜单被网关、前端按名称/uri 引用。


> 平台级数据模型汇总见 `zebra-ops/docs/data-model.md`。
