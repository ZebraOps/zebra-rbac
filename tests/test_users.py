"""用户 CRUD、冲突分支、角色分配相关用例。"""

USERS = "/api/users"


def _create_payload(**overrides):
    payload = {
        "username": "carol",
        "nickname": "卡罗尔",
        "email": "carol@example.com",
        "password": "carol-pass-1",
        "tel": "13800000001",
        "department": "测试部",
    }
    payload.update(overrides)
    return payload


def test_list_users_returns_total_and_records(client, admin, member, admin_headers):
    resp = client.get(USERS, headers=admin_headers)

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["message"] == "获取用户列表成功"
    assert body["data"]["total"] == 2
    assert [u["username"] for u in body["data"]["records"]] == ["admin", "bob"]
    assert body["data"]["records"][1]["email"] == "bob@example.com"
    assert body["data"]["records"][1]["status"] == "0"
    assert body["data"]["records"][1]["superuser"] == "10"


def test_list_users_filter_by_username(client, admin, member, admin_headers):
    resp = client.get(USERS, params={"username": "bo"}, headers=admin_headers)

    assert resp.status_code == 200
    assert resp.json()["data"]["total"] == 1
    assert resp.json()["data"]["records"][0]["username"] == "bob"


def test_list_users_key_value_search(client, admin, member, admin_headers):
    resp = client.get(
        USERS, params={"key": "department", "value": "研发"}, headers=admin_headers
    )

    assert resp.status_code == 200
    assert resp.json()["data"]["total"] == 2


def test_list_users_pagination(client, admin, member, admin_headers):
    # current 是 1 起的页码（前端 ProTable 语义），不是行偏移量。
    # 旧实现直接 skip=current，第 1 页会跳掉第 1 条 —— 这条用例当时把 bug 当成了预期。
    page1 = client.get(USERS, params={"current": 1, "size": 1}, headers=admin_headers)
    assert page1.status_code == 200
    assert page1.json()["data"]["total"] == 2
    assert [u["username"] for u in page1.json()["data"]["records"]] == ["admin"]

    page2 = client.get(USERS, params={"current": 2, "size": 1}, headers=admin_headers)
    assert [u["username"] for u in page2.json()["data"]["records"]] == ["bob"]

    # 不传 current（默认 0）按第一页处理，不能跳数据
    default = client.get(USERS, params={"size": 100}, headers=admin_headers)
    assert len(default.json()["data"]["records"]) == 2


def test_list_users_requires_auth(client):
    assert client.get(USERS).status_code == 401


def test_create_user_success(client, admin, admin_headers):
    resp = client.post(USERS, json=_create_payload(), headers=admin_headers)

    assert resp.status_code == 200
    body = resp.json()
    assert body["message"] == "用户创建成功"
    data = body["data"]
    assert data["username"] == "carol"
    assert data["nickname"] == "卡罗尔"
    assert data["email"] == "carol@example.com"
    assert data["department"] == "测试部"
    assert data["status"] == "0"
    assert data["superuser"] == "10"
    assert data["employee_id"] == "9002"  # admin 占用 9001，工号自增
    assert isinstance(data["user_id"], int)


def test_create_user_is_queryable_afterwards(client, admin, admin_headers):
    created = client.post(USERS, json=_create_payload(), headers=admin_headers).json()["data"]

    resp = client.get(f"{USERS}/{created['user_id']}", headers=admin_headers)

    assert resp.status_code == 200
    assert resp.json()["data"]["user_id"] == created["user_id"]
    assert resp.json()["data"]["username"] == "carol"


def test_create_user_duplicate_username_is_400(client, admin, member, admin_headers):
    resp = client.post(
        USERS,
        json=_create_payload(username="bob", email="bob2@example.com"),
        headers=admin_headers,
    )

    assert resp.status_code == 400
    assert resp.json() == {"code": 400, "message": "此用户名已被使用", "data": None}


def test_create_user_duplicate_email_is_400(client, admin, member, admin_headers):
    resp = client.post(
        USERS,
        json=_create_payload(username="carol2", email="bob@example.com"),
        headers=admin_headers,
    )

    assert resp.status_code == 400
    assert resp.json()["message"] == "此邮箱已被注册"


def test_create_user_requires_superuser(client, member, member_headers):
    resp = client.post(USERS, json=_create_payload(), headers=member_headers)

    assert resp.status_code == 400
    assert resp.json()["message"] == "The user doesn't have enough privileges"


