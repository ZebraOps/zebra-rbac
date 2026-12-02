"""我的收藏 —— 按用户隔离、顺序保持、非法 key 拒绝。

这组用例守的是三件事：
  1) 每个人只能看到自己的收藏（越权是这类"个人数据"接口最常见的 bug）；
  2) 顺序即拖拽结果，PUT 整表替换后 GET 必须原样返回；
  3) 收藏一个不存在的菜单要被拒绝，而不是存一条永远点不动的记录。
"""
import pytest

from app import models


@pytest.fixture
def menus(db):
    """造三条真实菜单：校验逻辑会去 menus 表里查 key 是否存在。"""
    rows = [
        # 「首页」现在是 menus 表里的真实行（总览目录下的叶子），不再是前端独有
        # 目录节点（path 为空）：可见但不是页面，不该被收藏
        models.Menu(menu_key="overview", menu_name="总览", path=None, status="0", order_num=-1),
        models.Menu(menu_key="home", menu_name="首页", path="/home", status="0", order_num=0),
        models.Menu(menu_key="alert", menu_name="告警中心", path="/alerts", status="0", order_num=1),
        models.Menu(menu_key="jobs", menu_name="任务调度", path="/jobs", status="0", order_num=2),
        models.Menu(menu_key="playbooks", menu_name="处置预案", path="/playbooks", status="0", order_num=3),
    ]
    for r in rows:
        db.add(r)
    db.commit()
    return rows


def _get(client, headers):
    r = client.get("/api/favorites", headers=headers)
    assert r.status_code == 200, r.text
    return [x["menu_key"] for x in r.json()["data"]]


def test_empty_by_default(client, menus, member, auth_headers):
    assert _get(client, auth_headers(member)) == []


def test_save_keeps_order(client, menus, member, auth_headers):
    h = auth_headers(member)
    r = client.put("/api/favorites", headers=h, json={"keys": ["playbooks", "alert", "jobs"]})
    assert r.status_code == 200, r.text
    assert _get(client, h) == ["playbooks", "alert", "jobs"]


def test_replace_is_atomic(client, menus, member, auth_headers):
    h = auth_headers(member)
    client.put("/api/favorites", headers=h, json={"keys": ["alert", "jobs"]})
    client.put("/api/favorites", headers=h, json={"keys": ["jobs"]})
    assert _get(client, h) == ["jobs"]  # 上一次的两条必须被整表替换掉


def test_users_are_isolated(client, menus, member, make_user, auth_headers):
    other = make_user("carol", employee_id="9003")
    client.put("/api/favorites", headers=auth_headers(member), json={"keys": ["alert"]})
    client.put("/api/favorites", headers=auth_headers(other), json={"keys": ["jobs", "playbooks"]})

    assert _get(client, auth_headers(member)) == ["alert"]
    assert _get(client, auth_headers(other)) == ["jobs", "playbooks"]


def test_unknown_key_rejected(client, menus, member, auth_headers):
    r = client.put("/api/favorites", headers=auth_headers(member), json={"keys": ["alert", "no-such-menu"]})
    assert r.status_code == 400
    assert "no-such-menu" in r.text


def test_duplicates_collapsed_keep_first_order(client, menus, member, auth_headers):
    h = auth_headers(member)
    r = client.put("/api/favorites", headers=h, json={"keys": ["jobs", "alert", "jobs"]})
    assert r.status_code == 200
    assert _get(client, h) == ["jobs", "alert"]


def test_delete_reorders_remainder(client, menus, member, auth_headers):
    h = auth_headers(member)
    client.put("/api/favorites", headers=h, json={"keys": ["alert", "jobs", "playbooks"]})
    r = client.delete("/api/favorites/jobs", headers=h)
    assert r.status_code == 200
    rows = client.get("/api/favorites", headers=h).json()["data"]
    assert [x["menu_key"] for x in rows] == ["alert", "playbooks"]
    # 序号要连续，不能留空洞（否则前端拖拽后的下标会错位）
    assert [x["sort_order"] for x in rows] == [0, 1]


def test_directory_key_rejected(client, menus, member, auth_headers):
    """目录节点不能收藏：它没有 path，收藏后是一张点不动的卡。"""
    r = client.put("/api/favorites", headers=auth_headers(member), json={"keys": ["overview"]})
    assert r.status_code == 400
    assert "overview" in r.text


def test_home_key_allowed(client, menus, member, auth_headers):
    """「首页」是 menus 表里的真实行（总览目录下），与前端静态树同形。"""
    h = auth_headers(member)
    r = client.put("/api/favorites", headers=h, json={"keys": ["home"]})
    assert r.status_code == 200, r.text
    assert _get(client, h) == ["home"]


def test_add_is_idempotent(client, menus, member, auth_headers):
    h = auth_headers(member)
    client.post("/api/favorites/alert", headers=h)
    r = client.post("/api/favorites/alert", headers=h)
    assert r.status_code == 200
    assert r.json()["data"]["added"] is False
    assert _get(client, h) == ["alert"]


def test_requires_auth(client, menus):
    assert client.get("/api/favorites").status_code in (401, 403)
