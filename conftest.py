"""ZebraRBAC 测试夹具（只新增文件，不改生产代码）。

安全约束：
* 环境变量必须在 **任何 app.* 导入之前** 设置——app.core.config 在导入时就实例化
  Settings，app.db.session 紧接着用该配置创建 engine。
* PG_DB 被硬性锁定为 zebra_rbac_test，并在导入后二次校验，绝不允许连到生产库。
* 数据库账号密码从 deploy/.env 读取，不打印、不落盘。
"""
import itertools
import os
import re

import pytest

# ─── 1. 环境变量（必须先于任何 app.* 导入） ────────────────────────────────
os.environ.pop("NACOS_SERVER_ADDR", None)  # 测试环境不连配置中心

_DEPLOY_ENV = os.environ.get("ZEBRA_DEPLOY_ENV", "F:/code/ZebraAgent/deploy/.env")


def _native_path(path: str) -> str:
    """把 MSYS 风格 /f/xxx 转成 Windows 原生可读的 F:/xxx。"""
    return re.sub(r"^/([A-Za-z])/", lambda m: f"{m.group(1)}:/", path)


def _read_env_file(path: str) -> dict:
    path = _native_path(path)
    if not os.path.isfile(path):
        return {}
    from dotenv import dotenv_values

    return {k: v for k, v in dotenv_values(path).items() if v}


_deploy_env = _read_env_file(_DEPLOY_ENV)
# stack.env 里有本机的真实端口（PG 发布在 15432）；缺了它测试会去连 5432 然后一片 OperationalError
_stack_env = _read_env_file(os.path.join(os.path.dirname(_native_path(_DEPLOY_ENV)), "local", "stack.env"))
for _key in ("PG_USER", "PG_PASSWORD", "PG_SERVER", "PG_PORT"):
    if not os.environ.get(_key):
        _val = _deploy_env.get(_key) or _stack_env.get(_key)
        if _val:
            os.environ[_key] = _val

os.environ["PG_DB"] = "zebra_rbac_test"  # 硬性锁定：只允许测试库
os.environ.setdefault("PG_SERVER", "127.0.0.1")
if ":" not in os.environ["PG_SERVER"]:
    os.environ["PG_SERVER"] += ":" + os.environ.get("PG_PORT", "5432")
_uri_override = os.environ.get("SQLALCHEMY_DATABASE_URI")
if _uri_override and "zebra_rbac_test" not in _uri_override:
    os.environ.pop("SQLALCHEMY_DATABASE_URI")

# ─── 2. 导入应用（此时配置已固定） ────────────────────────────────────────
from app.core.config import settings  # noqa: E402
from app.db.session import Base, engine, get_db  # noqa: E402
import app.models  # noqa: E402,F401  注册全部表到 Base.metadata

_DB_NAME = "zebra_rbac_test"
if settings.PG_DB != _DB_NAME or not (settings.SQLALCHEMY_DATABASE_URI or "").endswith(
    f"/{_DB_NAME}"
) or engine.url.database != _DB_NAME:
    pytest.exit(
        f"拒绝在非测试库上运行：PG_DB={settings.PG_DB!r}, "
        f"engine.database={engine.url.database!r}（期望 {_DB_NAME}）",
        returncode=3,
    )


# ─── 3. 数据库 schema 与隔离 ──────────────────────────────────────────────
@pytest.fixture(scope="session", autouse=True)
def schema():
    """整个测试会话开始时建表，结束时清空表结构。"""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="session", autouse=True)
def fast_bcrypt():
    """测试内降低 bcrypt 轮数（只替换运行时对象，不改生产代码）以缩短夹具耗时。"""
    from passlib.context import CryptContext

    from app.core import security

    original = security.pwd_context
    security.pwd_context = CryptContext(schemes=["bcrypt"], bcrypt__rounds=4)
    yield
    security.pwd_context = original


@pytest.fixture(autouse=True)
def clean_db(schema):
    """每个测试前 TRUNCATE 所有表，保证用例之间互不干扰（含自增主键）。"""
    from sqlalchemy import text

    tables = ", ".join(f'"{t.name}"' for t in Base.metadata.sorted_tables)
    with engine.begin() as conn:
        conn.execute(text(f"TRUNCATE {tables} RESTART IDENTITY CASCADE"))
    yield


