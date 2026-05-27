from typing import List, Union, Optional
from pydantic import AnyHttpUrl, field_validator
from pydantic_settings import BaseSettings
import logging
import os

logger = logging.getLogger(__name__)


class Settings(BaseSettings):
    """
    应用配置类
    优先级: Nacos 配置中心 > 环境变量 > .env 文件 > 默认值
    """
    
    # Nacos 配置（可选，用于集成配置中心）
    NACOS_SERVER_ADDR: Optional[str] = None  # 如 "192.168.192.87:8848"
    NACOS_NAMESPACE: str = ""  # 如 "zebra-dev"
    NACOS_USERNAME: str = "nacos"
    NACOS_PASSWORD: str = "nacos"
    NACOS_GROUP: str = "DEFAULT_GROUP"
    
    # API 配置
    API_V1_STR: str = "/api"
    SECRET_KEY: str = "dev-only-change-me="
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 天
    REFRESH_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7天

    # CORS
    CORS_ORIGINS: List[AnyHttpUrl] = []

    @field_validator("CORS_ORIGINS", mode='before')
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return list(v) if isinstance(v, str) else v
        raise ValueError(v)

    # 数据库
    PG_SERVER: str = "192.168.192.87:5432"  # 添加默认值，防止初始化失败
    PG_USER: str = "postgres"
    PG_PASSWORD: str = "postgres123"
    PG_DB: str = "zebra_rbac"
    SQLALCHEMY_DATABASE_URI: Optional[str] = None

    @field_validator("SQLALCHEMY_DATABASE_URI", mode='before')
    def assemble_db_connection(cls, v: Optional[str], info) -> str:
        if isinstance(v, str):
            return v

        values = info.data
        return f"postgresql+psycopg2://{values.get('PG_USER')}:{values.get('PG_PASSWORD')}@{values.get('PG_SERVER')}/{values.get('PG_DB')}"

    model_config = {
        "env_file": ".env"
    }
    
    def reload_from_nacos(self):
        """
        从 Nacos 重新加载配置
        注意: 此方法应在 Nacos 客户端初始化后调用
        """
        if not self.NACOS_SERVER_ADDR:
            logger.info("未配置 NACOS_SERVER_ADDR，跳过从 Nacos 加载配置")
            return
        
        try:
            from app.core.config_loader import create_nacos_client_from_env, ConfigLoader
            
            nacos_client = create_nacos_client_from_env()
            if not nacos_client:
                logger.warning("Nacos 客户端初始化失败，使用默认配置")
                return
            
            config_loader = ConfigLoader(nacos_client)
            nacos_config = config_loader.load_all_config()
            
            # 更新数据库配置
            db_config = nacos_config["database"]
            self.PG_SERVER = db_config["host"]
            self.PG_USER = db_config["user"]
            self.PG_PASSWORD = db_config["password"]
            self.PG_DB = db_config["db"]
            
            # 更新 JWT 配置
            jwt_config = nacos_config["jwt"]
            self.SECRET_KEY = jwt_config["secret_key"]
            self.ACCESS_TOKEN_EXPIRE_MINUTES = jwt_config["access_expire_minutes"]
            self.REFRESH_TOKEN_EXPIRE_MINUTES = jwt_config["refresh_expire_minutes"]
            
            # 更新 CORS 配置
            self.CORS_ORIGINS = nacos_config["cors"]
            
            # 更新 API 前缀
            self.API_V1_STR = nacos_config["api_prefix"]
            
            # 重新组装数据库连接字符串
            self.SQLALCHEMY_DATABASE_URI = f"postgresql+psycopg2://{self.PG_USER}:{self.PG_PASSWORD}@{self.PG_SERVER}/{self.PG_DB}"
            
            logger.info("从 Nacos 加载配置成功")
            logger.info(f"  - 数据库: {self.PG_SERVER}/{self.PG_DB}")
            logger.info(f"  - CORS 源: {len(self.CORS_ORIGINS)} 个")
            logger.info(f"  - Token 过期时间: {self.ACCESS_TOKEN_EXPIRE_MINUTES} 分钟")
            
        except Exception as e:
            logger.error(f"从 Nacos 加载配置失败: {e}")
            logger.warning("将使用环境变量和默认配置")


# 创建全局配置实例
settings = Settings()

# 尝试从 Nacos 加载配置（如果配置了 NACOS_SERVER_ADDR）
if os.getenv("NACOS_SERVER_ADDR"):
    try:
        settings.reload_from_nacos()
    except Exception as e:
        logger.error(f"初始化时从 Nacos 加载配置失败: {e}")
