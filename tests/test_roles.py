"""角色 CRUD、角色-权限(功能点)/用户 关联相关用例。"""

ROLES = "/api/roles"


def _payload(group_id: int, name: str = "运维角色", desc: str = "运维角色描述"):
    return {"role_name": name, "role_desc": desc, "group_id": group_id}


def test_create_role_success(client, admin, admin_headers, make_group):
    group = make_group("角色管理分组")

    resp = client.post(ROLES, json=_payload(group.group_id), headers=admin_headers)

    assert resp.status_code == 200
    body = resp.json()
    assert body["message"] == "创建角色成功"
    data = body["data"]
    assert data["role_name"] == "运维角色"
    assert data["role_desc"] == "运维角色描述"
    assert data["group_id"] == group.group_id
    assert data["status"] == "0"
    assert isinstance(data["role_id"], int)


def test_create_role_duplicate_name_in_group_is_400(
    client, admin, admin_headers, make_group, make_role
):
    group = make_group("重复角色分组")
    make_role(group.group_id, name="重复角色")

    resp = client.post(ROLES, json=_payload(group.group_id, "重复角色"), headers=admin_headers)

    assert resp.status_code == 400
    assert resp.json()["message"] == "角色名称在该分组内已存在"


def test_create_role_unknown_group_is_404(client, admin, admin_headers):
    resp = client.post(ROLES, json=_payload(987654), headers=admin_headers)

    assert resp.status_code == 404
    assert resp.json()["message"] == "分组不存在"


def test_create_role_requires_superuser(client, member, member_headers, make_group):
    group = make_group("越权分组")

    resp = client.post(ROLES, json=_payload(group.group_id), headers=member_headers)

    assert resp.status_code == 400
    assert resp.json()["message"] == "The user doesn't have enough privileges"


def test_create_role_missing_group_id_is_422(client, admin, admin_headers):
    resp = client.post(ROLES, json={"role_name": "缺分组"}, headers=admin_headers)

    assert resp.status_code == 422
    assert resp.json()["code"] == 422
    assert resp.json()["data"][0]["loc"] == ["body", "group_id"]


def test_list_roles_filter_by_name(client, admin, admin_headers, make_group, make_role):
    group = make_group("列表分组")
    make_role(group.group_id, name="角色甲")
    make_role(group.group_id, name="角色乙")

    resp = client.get(ROLES, params={"name": "乙"}, headers=admin_headers)

    assert resp.status_code == 200
    body = resp.json()
    assert body["message"] == "获取角色列表成功"
    assert body["data"]["total"] == 1
    assert body["data"]["records"][0]["role_name"] == "角色乙"


def test_list_roles_without_token_is_401(client):
    assert client.get(ROLES).status_code == 401


def test_read_role_detail(client, admin, admin_headers, make_group, make_role):
    group = make_group("详情分组")
    role = make_role(group.group_id, name="详情角色")

    resp = client.get(f"{ROLES}/{role.role_id}", headers=admin_headers)

    assert resp.status_code == 200
    assert resp.json()["message"] == "获取角色详情成功"
    assert resp.json()["data"]["role_name"] == "详情角色"


def test_read_role_not_found(client, admin, admin_headers):
    resp = client.get(f"{ROLES}/987654", headers=admin_headers)

    assert resp.status_code == 404
    assert resp.json() == {"code": 404, "message": "角色不存在", "data": None}


def test_update_role_success(client, admin, admin_headers, make_group, make_role):
    group = make_group("更新分组")
    role = make_role(group.group_id, name="更新角色")

    resp = client.put(
        f"{ROLES}/{role.role_id}", json={"role_desc": "新的描述"}, headers=admin_headers
    )

    assert resp.status_code == 200
    assert resp.json()["message"] == "角色更新成功"
    assert resp.json()["data"]["role_desc"] == "新的描述"
    assert resp.json()["data"]["role_name"] == "更新角色"


def test_update_role_not_found(client, admin, admin_headers):
    resp = client.put(f"{ROLES}/987654", json={"role_desc": "x"}, headers=admin_headers)

    assert resp.status_code == 404
    assert resp.json()["message"] == "角色不存在"


def test_update_role_to_duplicate_name_is_400(
    client, admin, admin_headers, make_group, make_role
):
    group = make_group("更新冲突分组")
    make_role(group.group_id, name="已存在角色")
    role = make_role(group.group_id, name="待改名角色")

    resp = client.put(
        f"{ROLES}/{role.role_id}", json={"role_name": "已存在角色"}, headers=admin_headers
    )

    assert resp.status_code == 400
    assert resp.json()["message"] == "角色名称在该分组内已存在"


def test_delete_role_success(client, admin, admin_headers, make_group, make_role):
    group = make_group("删除分组")
    role = make_role(group.group_id, name="待删角色")

    resp = client.delete(f"{ROLES}/{role.role_id}", headers=admin_headers)

    assert resp.status_code == 200
    assert resp.json()["message"] == "角色删除成功"
    assert client.get(f"{ROLES}/{role.role_id}", headers=admin_headers).status_code == 404


def test_delete_role_with_users_is_400(
    client, admin, member, admin_headers, make_group, make_role
):
    group = make_group("关联用户分组")
    role = make_role(group.group_id, name="被占用角色")
    client.post(
        f"/api/users/{member.user_id}/roles", json=[role.role_id], headers=admin_headers
    )

    resp = client.delete(f"{ROLES}/{role.role_id}", headers=admin_headers)

    assert resp.status_code == 400
    assert resp.json()["message"] == "有用户关联此角色，不能删除"
    assert client.get(f"{ROLES}/{role.role_id}", headers=admin_headers).status_code == 200


