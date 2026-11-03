"""部门/组织 CRUD 与组织树相关用例。"""
ORGS = "/api/organizations"


def _payload(name: str, code: str = None, parent_id: int = None, level: int = 1, **kw):
    body = {"org_name": name, "org_type": 2, "level": level, "order_num": 0}
    if code is not None:
        body["org_code"] = code
    if parent_id is not None:
        body["parent_id"] = parent_id
    body.update(kw)
    return body


def test_create_root_organization(client, admin, admin_headers):
    resp = client.post(ORGS, json=_payload("泽布集团", code="ZEBRA"), headers=admin_headers)

    assert resp.status_code == 200
    body = resp.json()
    assert body["message"] == "创建组织成功"
    data = body["data"]
    assert data["org_name"] == "泽布集团"
    assert data["org_code"] == "ZEBRA"
    assert data["parent_id"] is None
    assert data["org_type"] == 2
    assert isinstance(data["org_id"], int)


def test_create_child_organization(client, admin, admin_headers, make_org):
    parent = make_org("研发中心", code="RD", level=1)

    resp = client.post(
        ORGS, json=_payload("后端组", code="RD-BE", parent_id=parent.org_id, level=2),
        headers=admin_headers,
    )

    assert resp.status_code == 200
    assert resp.json()["data"]["parent_id"] == parent.org_id
    assert resp.json()["data"]["level"] == 2


def test_create_organization_auto_generates_code(client, admin, admin_headers):
    resp = client.post(ORGS, json=_payload("自动编码部门"), headers=admin_headers)

    assert resp.status_code == 200
    code = resp.json()["data"]["org_code"]
    assert code.startswith("DEP-")
    assert code == f"DEP-{resp.json()['data']['org_id']:02d}"


def test_create_organization_duplicate_code_is_400(
    client, admin, admin_headers, make_org
):
    make_org("已有部门", code="DUP")

    resp = client.post(ORGS, json=_payload("重复编码部门", code="DUP"), headers=admin_headers)

    assert resp.status_code == 400
    assert resp.json() == {"code": 400, "message": "组织编码已存在", "data": None}


def test_create_organization_unknown_parent_is_404(client, admin, admin_headers):
    resp = client.post(
        ORGS, json=_payload("孤儿部门", code="ORPHAN", parent_id=987654), headers=admin_headers
    )

    assert resp.status_code == 404
    assert resp.json()["message"] == "父组织不存在"


def test_create_organization_requires_superuser(client, member, member_headers):
    resp = client.post(ORGS, json=_payload("越权部门", code="NOAUTH"), headers=member_headers)

    assert resp.status_code == 400
    assert resp.json()["message"] == "The user doesn't have enough privileges"


def test_organization_tree_structure(client, admin, admin_headers, make_org):
    root = make_org("泽布集团", code="ROOT", level=1)
    make_org("研发中心", code="ROOT-RD", parent_id=root.org_id, level=2)
    make_org("销售中心", code="ROOT-SALE", parent_id=root.org_id, level=2)

    resp = client.get(f"{ORGS}/tree", headers=admin_headers)

    assert resp.status_code == 200
    assert resp.json()["message"] == "获取组织树成功"
    tree = resp.json()["data"]
    assert len(tree) == 1
    assert tree[0]["org_name"] == "泽布集团"
    assert tree[0]["parent_id"] is None
    assert sorted(child["org_name"] for child in tree[0]["children"]) == ["研发中心", "销售中心"]
    assert all(child["children"] is None for child in tree[0]["children"])


def test_organization_tree_name_filter(client, admin, admin_headers, make_org):
    root = make_org("泽布集团", code="F-ROOT", level=1)
    make_org("研发中心", code="F-RD", parent_id=root.org_id, level=2)
    make_org("销售中心", code="F-SALE", parent_id=root.org_id, level=2)

    resp = client.get(f"{ORGS}/tree", params={"name": "研发"}, headers=admin_headers)

    assert resp.status_code == 200
    tree = resp.json()["data"]
    assert [org["org_name"] for org in tree] == ["泽布集团"]
    assert [child["org_name"] for child in tree[0]["children"]] == ["研发中心"]


def test_list_organizations(client, admin, admin_headers, make_org):
    make_org("甲部门", code="L-A")
    make_org("乙部门", code="L-B")

    resp = client.get(ORGS, headers=admin_headers)

    assert resp.status_code == 200
    assert [org["org_name"] for org in resp.json()["data"]] == ["甲部门", "乙部门"]


