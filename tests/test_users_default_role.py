"""新建账号的默认角色，以及「不填邮箱」的回归。

背景：首页的「平台状态 / 我的发布」是公开视图，任何登录账号都该看得到；
零角色账号连首页都只能看到「尚未授权任何模块」。所以创建账号时没指定角色
就兜一个「基础设施只读」。同时修掉一个老 bug：email 为空时用 None 去查重，
会命中库里另一行 email IS NULL 的账号，报「此邮箱已被注册」。
"""

import pytest

from app import models
from app.core.security import get_password_hash

USERS = "/api/users"


def _payload(**overrides):
    payload = {
        "username": "newbie",
        "nickname": "新人",
        "password": "newbie-pass-1",
        "superuser": "10",
    }
    payload.update(overrides)
    return payload


@pytest.fixture
def readonly_role(db):
    role = models.Role(role_name="基础设施只读", role_desc="默认角色", status="0")
    db.add(role)
    db.commit()
    db.refresh(role)
    return role


def test_create_user_without_roles_gets_readonly_role(client, db, admin_headers, readonly_role):
    resp = client.post(USERS, json=_payload(), headers=admin_headers)

    assert resp.status_code == 200, resp.text
    user = db.query(models.User).filter(models.User.username == "newbie").first()
    assert user is not None
    links = db.query(models.UserRole).filter(models.UserRole.user_id == user.user_id).all()
    assert [link.role_id for link in links] == [readonly_role.role_id]


def test_create_user_with_explicit_roles_keeps_them(client, db, admin_headers, readonly_role):
    other = models.Role(role_name="基础设施运维", role_desc="显式指定", status="0")
    db.add(other)
    db.commit()
    db.refresh(other)

    resp = client.post(USERS, json=_payload(role_ids=[other.role_id]), headers=admin_headers)

    assert resp.status_code == 200, resp.text
    user = db.query(models.User).filter(models.User.username == "newbie").first()
    links = db.query(models.UserRole).filter(models.UserRole.user_id == user.user_id).all()
    assert [link.role_id for link in links] == [other.role_id]


def test_create_user_with_empty_roles_stays_roleless(client, db, admin_headers, readonly_role):
    """显式传 `role_ids: []` = 真的不要角色，不能兜底成「基础设施只读」。

    省略 role_ids 和传空数组是两种意图：前者「按默认来」，后者「就要一个没有任何
    角色的账号」。之前 `if not role_ids` 把两者混为一谈，导致权限冒烟测试里的
    「无角色用户」实际带着只读角色，矩阵最后一行全部失真、push 闸门长期红。
    """
    resp = client.post(USERS, json=_payload(role_ids=[]), headers=admin_headers)

    assert resp.status_code == 200, resp.text
    user = db.query(models.User).filter(models.User.username == "newbie").first()
    links = db.query(models.UserRole).filter(models.UserRole.user_id == user.user_id).all()
    assert links == []


def test_create_two_users_without_email(client, db, admin_headers):
    """第二个免邮箱账号建不出来是历史 bug：get_by_email(None) 命中了前一行。"""
    old = models.User(
        username="old-no-mail",
        nickname="老账号",
        email=None,
        password=get_password_hash("old-pass-1"),
        status="0",
        superuser="10",
    )
    db.add(old)
    db.commit()

    resp = client.post(USERS, json=_payload(), headers=admin_headers)

    assert resp.status_code == 200, resp.text
    assert resp.json()["message"] == "用户创建成功"