@pytest.fixture
def db(clean_db):
    """直接操作数据库的会话（用于构造数据和校验副作用）。"""
    from sqlalchemy.orm import sessionmaker

    session_factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    session = session_factory()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client(clean_db):
    """TestClient，覆盖 get_db 依赖指向测试库；不触发 lifespan（不会连 Nacos）。"""
    from fastapi.testclient import TestClient
    from sqlalchemy.orm import sessionmaker

    from app.main import app

    session_factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    def _override_get_db():
        session = session_factory()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = _override_get_db
    try:
        # raise_server_exceptions=False：让 500 以响应形式返回，便于断言错误分支
        yield TestClient(app, raise_server_exceptions=False)
    finally:
        app.dependency_overrides.pop(get_db, None)


# ─── 4. 数据工厂 ─────────────────────────────────────────────────────────
@pytest.fixture
def make_user(db):
    """创建用户。employee_id 默认使用 9xxx 数字（crud.user.create 会把它 cast(Integer)）。"""
    from app.core.security import get_password_hash
    from app.models.user import User

    seq = itertools.count(1)

    def _make(
        username: str,
        *,
        password: str = "secret123",
        superuser: str = "10",
        status: str = "0",
        email: str = None,
        nickname: str = None,
        employee_id: str = None,
        department: str = "研发部",
    ):
        user = User(
            username=username,
            nickname=nickname or f"{username}-昵称",
            email=email if email is not None else f"{username}@example.com",
            employee_id=employee_id if employee_id is not None else f"9{next(seq):03d}",
            password=get_password_hash(password),
            superuser=superuser,
            status=status,
            department=department,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    return _make


@pytest.fixture
def admin(make_user):
    """超级管理员（superuser == "0"）。"""
    return make_user("admin", superuser="0", employee_id="9001")


@pytest.fixture
def member(make_user):
    """普通用户（superuser == "10"）。"""
    return make_user("bob", employee_id="9002")


@pytest.fixture
def auth_headers():
    """根据用户对象生成 Bearer 请求头。"""
    from app.core.security import create_access_token

    def _headers(user, expires_delta=None):
        token = create_access_token(user.user_id, expires_delta=expires_delta)
        return {"Authorization": f"Bearer {token}"}

    return _headers


@pytest.fixture
def admin_headers(admin, auth_headers):
    return auth_headers(admin)


@pytest.fixture
def member_headers(member, auth_headers):
    return auth_headers(member)


@pytest.fixture
def make_group(db):
    from app.models.group import Group

    def _make(name: str = "默认分组", status: str = "0"):
        group = Group(group_name=name, description="测试分组", status=status)
        db.add(group)
        db.commit()
        db.refresh(group)
        return group

    return _make


@pytest.fixture
def make_role(db):
    from app.models.role import Role

    def _make(group_id: int, name: str = "测试角色", status: str = "0", desc: str = "测试角色描述"):
        role = Role(
            role_name=name,
            role_desc=desc,
            group_id=group_id,
            status=status,
            group="",
        )
        db.add(role)
        db.commit()
        db.refresh(role)
        return role

    return _make


@pytest.fixture
def make_function(db):
    from app.models.function import Function

    def _make(group_id: int, name: str = "用户查询", uri: str = None, method: str = "GET"):
        function = Function(
            func_name=name,
            uri=uri or f"/api/test/{name}",
            method_type=method,
            group_id=group_id,
            status="0",
        )
        db.add(function)
        db.commit()
        db.refresh(function)
        return function

    return _make


@pytest.fixture
def make_org(db):
    from app.models.organization import Organization

    def _make(name: str, code: str = None, parent_id: int = None, level: int = 1):
        org = Organization(
            org_name=name,
            org_code=code,
            parent_id=parent_id,
            level=level,
            order_num=0,
            org_type=2,
        )
        db.add(org)
        db.commit()
        db.refresh(org)
        return org

    return _make
