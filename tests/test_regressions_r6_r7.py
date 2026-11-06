"""docs/KNOWN-ISSUES.md 中 R6/R7 的回归用例。

R6 并发创建（或改名）同名角色绕过预检查，撞 ix_roles_role_name 后 500 → 400
R7 Starlette 默认的 404/405 未套 {code, message, data} 信封
"""
import pytest
from sqlalchemy.exc import IntegrityError

ROLES = "/api/roles"


def _role_payload(group_id: int, name: str):
    return {"role_name": name, "role_desc": "回归用例", "group_id": group_id}


# ─── R6 ──────────────────────────────────────────────────────────────────


def test_concurrent_create_hits_unique_index_as_400(
    client, admin, admin_headers, make_group, make_role, monkeypatch
):
    """预检查通过、写库时才撞唯一索引（并发窗口）：返回 400 而不是 500。"""
    from app.crud.role import CRUDRole

    group_1 = make_group("并发分组一")
    group_2 = make_group("并发分组二")
    make_role(group_1.group_id, name="并发角色")

    # 模拟竞态：请求 A 已写入同名角色，请求 B 的全局同名预检查仍然查不到
    monkeypatch.setattr(
        CRUDRole,
        "get_by_name",
        lambda self, db, name, exclude_id=None: None,
    )

    resp = client.post(
        ROLES, json=_role_payload(group_2.group_id, "并发角色"), headers=admin_headers
    )

    assert resp.status_code == 400
    assert resp.json() == {"code": 400, "message": "角色名已存在", "data": None}


def test_concurrent_update_hits_unique_index_as_400(
    client, admin, admin_headers, make_group, make_role, monkeypatch
):
    """改名同样存在并发窗口：撞唯一索引返回 400，且原角色名保持不变。"""
    from app.crud.role import CRUDRole

    group_1 = make_group("并发改名一")
    group_2 = make_group("并发改名二")
    make_role(group_1.group_id, name="并发占用名")
    role = make_role(group_2.group_id, name="并发待改名")

    monkeypatch.setattr(
        CRUDRole,
        "get_by_name",
        lambda self, db, name, exclude_id=None: None,
    )

    resp = client.put(
        f"{ROLES}/{role.role_id}", json={"role_name": "并发占用名"}, headers=admin_headers
    )

    assert resp.status_code == 400
    assert resp.json() == {"code": 400, "message": "角色名已存在", "data": None}

    detail = client.get(f"{ROLES}/{role.role_id}", headers=admin_headers).json()["data"]
    assert detail["role_name"] == "并发待改名"


def test_other_integrity_error_is_not_swallowed_as_400(
    client, admin, admin_headers, make_group, monkeypatch
):
    """外键等非 role_name 的 IntegrityError 不能被伪装成 400（仍是 500 兜底）。"""
    from app.api.v1.endpoints import roles as roles_endpoint

    fake_error = IntegrityError(
        "INSERT INTO roles ...",
        {},
        Exception(
            'insert or update on table "roles" violates foreign key '
            'constraint "roles_group_id_fkey"'
        ),
    )
    assert not roles_endpoint._is_role_name_unique_violation(fake_error)

    def _boom(db, *, obj_in):
        raise fake_error

    monkeypatch.setattr(roles_endpoint.crud.role, "create", _boom)
    group = make_group("外键分组")

    resp = client.post(
        ROLES, json=_role_payload(group.group_id, "外键角色"), headers=admin_headers
    )

    assert resp.status_code == 500
    assert resp.json() == {"code": 500, "message": "服务器内部错误", "data": None}


def test_role_name_unique_violation_detection():
    """只有指向 role_name 唯一索引/列的报错才算同名冲突。"""
    from app.api.v1.endpoints.roles import _is_role_name_unique_violation

    pg_conflict = IntegrityError(
        "INSERT INTO roles ...",
        {},
        Exception(
            'duplicate key value violates unique constraint "ix_roles_role_name"\n'
            "DETAIL:  Key (role_name)=(管理员) already exists."
        ),
    )
    sqlite_conflict = IntegrityError(
        "INSERT INTO roles ...",
        {},
        Exception("UNIQUE constraint failed: roles.role_name"),
    )
    other_unique = IntegrityError(
        "INSERT INTO users ...",
        {},
        Exception('duplicate key value violates unique constraint "ix_users_username"'),
    )

    assert _is_role_name_unique_violation(pg_conflict)
    assert _is_role_name_unique_violation(sqlite_conflict)
    assert not _is_role_name_unique_violation(other_unique)


# ─── R7 ──────────────────────────────────────────────────────────────────


def test_unknown_route_404_uses_envelope(client):
    """路由不存在：不再返回 {"detail": "Not Found"}，而是统一信封。"""
    resp = client.get("/api/this-route-does-not-exist")

    assert resp.status_code == 404
    body = resp.json()
    assert body == {"code": 404, "message": "接口不存在", "data": None}
    assert "detail" not in body


def test_method_not_allowed_405_uses_envelope(client):
    """方法不允许：统一信封，并保留 Allow 头。"""
    resp = client.patch(ROLES)

    assert resp.status_code == 405
    assert resp.json() == {"code": 405, "message": "方法不允许", "data": None}
    assert resp.headers.get("allow")


def test_business_404_keeps_its_own_message(client, admin, admin_headers):
    """业务接口主动抛的 404（如角色不存在）语义不变，不被当成路由 404。"""
    resp = client.get(f"{ROLES}/999999", headers=admin_headers)

    assert resp.status_code == 404
    assert resp.json() == {"code": 404, "message": "角色不存在", "data": None}
