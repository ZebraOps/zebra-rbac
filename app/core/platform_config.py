"""平台配置的读客户端（RBAC 侧）。

与 RAG 的 `remote_config` 分工不同：那边是**覆盖 Settings 字段**（配置项多、需要热改行为），
这边只需要几个孤立的值（密码长度、token 有效期），所以做成一事一取的
`get_int(key, default)`，30 秒 TTL，拉不到就用默认值。

刻意不做的事（避免过度设计）：
- 不缓存全量配置，不做 schema 注册，不做版本协商
- 不走后台线程轮询：请求到来时按 TTL 判断要不要刷新，没有请求就不花资源
"""
from __future__ import annotations

import logging
import os
import threading
import time

import httpx

logger = logging.getLogger(__name__)

URL = os.environ.get("ZEBRA_SETTINGS_URL", "http://127.0.0.1:4125/internal/settings/effective")
TTL = float(os.environ.get("ZEBRA_CONFIG_TTL_SECONDS", "30"))

_lock = threading.Lock()
_cache: dict[str, str] = {}
_fetched_at = 0.0
_error = ""


def _refresh() -> None:
    global _cache, _fetched_at, _error
    token = os.environ.get("ZEBRA_INTERNAL_TOKEN")
    if not token:
        _error = "未配置 ZEBRA_INTERNAL_TOKEN，用代码默认值"
        _fetched_at = time.time()
        return
    try:
        resp = httpx.get(URL, params={"service": "rbac"},
                         headers={"X-Internal-Token": token}, timeout=3.0)
        if resp.status_code == 200:
            values = (resp.json() or {}).get("values") or {}
            _cache, _error = values, ""
        else:
            _error = f"HTTP {resp.status_code}"
    except Exception as exc:                     # noqa: BLE001
        _error = f"{type(exc).__name__}: {exc}"[:160]
        logger.debug("拉取平台配置失败，继续用缓存/默认值：%s", exc)
    finally:
        _fetched_at = time.time()


def _value(key: str) -> str | None:
    with _lock:
        if time.time() - _fetched_at > TTL:
            _refresh()
        return _cache.get(key)


def get_int(key: str, default: int) -> int:
    raw = _value(key)
    if raw is None or str(raw).strip() == "":
        return default
    try:
        return int(str(raw).strip())
    except ValueError:
        logger.warning("平台配置 %s=%r 不是整数，用默认值 %s", key, raw, default)
        return default


def get_str(key: str, default: str = "") -> str:
    raw = _value(key)
    return default if raw is None or raw == "" else str(raw)


def get_bool(key: str, default: bool = False) -> bool:
    raw = _value(key)
    if raw is None:
        return default
    return str(raw).strip().lower() in ("1", "true", "yes", "on")


def status() -> dict:
    with _lock:
        return {"cached_keys": len(_cache), "fetched_at": _fetched_at, "error": _error}
