"""把「基础设施只读」角色收回成真正的只读：移除发布类写操作。

背景：
    2026-12 建账号默认挂这个角色（见 endpoints/users.py 的 DEFAULT_ROLE_NAME），
    随后发现它的功能点里混着 POST /cicd/api/deploys 等写操作——名字叫只读，
    实际能发版、能回滚、能取消别人的任务。默认角色能写，等于所有人都能写。

只删这 5 个（发布类写操作），不动别的：
    POST /cicd/api/deploys                     新建发布任务
    POST /cicd/api/deploys/batch               批量发布
    POST /cicd/api/deploys/{id}/cancel         取消任务
    POST /cicd/api/deploys/{id}/redeploy       重新发布
    POST /cicd/api/deploys/{id}/rollback       回滚

刻意保留的 POST（读语义，不是写）：
    /cicd/api/deploys/preview         发布前 dry-run 预览
    /cicd/api/deploys/preflight       发布前检查
    /rag/query                        检索（用 POST 只是因为带长查询）
    /rbac/favorites*                  个人收藏夹
    /job/api/approval-rules/preview   规则预览
    * /__agent_read                   agent 只读标记

用法：
    cd F:/code/zebraops/ZebraRBAC
    ./.venv/Scripts/python.exe scripts/fix_readonly_role.py            # 只报告，不改
    ./.venv/Scripts/python.exe scripts/fix_readonly_role.py --apply    # 真删
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

ROLE_NAME = "基础设施只读"

WRITE_URIS = {
    "/cicd/api/deploys",
    "/cicd/api/deploys/batch",
    "/cicd/api/deploys/{id}/cancel",
    "/cicd/api/deploys/{id}/redeploy",
    "/cicd/api/deploys/{id}/rollback",
}


def load_env() -> None:
    """补齐 deploy/.env 与 deploy/local/stack.env 里缺的变量（已存在的覆盖）。"""
    for path in (
        os.environ.get("ZEBRA_DEPLOY_ENV", "F:/code/ZebraAgent/deploy/.env"),
        "F:/code/ZebraAgent/deploy/local/stack.env",
    ):
        f = Path(path)
        if not f.is_file():
            continue
        for line in f.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true", help="真正删除（默认只报告）")
    parser.add_argument("--role", default=ROLE_NAME, help="角色名，默认「基础设施只读」")
    args = parser.parse_args()

    load_env()

    from app import models
    from app.db.session import SessionLocal

    db = SessionLocal()
    try:
        role = db.query(models.Role).filter(models.Role.role_name == args.role).first()
        if not role:
            print(f"找不到角色：{args.role}")
            return 2

        rows = (
            db.query(models.RoleFunction, models.Function)
            .join(models.Function, models.Function.func_id == models.RoleFunction.func_id)
            .filter(models.RoleFunction.role_id == role.role_id)
            .all()
        )
        hits = [
            (rf, fn)
            for rf, fn in rows
            if fn.method_type.upper() != "GET" and fn.uri in WRITE_URIS
        ]

        print(f"角色「{role.role_name}」(id={role.role_id}) 功能点 {len(rows)} 个")
        if not hits:
            print("已经是纯只读：没有需要移除的发布写操作。")
            return 0

        for rf, fn in hits:
            print(f"  将移除 #{fn.func_id:<4} {fn.method_type:<6} {fn.uri}")
        if not args.apply:
            print("\n（预演）加 --apply 才会真删。")
            return 0

        for rf, _fn in hits:
            db.delete(rf)
        db.commit()
        print(f"\n已移除 {len(hits)} 个功能点。")

        left = (
            db.query(models.RoleFunction, models.Function)
            .join(models.Function, models.Function.func_id == models.RoleFunction.func_id)
            .filter(models.RoleFunction.role_id == role.role_id)
            .all()
        )
        rest = [fn.uri for _rf, fn in left if fn.method_type.upper() != "GET" and fn.uri in WRITE_URIS]
        print(f"剩余功能点 {len(left)} 个；仍含发布写操作：{rest or '无'}")
        return 0 if not rest else 1
    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(main())
