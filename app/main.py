import logging
import os
import socket
from contextlib import asynccontextmanager
from http import HTTPStatus

from fastapi import FastAPI, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.v1.router import api_router
from app.core.config import settings

from app.middleware.request_timer import request_timer_middleware
from app.core.authcache import WRITE_METHODS, purge_auth_cache
from app.core.init_handler import init_system
from app.schemas import organization, position, user_organization

# 重建所有涉及循环引用的模型
organization.OrganizationTree.model_rebuild()
user_organization.UserOrganization.model_rebuild()

# 创建日志记录器
logger = logging.getLogger(__name__)

# 全局 Nacos 客户端实例
nacos_client = None


def get_local_ip() -> str:
    """获取本机 IP 地址"""
    try:
        # 尝试连接外部地址以获取本机 IP（不会真正建立连接）
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan event handler for application startup and shutdown
    """
    global nacos_client
    
    # ==================== Startup ====================
    init_system()
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        filename="logs/app.log",
        filemode="a"
    )

    # 添加控制台日志处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
    console_handler.setFormatter(formatter)
    logging.getLogger().addHandler(console_handler)

    logger.info("=" * 60)
    logger.info("ZebraRBAC 服务启动中...")
    logger.info("=" * 60)
    
    # 初始化 Nacos 客户端并注册服务
    if settings.NACOS_SERVER_ADDR:
        try:
            from app.core.config_loader import create_nacos_client_from_env
            
            nacos_client = create_nacos_client_from_env()
            
            if nacos_client:
                # 获取服务 IP 和端口
                service_ip = os.getenv("SERVICE_IP") or get_local_ip()
                service_port = int(os.getenv("SERVICE_PORT", "4122"))
                
                # 注册服务到 Nacos
                success = nacos_client.register_service(
                    service_name="zebra-rbac",
                    ip=service_ip,
                    port=service_port,
                    metadata={
                        "version": "1.0.0",
                        "endpoints": "/api",
                        "description": "ZebraRBAC 权限认证服务"
                    },
                    ephemeral=True,  # 临时实例，服务停止自动注销
                    healthy=True
                )
                
                if success:
                    logger.info(f"✓ 服务注册成功: zebra-rbac ({service_ip}:{service_port})")
                else:
                    logger.warning("✗ 服务注册失败，将以独立模式运行")
        except Exception as e:
            logger.error(f"Nacos 初始化失败: {e}")
            logger.warning("将以独立模式运行，不使用 Nacos 服务注册")
    else:
        logger.info("未配置 NACOS_SERVER_ADDR，跳过服务注册")
    
    logger.info("ZebraRBAC 服务启动完成")
    logger.info("=" * 60)
    
    yield
    
    # ==================== Shutdown ====================
    logger.info("=" * 60)
    logger.info("ZebraRBAC 服务关闭中...")
    
    # 注销 Nacos 服务
    if nacos_client:
        try:
            service_ip = os.getenv("SERVICE_IP") or get_local_ip()
            service_port = int(os.getenv("SERVICE_PORT", "4122"))
            
            success = nacos_client.deregister_service(
                service_name="zebra-rbac",
                ip=service_ip,
                port=service_port
            )

            if success:
                logger.info("✓ 服务注销成功")
            else:
                logger.warning("✗ 服务注销失败")
        except Exception as e:
            logger.error(f"服务注销失败: {e}")
        finally:
            try:
                nacos_client.shutdown()
            except Exception as e:
                logger.warning(f"Nacos 客户端关闭失败: {e}")
    
    logger.info("ZebraRBAC 服务已关闭")
    logger.info("=" * 60)


app = FastAPI(
    title="Zebra RBAC",
    description="RBAC管理系统API",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[str(origin) for origin in settings.CORS_ORIGINS],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 添加请求计时中间件
app.middleware("http")(request_timer_middleware)

@app.middleware("http")
async def invalidate_auth_cache_after_write(request: Request, call_next):
    """写操作成功后通知网关清权限缓存。

    放在中间件而不是逐个端点里加：权限数据散落在角色、功能点、项目分配、用户授权、
    用户角色等多张表上，逐个端点挂载一定会漏（新增一个端点就漏一个）。
    判据只看「方法 + 状态码」，与具体业务无关，所以不会随业务演进失效。
    """
    response = await call_next(request)
    if request.method in WRITE_METHODS and response.status_code < 400:
        path = request.url.path
        # 登录/刷新令牌不涉及权限数据变更，清缓存纯属浪费
        if not path.endswith(("/access-token", "/refresh-token", "/swagger-token")):
            await purge_auth_cache(f"{request.method} {path}")
    return response


# Prometheus 指标（/metrics，仅本机 127.0.0.1 可达；放最外层，统计所有请求）
from app.metrics import setup_metrics  # noqa: E402

setup_metrics(app, "zebra-rbac")

# 添加路由
app.include_router(api_router, prefix="/api")


# ─── 全局异常处理：统一返回 {code, message, data} 格式 ───

# 路由层错误（路由不存在 / 方法不允许）默认文案 → 中文可读文案。
# 只有 detail 仍是 Starlette 默认短语时才替换，业务自己写的 detail 原样保留。
_ROUTING_ERROR_MESSAGES = {
    404: "接口不存在",
    405: "方法不允许",
}


@app.exception_handler(HTTPException)
async def http_exception_handler(_request: Request, exc: HTTPException):
    """
    将 FastAPI HTTPException 统一转为 ResponseModel 格式，
    使前端只需解析 {code, message, data} 一种结构。

    注意保留 exc.headers：OAuth2PasswordBearer 抛 401 时会带
    ``WWW-Authenticate: Bearer``，丢掉它不符合 HTTP 认证规范。
    """
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "code": exc.status_code,
            "message": exc.detail if isinstance(exc.detail, str) else str(exc.detail),
            "data": None,
        },
        headers=getattr(exc, "headers", None),
    )


@app.exception_handler(StarletteHTTPException)
async def starlette_http_exception_handler(_request: Request, exc: StarletteHTTPException):
    """兜住 Starlette 默认 handler 的 404/405，同样套 {code, message, data} 信封。

    为什么不会影响业务语义：业务接口主动抛的是 fastapi.HTTPException，
    它是 StarletteHTTPException 的子类，会命中上面那个更具体的 handler
    （Starlette 按异常的 MRO 顺序查找 handler），所以「角色不存在」这类
    404 的 message 仍是业务原文，只有路由不存在/方法不允许才落到这里。
    """
    status_code = exc.status_code
    detail = exc.detail

    # detail 仍是 HTTP 状态码的英文默认短语（如 "Not Found"）时，换成中文文案；
    # Starlette 自己抛的 404/405 detail 就是这个短语，业务自填的 detail 不会匹配。
    try:
        default_phrase = HTTPStatus(status_code).phrase
    except ValueError:  # 非标准状态码没有默认短语
        default_phrase = None
    is_default_detail = not detail or (default_phrase is not None and detail == default_phrase)

    if is_default_detail and status_code in _ROUTING_ERROR_MESSAGES:
        message = _ROUTING_ERROR_MESSAGES[status_code]
    elif isinstance(detail, str) and detail:
        message = detail
    else:
        message = _ROUTING_ERROR_MESSAGES.get(status_code, "请求失败")

    return JSONResponse(
        status_code=status_code,
        content={"code": status_code, "message": message, "data": None},
        # 405 带 Allow、401 带 WWW-Authenticate，不能丢
        headers=getattr(exc, "headers", None),
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_request: Request, exc: RequestValidationError):
    """请求体/参数校验失败：同样返回 {code, message, data} 信封。

    message 保持字符串（前端按字符串展示），字段级明细放在 data 里，
    结构沿用 FastAPI 默认的 loc/msg/type，便于前端定位表单字段。
    """
    return JSONResponse(
        status_code=422,
        content={
            "code": 422,
            "message": "请求参数校验失败",
            "data": jsonable_encoder(exc.errors()),
        },
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(_request: Request, exc: Exception):
    """兜底：捕获所有未处理异常，避免返回 FastAPI 默认的 HTML 500。"""
    logger.exception("未处理异常: %s", exc)
    return JSONResponse(
        status_code=500,
        content={
            "code": 500,
            "message": "服务器内部错误",
            "data": None,
        },
    )


@app.get("/health")
async def root():
    return {"message": "Zebra RBAC is running."}