def test_delete_role_not_found(client, admin, admin_headers):
    resp = client.delete(f"{ROLES}/987654", headers=admin_headers)

    assert resp.status_code == 404
    assert resp.json()["message"] == "角色不存在"


def test_assign_and_get_role_functions(
    client, admin, admin_headers, make_group, make_role, make_function
):
    group = make_group("功能点分组")
    role = make_role(group.group_id, name="功能点角色")
    func_1 = make_function(group.group_id, name="功能点A", uri="/api/a")
    func_2 = make_function(group.group_id, name="功能点B", uri="/api/b")

    assigned = client.post(
        f"{ROLES}/{role.role_id}/functions",
        json=[func_1.func_id, func_2.func_id],
        headers=admin_headers,
    )

    assert assigned.status_code == 200
    assert assigned.json()["message"] == "功能点分配成功"
    assert len(assigned.json()["data"]) == 2

    fetched = client.get(f"{ROLES}/{role.role_id}/functions", headers=admin_headers)

    assert fetched.status_code == 200
    assert fetched.json()["message"] == "获取角色功能点列表成功"
    assert sorted(f["func_name"] for f in fetched.json()["data"]) == ["功能点A", "功能点B"]
    assert sorted(f["uri"] for f in fetched.json()["data"]) == ["/api/a", "/api/b"]


def test_get_role_functions_empty(client, admin, admin_headers, make_group, make_role):
    group = make_group("空功能点分组")
    role = make_role(group.group_id, name="空功能点角色")

    resp = client.get(f"{ROLES}/{role.role_id}/functions", headers=admin_headers)

    assert resp.status_code == 200
    assert resp.json()["data"] == []


def test_get_role_functions_unknown_role_is_404(client, admin, admin_headers):
    resp = client.get(f"{ROLES}/987654/functions", headers=admin_headers)

    assert resp.status_code == 404
    assert resp.json()["message"] == "角色不存在"


def test_assign_unknown_function_is_404(client, admin, admin_headers, make_group, make_role):
    group = make_group("未知功能点分组")
    role = make_role(group.group_id, name="未知功能点角色")

    resp = client.post(
        f"{ROLES}/{role.role_id}/functions", json=[987654], headers=admin_headers
    )

    assert resp.status_code == 404
    assert resp.json()["message"] == "功能点ID 987654 不存在"


def test_remove_role_functions(
    client, admin, admin_headers, make_group, make_role, make_function
):
    group = make_group("移除功能点分组")
    role = make_role(group.group_id, name="移除功能点角色")
    function = make_function(group.group_id, name="待移除功能点", uri="/api/rm")
    client.post(
        f"{ROLES}/{role.role_id}/functions", json=[function.func_id], headers=admin_headers
    )

    resp = client.request(
        "DELETE",
        f"{ROLES}/{role.role_id}/functions",
        json=[function.func_id],
        headers=admin_headers,
    )

    assert resp.status_code == 200
    assert resp.json()["message"] == "功能点移除成功"
    assert resp.json()["data"] == []


def test_assign_and_get_role_users(
    client, admin, member, admin_headers, make_group, make_role
):
    group = make_group("角色用户分组")
    role = make_role(group.group_id, name="带用户角色")

    assigned = client.post(
        f"{ROLES}/{role.role_id}/users", json=[admin.user_id, member.user_id], headers=admin_headers
    )

    assert assigned.status_code == 200
    assert assigned.json()["message"] == "用户分配成功"

    fetched = client.get(f"{ROLES}/{role.role_id}/users", headers=admin_headers)

    assert fetched.status_code == 200
    assert sorted(u["username"] for u in fetched.json()["data"]) == ["admin", "bob"]


def test_assign_unknown_user_to_role_is_404(
    client, admin, admin_headers, make_group, make_role
):
    group = make_group("未知用户角色分组")
    role = make_role(group.group_id, name="未知用户角色")

    resp = client.post(
        f"{ROLES}/{role.role_id}/users", json=[987654], headers=admin_headers
    )

    assert resp.status_code == 404
    assert resp.json()["message"] == "用户ID 987654 不存在"


def test_remove_role_users(client, admin, member, admin_headers, make_group, make_role):
    group = make_group("移除角色用户分组")
    role = make_role(group.group_id, name="移除用户角色")
    client.post(
        f"{ROLES}/{role.role_id}/users", json=[member.user_id], headers=admin_headers
    )

    resp = client.request(
        "DELETE", f"{ROLES}/{role.role_id}/users", json=[member.user_id], headers=admin_headers
    )

    assert resp.status_code == 200
    assert resp.json()["message"] == "用户移除成功"
    assert resp.json()["data"] == []


# ─── R3：分组内唯一 vs 全局唯一约束不一致（已修：建角色前做全局同名检查） ──


def test_create_same_role_name_in_different_group_is_400(
    client, admin, admin_headers, make_group, make_role
):
    """跨分组同名不再是 500：提前做全局重名检查，返回 400 + 明确提示。"""
    group_1 = make_group("同名分组一")
    group_2 = make_group("同名分组二")
    make_role(group_1.group_id, name="同名角色")

    resp = client.post(ROLES, json=_payload(group_2.group_id, "同名角色"), headers=admin_headers)

    assert resp.status_code == 400
    assert resp.json() == {"code": 400, "message": "角色名已存在", "data": None}
    # 没有产生第二个同名角色
    listed = client.get(ROLES, params={"name": "同名角色"}, headers=admin_headers).json()
    assert listed["data"]["total"] == 1