def test_create_user_invalid_email_is_422(client, admin, admin_headers):
    resp = client.post(
        USERS, json=_create_payload(email="not-an-email"), headers=admin_headers
    )

    assert resp.status_code == 422
    assert resp.json()["code"] == 422
    assert resp.json()["data"][0]["loc"] == ["body", "email"]


def test_create_user_with_role_ids_links_roles(
    client, admin, admin_headers, make_group, make_role
):
    group = make_group("创建用户分组")
    role = make_role(group.group_id, name="创建用户角色")

    created = client.post(
        USERS,
        json=_create_payload(role_ids=[role.role_id]),
        headers=admin_headers,
    ).json()["data"]

    resp = client.get(f"{USERS}/{created['user_id']}/roles", headers=admin_headers)

    assert resp.status_code == 200
    assert [r["role_id"] for r in resp.json()["data"]] == [role.role_id]


def test_read_user_detail(client, admin, admin_headers):
    resp = client.get(f"{USERS}/{admin.user_id}", headers=admin_headers)

    assert resp.status_code == 200
    assert resp.json()["message"] == "获取用户成功"
    data = resp.json()["data"]
    assert data["user_id"] == admin.user_id
    assert data["username"] == "admin"
    assert data["superuser"] == "0"
    assert data["employee_id"] == "9001"


def test_read_user_not_found(client, admin, admin_headers):
    resp = client.get(f"{USERS}/987654", headers=admin_headers)

    assert resp.status_code == 404
    assert resp.json() == {"code": 404, "message": "用户不存在", "data": None}


def test_update_user_success(client, admin, admin_headers):
    resp = client.put(
        f"{USERS}/{admin.user_id}",
        json={"nickname": "超级管理员", "department": "平台部"},
        headers=admin_headers,
    )

    assert resp.status_code == 200
    assert resp.json()["message"] == "更新用户成功"

    detail = client.get(f"{USERS}/{admin.user_id}", headers=admin_headers).json()["data"]
    assert detail["nickname"] == "超级管理员"
    assert detail["department"] == "平台部"
    assert detail["username"] == "admin"


def test_update_user_password_is_hashed(client, admin, admin_headers, db):
    client.put(
        f"{USERS}/{admin.user_id}", json={"password": "new-pass-1"}, headers=admin_headers
    )
    db.expire_all()
    stored = db.get(type(admin), admin.user_id).password

    assert stored != "new-pass-1"
    assert stored.startswith("$2")  # bcrypt

    resp = client.post(
        "/api/login/access-token", json={"username": "admin", "password": "new-pass-1"}
    )
    assert resp.status_code == 200


def test_update_user_not_found(client, admin, admin_headers):
    resp = client.put(f"{USERS}/987654", json={"nickname": "x"}, headers=admin_headers)

    assert resp.status_code == 404
    assert resp.json()["message"] == "用户不存在"


def test_delete_user_success(client, admin, admin_headers, make_user):
    victim = make_user("temp-user", employee_id="9100")

    resp = client.delete(f"{USERS}/{victim.user_id}", headers=admin_headers)

    assert resp.status_code == 200
    assert resp.json()["message"] == "删除用户成功"
    assert client.get(f"{USERS}/{victim.user_id}", headers=admin_headers).status_code == 404


def test_delete_admin_is_forbidden(client, admin, admin_headers):
    resp = client.delete(f"{USERS}/{admin.user_id}", headers=admin_headers)

    assert resp.status_code == 400
    assert resp.json()["message"] == "不能删除管理员用户"
    assert client.get(f"{USERS}/{admin.user_id}", headers=admin_headers).status_code == 200


def test_delete_user_not_found(client, admin, admin_headers):
    resp = client.delete(f"{USERS}/987654", headers=admin_headers)

    assert resp.status_code == 404
    assert resp.json()["message"] == "用户不存在"


def test_delete_user_requires_superuser(client, member, member_headers):
    resp = client.delete(f"{USERS}/{member.user_id}", headers=member_headers)

    assert resp.status_code == 400
    assert resp.json()["message"] == "The user doesn't have enough privileges"


def test_assign_and_get_user_roles(
    client, admin, member, admin_headers, make_group, make_role
):
    group = make_group("用户角色分组")
    role_1 = make_role(group.group_id, name="角色A")
    role_2 = make_role(group.group_id, name="角色B")

    assigned = client.post(
        f"{USERS}/{member.user_id}/roles",
        json=[role_1.role_id, role_2.role_id],
        headers=admin_headers,
    )

    assert assigned.status_code == 200
    assert assigned.json()["message"] == "角色分配成功"

    fetched = client.get(f"{USERS}/{member.user_id}/roles", headers=admin_headers)

    assert fetched.status_code == 200
    assert sorted(r["role_name"] for r in fetched.json()["data"]) == ["角色A", "角色B"]


