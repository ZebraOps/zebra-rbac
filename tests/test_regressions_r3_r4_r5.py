"""docs/KNOWN-ISSUES.md 中 R3/R4/R5 的回归用例。

R3 跨分组同名角色（500 → 400）
R4 库内存在非数字工号时的工号生成（500 → 正常取号）
R5 401 丢 WWW-Authenticate、422 未走 {code,message,data} 信封
"""
ROLES = "/api/roles"
USERS = "/api/users"


def _role_payload(group_id: int, name: str):
    return {"role_name": name, "role_desc": "回归用例", "group_id": group_id}


# ─── R3 ──────────────────────────────────────────────────────────────────


def test_update_role_to_name_used_by_other_group_is_400(
    client, admin, admin_headers, make_group, make_role
):
    """改名撞上其它分组的角色名同样要 400，而不是唯一索引报 500。"""
    group_1 = make_group("改名分组一")
    group_2 = make_group("改名分组二")
    make_role(group_1.group_id, name="已被占用")
    role = make_role(group_2.group_id, name="待改名")

    resp = client.put(
        f"{ROLES}/{role.role_id}", json={"role_name": "已被占用"}, headers=admin_headers
    )

    assert resp.status_code == 400
    assert resp.json() == {"code": 400, "message": "角色名已存在", "data": None}
    # 角色保持原名
    detail = client.get(f"{ROLES}/{role.role_id}", headers=admin_headers).json()["data"]
    assert detail["role_name"] == "待改名"


# ─── R4 ──────────────────────────────────────────────────────────────────


def _user_payload(username: str):
    return {
        "username": username,
        "nickname": "工号回归",
        "email": f"{username}@example.com",
        "password": "regress-pass-1",
        "department": "测试部",
    }


def test_create_user_extracts_digits_from_mixed_employee_id(
    client, auth_headers, make_user
):
    """工号 EMP100 里的数字参与取号：下一个是 101。"""
    boss = make_user("boss", superuser="0", employee_id="EMP100")

    resp = client.post(USERS, json=_user_payload("carol"), headers=auth_headers(boss))

    assert resp.status_code == 200
    assert resp.json()["data"]["employee_id"] == "101"


def test_create_user_when_only_non_digit_employee_ids_exist(
    client, auth_headers, make_user
):
    """完全没有数字的工号被忽略，从 001 重新起号而不是报错。"""
    boss = make_user("boss", superuser="0", employee_id="TEMP")

    resp = client.post(USERS, json=_user_payload("dave"), headers=auth_headers(boss))

    assert resp.status_code == 200
    assert resp.json()["data"]["employee_id"] == "001"


# ─── R5 ──────────────────────────────────────────────────────────────────


def test_401_keeps_www_authenticate_header(client):
    """401 不再丢原异常 headers：WWW-Authenticate: Bearer 必须在。"""
    resp = client.get(ROLES)

    assert resp.status_code == 401
    assert resp.headers.get("www-authenticate") == "Bearer"
    assert resp.json() == {"code": 401, "message": "Not authenticated", "data": None}


def test_422_query_param_uses_envelope(client, admin, admin_headers):
    """参数校验失败返回 {code,message,data}，明细在 data，不再出现 detail 键。"""
    resp = client.get(ROLES, params={"current": "not-an-int"}, headers=admin_headers)

    assert resp.status_code == 422
    body = resp.json()
    assert body["code"] == 422
    assert isinstance(body["message"], str) and body["message"]
    assert body["data"][0]["loc"] == ["query", "current"]
    assert "detail" not in body
