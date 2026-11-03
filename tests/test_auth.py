"""登录 / JWT / 鉴权依赖相关用例。"""
from datetime import datetime, timedelta, timezone

import pytest

LOGIN = "/api/login/access-token"
SWAGGER_LOGIN = "/api/login/swagger-token"
REFRESH = "/api/login/refresh-token"
PROTECTED = "/api/users"


def _decode(token: str) -> dict:
    from jose import jwt

    from app.core.config import settings

    return jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])


def test_login_success_returns_usable_token(client, member):
    resp = client.post(LOGIN, json={"username": "bob", "password": "secret123"})

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["message"] == "请求成功"
    assert body["data"]["token"].count(".") == 2
    assert body["data"]["refreshToken"].count(".") == 2
    assert body["data"]["token"] != body["data"]["refreshToken"]

    payload = _decode(body["data"]["token"])
    assert payload["sub"] == str(member.user_id)
    assert payload["exp"] > datetime.now(timezone.utc).timestamp()


def test_login_success_token_grants_access_to_protected_endpoint(client, member):
    token = client.post(LOGIN, json={"username": "bob", "password": "secret123"}).json()[
        "data"
    ]["token"]

    resp = client.get(PROTECTED, headers={"Authorization": f"Bearer {token}"})

    assert resp.status_code == 200
    assert resp.json()["data"]["total"] == 1
    assert resp.json()["data"]["records"][0]["username"] == "bob"


def test_login_records_client_ip(client, db, member):
    client.post(LOGIN, json={"username": "bob", "password": "secret123"})
    db.expire_all()

    assert db.get(type(member), member.user_id).last_ip == "testclient"


def test_swagger_form_login_success(client, member):
    resp = client.post(
        SWAGGER_LOGIN, data={"username": "bob", "password": "secret123"}
    )

    assert resp.status_code == 200
    body = resp.json()
    assert body["token_type"] == "bearer"
    assert _decode(body["access_token"])["sub"] == str(member.user_id)


def test_login_wrong_password_rejected(client, member):
    resp = client.post(LOGIN, json={"username": "bob", "password": "wrong-pass"})

    assert resp.status_code == 400
    assert resp.json() == {"code": 400, "message": "用户名或密码错误", "data": None}


def test_login_unknown_user_rejected(client):
    resp = client.post(LOGIN, json={"username": "ghost", "password": "secret123"})

    assert resp.status_code == 400
    assert resp.json()["message"] == "用户名或密码错误"
    assert resp.json()["data"] is None


def test_login_disabled_user_rejected(client, make_user):
    make_user("frozen", password="secret123", status="1")

    resp = client.post(LOGIN, json={"username": "frozen", "password": "secret123"})

    assert resp.status_code == 400
    assert resp.json()["message"] == "用户被禁用"


def test_login_swagger_disabled_user_rejected(client, make_user):
    make_user("frozen2", password="secret123", status="1")

    resp = client.post(SWAGGER_LOGIN, data={"username": "frozen2", "password": "secret123"})

    assert resp.status_code == 400
    assert resp.json()["message"] == "用户被禁用"


def test_login_missing_field_is_422(client):
    """请求体校验失败走 FastAPI 默认 handler（返回 detail 列表，非 {code,message,data}）。"""
    resp = client.post(LOGIN, json={"username": "bob"})

    assert resp.status_code == 422
    assert resp.json()["detail"][0]["loc"] == ["body", "UserLogin", "password"]
    assert resp.json()["detail"][0]["type"] == "missing"


def test_protected_endpoint_without_token_is_401(client):
    resp = client.get(PROTECTED)

    assert resp.status_code == 401
    assert resp.json() == {"code": 401, "message": "Not authenticated", "data": None}
    # 注：自定义 HTTPException handler 丢弃了 exc.headers，响应里没有 WWW-Authenticate
    assert "www-authenticate" not in resp.headers


def test_protected_endpoint_with_garbage_token_is_403(client):
    resp = client.get(PROTECTED, headers={"Authorization": "Bearer not-a-jwt"})

    assert resp.status_code == 403
    assert resp.json()["message"] == "Could not validate credentials"


def test_protected_endpoint_with_wrong_secret_is_403(client, member):
    from jose import jwt

    forged = jwt.encode(
        {"sub": str(member.user_id), "exp": datetime.now(timezone.utc) + timedelta(hours=1)},
        "attacker-secret",
        algorithm="HS256",
    )

    resp = client.get(PROTECTED, headers={"Authorization": f"Bearer {forged}"})

    assert resp.status_code == 403
    assert resp.json()["message"] == "Could not validate credentials"


def test_expired_token_is_403(client, member, auth_headers):
    headers = auth_headers(member, expires_delta=timedelta(seconds=-30))

    resp = client.get(PROTECTED, headers=headers)

    assert resp.status_code == 403
    assert resp.json()["message"] == "Could not validate credentials"


def test_token_of_missing_user_is_404(client):
    from app.core.security import create_access_token

    token = create_access_token(999999)

    resp = client.get(PROTECTED, headers={"Authorization": f"Bearer {token}"})

    assert resp.status_code == 404
    assert resp.json()["message"] == "User not found"


def test_inactive_user_token_is_400(client, make_user, auth_headers):
    frozen = make_user("frozen3", status="1")

    resp = client.get(PROTECTED, headers=auth_headers(frozen))

    assert resp.status_code == 400
    assert resp.json()["message"] == "Inactive user"


def test_token_payload_sub_is_int_coerced(client, member, auth_headers):
    """TokenPayload.sub 声明为 int，字符串 sub 必须被接受并正确解析。"""
    headers = auth_headers(member)
    token = headers["Authorization"].split(" ")[1]

    assert isinstance(_decode(token)["sub"], str)

    resp = client.get(f"/api/users/{member.user_id}", headers=headers)

    assert resp.status_code == 200
    assert resp.json()["data"]["user_id"] == member.user_id


# ─── 已知缺陷：安全模块 / 刷新令牌 ────────────────────────────────────────


@pytest.mark.xfail(
    strict=True,
    reason="BUG-1: security.verify_token 引用不存在的 settings.JWT_ALGORITHM，抛 AttributeError",
)
def test_security_verify_token_roundtrip():
    from app.core import security

    token = security.create_access_token(42)

    payload = security.verify_token(token)

    assert payload["sub"] == "42"


@pytest.mark.xfail(
    strict=True,
    reason="BUG-1: /api/login/refresh-token 调用 security.verify_token，正确令牌也返回 500",
)
def test_refresh_token_with_valid_token_returns_new_pair(client, member):
    login = client.post(LOGIN, json={"username": "bob", "password": "secret123"}).json()

    resp = client.post(REFRESH, json={"refreshToken": login["data"]["refreshToken"]})

    assert resp.status_code == 200
    assert resp.json()["data"]["token"].count(".") == 2


@pytest.mark.xfail(
    strict=True,
    reason="BUG-1: 非法刷新令牌本应 401，实际因 AttributeError 返回 500",
)
def test_refresh_token_with_invalid_token_is_401(client):
    resp = client.post(REFRESH, json={"refreshToken": "garbage"})

    assert resp.status_code == 401
    assert resp.json()["message"] == "无效的刷新令牌"