def test_list_organizations_requires_auth(client):
    assert client.get(ORGS).status_code == 401


def test_read_organization_detail(client, admin, admin_headers, make_org):
    org = make_org("详情部门", code="DETAIL")

    resp = client.get(f"{ORGS}/{org.org_id}", headers=admin_headers)

    assert resp.status_code == 200
    assert resp.json()["message"] == "获取组织详情成功"
    assert resp.json()["data"]["org_code"] == "DETAIL"


def test_read_organization_not_found(client, admin, admin_headers):
    resp = client.get(f"{ORGS}/987654", headers=admin_headers)

    assert resp.status_code == 404
    assert resp.json() == {"code": 404, "message": "组织不存在", "data": None}


def test_update_organization_success(client, admin, admin_headers, make_org):
    org = make_org("旧名称", code="UPD")

    resp = client.put(
        f"{ORGS}/{org.org_id}", json={"org_name": "新名称"}, headers=admin_headers
    )

    assert resp.status_code == 200
    assert resp.json()["message"] == "更新组织成功"
    assert resp.json()["data"]["org_name"] == "新名称"
    assert resp.json()["data"]["org_code"] == "UPD"


def test_update_organization_not_found(client, admin, admin_headers):
    resp = client.put(f"{ORGS}/987654", json={"org_name": "x"}, headers=admin_headers)

    assert resp.status_code == 404
    assert resp.json()["message"] == "组织不存在"


def test_update_organization_duplicate_code_is_400(
    client, admin, admin_headers, make_org
):
    make_org("编码占用部门", code="TAKEN")
    org = make_org("待改编码部门", code="FREE")

    resp = client.put(
        f"{ORGS}/{org.org_id}", json={"org_code": "TAKEN"}, headers=admin_headers
    )

    assert resp.status_code == 400
    assert resp.json()["message"] == "组织编码已存在"


def test_update_organization_cannot_be_own_parent(client, admin, admin_headers, make_org):
    org = make_org("自引用部门", code="SELF")

    resp = client.put(
        f"{ORGS}/{org.org_id}", json={"parent_id": org.org_id}, headers=admin_headers
    )

    assert resp.status_code == 400
    assert resp.json()["message"] == "组织不能成为自己的父组织"


def test_update_organization_parent_zero_moves_to_root(
    client, admin, admin_headers, make_org
):
    root = make_org("根部门", code="Z-ROOT")
    child = make_org("子部门", code="Z-CHILD", parent_id=root.org_id, level=2)

    resp = client.put(f"{ORGS}/{child.org_id}", json={"parent_id": 0}, headers=admin_headers)

    assert resp.status_code == 200
    assert resp.json()["data"]["parent_id"] is None


def test_delete_organization_with_children_is_400(
    client, admin, admin_headers, make_org
):
    root = make_org("有子部门", code="DEL-ROOT")
    make_org("被保护子部门", code="DEL-CHILD", parent_id=root.org_id, level=2)

    resp = client.delete(f"{ORGS}/{root.org_id}", headers=admin_headers)

    assert resp.status_code == 400
    assert resp.json()["message"] == "该组织下有子组织，不能删除"
    assert client.get(f"{ORGS}/{root.org_id}", headers=admin_headers).status_code == 200


def test_delete_leaf_organization_success(client, admin, admin_headers, make_org):
    org = make_org("待删叶子部门", code="DEL-LEAF")

    resp = client.delete(f"{ORGS}/{org.org_id}", headers=admin_headers)

    assert resp.status_code == 200
    assert resp.json()["message"] == "删除组织成功"
    assert client.get(f"{ORGS}/{org.org_id}", headers=admin_headers).status_code == 404


def test_delete_organization_not_found(client, admin, admin_headers):
    resp = client.delete(f"{ORGS}/987654", headers=admin_headers)

    assert resp.status_code == 404
    assert resp.json()["message"] == "组织不存在"


def test_delete_organization_requires_superuser(client, member, member_headers, make_org):
    org = make_org("越权删除部门", code="NOAUTH-DEL")

    resp = client.delete(f"{ORGS}/{org.org_id}", headers=member_headers)

    assert resp.status_code == 400
    assert resp.json()["message"] == "The user doesn't have enough privileges"
    assert client.get(f"{ORGS}/{org.org_id}", headers=member_headers).status_code == 200
