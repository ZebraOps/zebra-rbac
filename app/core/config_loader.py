"""
配置加载器
优先级: Nacos 配置中心 > 环境变量 > .env 文件 > 默认值
"""
import logging
import os
import yaml
from typing import Optional, Any, Dict
from app.core.nacos_client import NacosClient

logger = logging.getLogger(__name__)


class ConfigLoader:
    """配置加载器，支持从 Nacos 和环境变量加载配置"""
    
    def __init__(self, nacos_client: Optional[NacosClient] = None):
        """
        初始化配置加载器
        
        Args:
            nacos_client: Nacos 客户端实例（可选）
        """
        self.nacos_client = nacos_client
        self.nacos_enabled = nacos_client is not None
        self._nacos_config_cache: Optional[Dict[str, Any]] = None
        
        if self.nacos_enabled:
            logger.info("配置加载器已启用 Nacos 配置中心")
            self._load_nacos_yaml_config()
        else:
            logger.info("配置加载器未启用 Nacos，将使用环境变量和默认值")
    
    def _load_nacos_yaml_config(self) -> None:
        """从 Nacos 加载 YAML 配置文件"""
        try:
            yaml_content = self.nacos_client.get_config("zebra-rbac.yaml", group="DEFAULT_GROUP")
            if yaml_content:
                self._nacos_config_cache = yaml.safe_load(yaml_content)
                logger.info("✓ 从 Nacos 加载 YAML 配置成功")
            else:
                logger.warning("Nacos 中未找到 zebra-rbac.yaml 配置")
                self._nacos_config_cache = {}
        except Exception as e:
            logger.error(f"加载 Nacos YAML 配置失败: {e}")
            self._nacos_config_cache = {}
    
    def _get_nested_config(self, path: str) -> Optional[Any]:
        """
        从 YAML 配置中获取嵌套字段
        
        Args:
            path: 配置路径，如 'database.host'
            
        Returns:
            配置值
        """
        if not self._nacos_config_cache:
            return None
        
        keys = path.split('.')
        value = self._nacos_config_cache
        
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return None
        
        return value
    
    def get_config(
        self,
        yaml_path: str,
        env_var_name: Optional[str] = None,
        default: Optional[str] = None
    ) -> Optional[str]:
        """
        按优先级获取配置：Nacos YAML > 环境变量 > 默认值
        
        Args:
            yaml_path: YAML 配置路径，如 'database.host'
            env_var_name: 环境变量名称（可选）
            default: 默认值
            
        Returns:
            配置值（字符串）
        """
        # 优先级 1: Nacos YAML 配置
        if self.nacos_enabled:
            nacos_value = self._get_nested_config(yaml_path)
            if nacos_value is not None:
                logger.debug(f"从 Nacos YAML 加载配置: {yaml_path}")
                return str(nacos_value)
        
        # 优先级 2: 环境变量
        if env_var_name:
            env_value = os.getenv(env_var_name)
            if env_value is not None:
                logger.debug(f"从环境变量加载配置: {env_var_name}")
                return env_value
        
        # 优先级 3: 默认值
        if default is not None:
            logger.debug(f"使用默认值: {yaml_path} = {str(default)[:20]}...")
            return default
        
        logger.warning(f"配置未找到: {yaml_path}, 环境变量: {env_var_name}")
        return None
    
    def load_database_config(self) -> dict:
        """
        加载数据库配置
        
        Returns:
            包含 host, user, password, db 的字典
        """
        config = {
            "host": self.get_config(
                "database.host",
                "PG_SERVER",
                "192.168.192.87:5432"
            ),
            "user": self.get_config(
                "database.user",
                "PG_USER",
                "postgres"
            ),
            "password": self.get_config(
                "database.password",
                "PG_PASSWORD",
                "postgres123"
            ),
            "db": self.get_config(
                "database.name",
                "PG_DB",
                "zebra_rbac"
            )
        }
        
        logger.info(f"数据库配置加载完成: host={config['host']}, db={config['db']}")
        return config
    
    def load_jwt_config(self) -> dict:
        """
        加载 JWT 配置
        
        Returns:
            包含 secret_key, access_expire, refresh_expire 的字典
        """
        config = {
            "secret_key": self.get_config(
                "jwt.secret_key",
                "SECRET_KEY",
                "dev-only-change-me="
            ),
            "access_expire_minutes": int(self.get_config(
                "jwt.access_token_expire_minutes",
                "ACCESS_TOKEN_EXPIRE_MINUTES",
                str(60 * 24 * 8)  # 8天
            )),
            "refresh_expire_minutes": int(self.get_config(
                "zebra.rbac.token.refresh-expire",
                "REFRESH_TOKEN_EXPIRE_MINUTES",
                str(60 * 24 * 7)  # 7天
            ))
        }
        
        logger.info("JWT 配置加载完成")
        return config
    
    def load_cors_config(self) -> list:
        """
        加载 CORS 配置
        
        Returns:
            允许的源列表
        """
        cors_origins_str = self.get_config(
            "zebra.rbac.cors-origins",
            "CORS_ORIGINS",
            ""
        )
        
        if not cors_origins_str:
            return []
        
        # 支持 JSON 格式或逗号分隔格式
        import json
        try:
            # 尝试解析为 JSON 数组
            origins = json.loads(cors_origins_str)
            if isinstance(origins, list):
                logger.info(f"CORS 配置加载完成: {len(origins)} 个源")
                return origins
        except json.JSONDecodeError:
            pass
        
        # 尝试解析为逗号分隔字符串
        if isinstance(cors_origins_str, str):
            origins = [origin.strip() for origin in cors_origins_str.split(",") if origin.strip()]
            logger.info(f"CORS 配置加载完成: {len(origins)} 个源")
            return origins
        
        return []
    
    def load_all_config(self) -> dict:
        """
        加载所有配置
        
        Returns:
            配置字典
        """
        config = {
            "database": self.load_database_config(),
            "jwt": self.load_jwt_config(),
            "cors": self.load_cors_config(),
            "api_prefix": self.get_config(
                "zebra.rbac.api-prefix",
                "API_V1_STR",
                "/api"
            )
        }
        
        logger.info("所有配置加载完成")
        return config


def create_nacos_client_from_env() -> Optional[NacosClient]:
    """
    从环境变量创建 Nacos 客户端
    
    环境变量:
        NACOS_SERVER_ADDR: Nacos 服务器地址（必需）
        NACOS_NAMESPACE: 命名空间 ID（默认空）
        NACOS_USERNAME: 用户名（默认 nacos）
        NACOS_PASSWORD: 密码（默认 nacos）
        NACOS_GROUP: 配置分组（默认 DEFAULT_GROUP）
    
    Returns:
        NacosClient 实例，如果未配置则返回 None
    """
    server_addr = os.getenv("NACOS_SERVER_ADDR")
    
    if not server_addr:
        logger.info("未配置 NACOS_SERVER_ADDR，跳过 Nacos 客户端初始化")
        return None
    
    try:
        client = NacosClient(
            server_addr=server_addr,
            namespace=os.getenv("NACOS_NAMESPACE", ""),
            username=os.getenv("NACOS_USERNAME", "nacos"),
            password=os.getenv("NACOS_PASSWORD", "nacos"),
            group=os.getenv("NACOS_GROUP", "DEFAULT_GROUP")
        )
        return client
    except Exception as e:
        logger.error(f"创建 Nacos 客户端失败: {e}")
        logger.warning("将使用环境变量和默认配置")
        return None
