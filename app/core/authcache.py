"""权限缓存失效通知。

网关把「用户 → 权限集合」缓存在内存里（TTL 默认 300 秒）。RBAC 这边一改角色功能点、
角色项目分配、用户单独授权、用户角色关系，网关那份缓存就成了过期数据——最典型的症状是：
管理员在界面上取消了某个按钮权限，用户那边刷新页面后按钮还在。

所以 RBAC 的每个写操作成功后都要主动通知网关清缓存。不做「精确到用户」的失效：
改一个角色影响的是「所有持有该角色的用户」，反查既不一定实时（岗位/组织间接授权）也容易漏；
缓存条目数等于活跃用户数，全清的代价可以忽略，漏清的代价是「权限改了不生效」。
"""
from __future__ import annotations

import logging
import os

import httpx

logger = logging.getLogger(__name__)

GATEWAY_URL = os.environ.get("ZEBRA_GATEWAY_URL", "http://127.0.0.1:4121").rstrip("/")
INTERNAL_TOKEN = os.environ.get("ZEBRA_INTERNAL_TOKEN", "")

# 写操作语义：只有这些方法会动权限数据。GET/HEAD/OPTIONS 不清，避免每次列表查询都打一拍网关。
WRITE_METHODS = frozenset({"POST", "PUT", "PATCH", "DELETE"})

_warned = False


async def purge_auth_cache(reason: str = "") -> bool:
    """通知网关清空权限缓存。失败只记日志，绝不让它把业务请求带崩。"""
    global _warned
    if not INTERNAL_TOKEN:
        if not _warned:
            logger.warning("ZEBRA_INTERNAL_TOKEN 未配置，跳过权限缓存失效（网关会继续用旧权限直到 TTL 到期）")
            _warned = True
        return False
    try:
        async with httpx.AsyncClient(timeout=1.5) as client:
            resp = await client.post(
                f"{GATEWAY_URL}/__internal/purge-auth-cache",
                headers={"X-Internal-Token": INTERNAL_TOKEN},
                json={"reason": reason},
            )
        if resp.status_code == 200:
            logger.info("权限缓存已失效（%s）", reason or "写操作")
            return True
        logger.warning("权限缓存失效失败：HTTP %s %s", resp.status_code, resp.text[:120])
    except Exception as exc:  # noqa: BLE001 - 网关挂了不能连累 RBAC 的写操作
        logger.warning("权限缓存失效失败：%s: %s", type(exc).__name__, exc)
    return False
