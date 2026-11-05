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
