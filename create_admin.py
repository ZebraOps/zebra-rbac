"""创建管理员账号（首次初始化用）。

口令不再写死在代码里：默认交互输入（不回显），也支持环境变量
ZEBRA_ADMIN_PASSWORD 供自动化使用。管理员已存在时不做修改 —— 改口令用
scripts/reset_password.py，避免这里静默覆盖线上账号。

用法：
    ../.venv-rbac/Scripts/python.exe create_admin.py
    ZEBRA_ADMIN_PASSWORD=... ../.venv-rbac/Scripts/python.exe create_admin.py   # 仅自动化/本地初始化
"""
import getpass
import os

from app.core.security import get_password_hash
from app.db.session import SessionLocal
from app.models.user import User


def _read_password() -> str | None:
    env_pwd = os.environ.get("ZEBRA_ADMIN_PASSWORD")
    if env_pwd:
        if len(env_pwd) < 6:
            print("ZEBRA_ADMIN_PASSWORD 太短（至少 6 位），已取消。")
            return None
        return env_pwd

    pwd = getpass.getpass("为 admin 设置口令（输入不回显）：")
    if len(pwd) < 6:
        print("口令太短（至少 6 位），已取消。")
        return None
    if pwd != getpass.getpass("再输入一次："):
        print("两次不一致，已取消。")
        return None
    return pwd


def create_admin() -> bool:
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.username == "admin").first()
        if admin:
            print("管理员用户已存在，未做修改。改口令请用：python scripts/reset_password.py admin")
            return False

        pwd = _read_password()
        if not pwd:
            return False

        admin = User(
            username="admin",
            nickname="系统管理员",
            email="admin@example.com",
            tel="13800000000",
            password=get_password_hash(pwd),
            superuser="0",  # 0 表示超级用户
            status="0",  # 0 表示正常状态
        )
        db.add(admin)
        db.commit()
        print("管理员用户创建成功。")
        return True
    finally:
        db.close()


if __name__ == "__main__":
    create_admin()