def test_user_roles_are_exposed_in_user_list(
    client, admin, member, admin_headers, make_group, make_role
):
    group = make_group("列表角色分组")
    role = make_role(group.group_id, name="列表角色")
    client.post(
        f"{USERS}/{member.user_id}/roles", json=[role.role_id], headers=admin_headers
    )

    records = client.get(USERS, headers=admin_headers).json()["data"]["records"]
    bob = next(u for u in records if u["username"] == "bob")

    assert bob["role_ids"] == [role.role_id]


def test_assign_roles_unknown_user_is_404(
    client, admin, admin_headers, make_group, make_role
):
    group = make_group("未知用户分组")
    role = make_role(group.group_id, name="未知用户角色")

    resp = client.post(f"{USERS}/987654/roles", json=[role.role_id], headers=admin_headers)

    assert resp.status_code == 404
    assert resp.json()["message"] == "用户不存在"


def test_assign_roles_unknown_role_is_404(client, admin, member, admin_headers):
    resp = client.post(
        f"{USERS}/{member.user_id}/roles", json=[987654], headers=admin_headers
    )

    assert resp.status_code == 404
    assert resp.json()["message"] == "角色ID 987654 不存在"


def test_update_user_roles_replaces_existing(
    client, admin, member, admin_headers, make_group, make_role
):
    group = make_group("替换角色分组")
    old_role = make_role(group.group_id, name="旧角色")
    new_role = make_role(group.group_id, name="新角色")
    client.post(
        f"{USERS}/{member.user_id}/roles", json=[old_role.role_id], headers=admin_headers
    )

    resp = client.put(
        f"{USERS}/{member.user_id}/roles", json=[new_role.role_id], headers=admin_headers
    )

    assert resp.status_code == 200
    assert resp.json()["message"] == "用户角色更新成功"
    roles = client.get(f"{USERS}/{member.user_id}/roles", headers=admin_headers).json()["data"]
    assert [r["role_name"] for r in roles] == ["新角色"]


def test_remove_user_roles(
    client, admin, member, admin_headers, make_group, make_role
):
    group = make_group("移除角色分组")
    role = make_role(group.group_id, name="待移除角色")
    client.post(
        f"{USERS}/{member.user_id}/roles", json=[role.role_id], headers=admin_headers
    )

    resp = client.request(
        "DELETE",
        f"{USERS}/{member.user_id}/roles",
        json=[role.role_id],
        headers=admin_headers,
    )

    assert resp.status_code == 200
    assert resp.json()["message"] == "角色移除成功"
    assert resp.json()["data"] == []
    assert client.get(f"{USERS}/{member.user_id}/roles", headers=admin_headers).json()["data"] == []


def test_user_job_not_assigned_is_404(client, admin, member, admin_headers):
    resp = client.get(f"{USERS}/{member.user_id}/job", headers=admin_headers)

    assert resp.status_code == 404
    assert resp.json()["message"] == "用户未分配岗位"


def test_user_job_returns_assigned_jobs(client, admin, member, admin_headers, db):
    """R2 修好之后：分配了岗位的用户拿到列表，而不是 500。"""
    from app.models.job import Job
    from app.models.user_job import UserJob

    job = Job(job_name="SRE", job_code="SRE-001")
    db.add(job)
    db.commit()
    db.add(UserJob(user_id=member.user_id, job_id=job.job_id))
    db.commit()

    resp = client.get(f"{USERS}/{member.user_id}/job", headers=admin_headers)

    assert resp.status_code == 200
    assert [j["job_name"] for j in resp.json()["data"]] == ["SRE"]


def test_user_job_unknown_user_is_404(client, admin, admin_headers):
    resp = client.get(f"{USERS}/987654/job", headers=admin_headers)

    assert resp.status_code == 404
    assert resp.json()["message"] == "用户不存在"


# ─── R4：非数字工号不再让创建用户 500（已修） ─────────────────────────────


def test_create_user_when_existing_employee_id_is_non_numeric(
    client, admin, admin_headers, make_user
):
    make_user("legacy-user", employee_id="EMP001")

    resp = client.post(USERS, json=_create_payload(), headers=admin_headers)

    assert resp.status_code == 200
    assert resp.json()["data"]["employee_id"] == "9002"
