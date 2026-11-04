"""重置 ZebraRBAC 用户口令（本机交互式，口令只在终端里输入，不经过聊天/日志）。

用法：
    cd F:/code/zebraops/ZebraRBAC
    ../.venv-rbac/Scripts/python.exe scripts/reset_password.py admin

行为：
    1) 从 F:/code/ZebraAgent/deploy/.env 读 PG 连接信息（缺哪个就用环境变量补）
    2) 交互式要新口令（getpass，输入不回显、不留历史）
    3) 用与登录校验相同的 bcrypt 重新哈希，写回 users.password
    4) 顺手把 status 置为 '0'（正常）、清空 disable_at，避免「口令对了但账号被禁」的假故障

为什么不用 create_admin.py：那个脚本只在用户不存在时创建，改不了已有口令。
"""
from __future__ import annotations

import getpass
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def load_env() -> None:
    """把 deploy/.env 里缺的变量补进环境（已存在的不覆盖）。"""
    env_file = Path(os.environ.get("ZEBRA_DEPLOY_ENV", "F:/code/ZebraAgent/deploy/.env"))
    if not env_file.is_file():
        return
    for raw in env_file.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip().removeprefix("export ").strip()
        os.environ.setdefault(key, value.strip().strip('"').strip("'"))


def main() -> int:
    if len(sys.argv) < 2:
        print("用法：python scripts/reset_password.py <用户名>")
        return 2
    username = sys.argv[1]
    load_env()
    # .env 里 PG_SERVER 可能是空的（本地默认连 127.0.0.1），空串会让 DSN 拼出 ":/5432"
    if not os.environ.get("PG_SERVER"):
        os.environ["PG_SERVER"] = "127.0.0.1:5432"

    sys.path.insert(0, "F:/code/zebraops/ZebraRBAC")
    os.chdir(ROOT)
    from app.core.security import get_password_hash  # noqa: PLC0415
    from app.db.session import SessionLocal  # noqa: PLC0415
    from app.models.user import User  # noqa: PLC0415

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == username).first()
        if not user:
            print(f"用户不存在：{username}")
            return 1

        pwd1 = getpass.getpass(f"为 {username} 设置新口令（输入不回显）：")
        if len(pwd1) < 6:
            print("口令太短（至少 6 位），已取消。")
            return 1
        pwd2 = getpass.getpass("再输入一次：")
        if pwd1 != pwd2:
            print("两次不一致，已取消。")
            return 1

        user.password = get_password_hash(pwd1)
        user.status = "0"
        user.disable_at = None
        db.commit()
        print(f"已重置 {username} 的口令；账号状态已置为正常。")
        return 0
    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(main())
