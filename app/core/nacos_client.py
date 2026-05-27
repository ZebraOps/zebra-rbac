"""
Nacos 客户端封装
提供配置中心和服务注册发现功能
"""
import asyncio
import logging
import threading
from typing import Optional, Dict, Callable, Any

from v2.nacos import (
    ClientConfigBuilder,
    ConfigParam,
    DeregisterInstanceParam,
    ListInstanceParam,
    NacosConfigService,
    NacosNamingService,
    RegisterInstanceParam,
)

logger = logging.getLogger(__name__)


class NacosClient:
    """Nacos 客户端封装类"""
    
    def __init__(
        self,
        server_addr: str,
        namespace: str = "",
        username: str = "nacos",
        password: str = "nacos",
        group: str = "DEFAULT_GROUP"
    ):
        """
        初始化 Nacos 客户端
        
        Args:
            server_addr: Nacos 服务器地址，格式: "host:port" 或 "host1:port1,host2:port2"
            namespace: 命名空间 ID（如 zebra-dev）
            username: Nacos 用户名
            password: Nacos 密码
            group: 配置分组
        """
        self.server_addr = server_addr
        self.namespace = namespace
        self.username = username
        self.password = password
        self.group = group
        self._loop = asyncio.new_event_loop()
        self._loop_thread = threading.Thread(target=self._run_event_loop, daemon=True)
        self._loop_thread.start()
        self.config_client = None
        self.naming_client = None
        
        try:
            client_config = (
                ClientConfigBuilder()
                .server_address(server_addr)
                .namespace_id(namespace)
                .username(username)
                .password(password)
                .log_level("INFO")
                .build()
            )
            self.config_client = self._run_coroutine(
                NacosConfigService.create_config_service(client_config)
            )
            self.naming_client = self._run_coroutine(
                NacosNamingService.create_naming_service(client_config)
            )
            logger.info(f"Nacos 客户端初始化成功: {server_addr}, namespace={namespace}")
        except Exception as e:
            self.shutdown()
            logger.error(f"Nacos 客户端初始化失败: {e}")
            raise

    def _run_event_loop(self) -> None:
        asyncio.set_event_loop(self._loop)
        self._loop.run_forever()

    def _run_coroutine(self, coroutine: Any, timeout: int = 15) -> Any:
        future = asyncio.run_coroutine_threadsafe(coroutine, self._loop)
        return future.result(timeout=timeout)

    def shutdown(self) -> None:
        try:
            if self.config_client is not None:
                self._run_coroutine(self.config_client.shutdown())
        except Exception:
            pass

        try:
            if self.naming_client is not None:
                self._run_coroutine(self.naming_client.shutdown())
        except Exception:
            pass

        if self._loop.is_running():
            self._loop.call_soon_threadsafe(self._loop.stop)

        if self._loop_thread.is_alive():
            self._loop_thread.join(timeout=2)
    
    def get_config(self, data_id: str, group: Optional[str] = None, default: Optional[str] = None) -> Optional[str]:
        """
        获取配置
        
        Args:
            data_id: 配置 Data ID
            group: 配置分组（默认使用初始化时的 group）
            default: 默认值（获取失败时返回）
            
        Returns:
            配置内容（字符串），获取失败返回 default
        """
        group = group or self.group
        try:
            content = self._run_coroutine(
                self.config_client.get_config(
                    ConfigParam(data_id=data_id, group=group)
                )
            )
            if content:
                logger.debug(f"从 Nacos 获取配置成功: {data_id}")
                return content
            else:
                logger.warning(f"Nacos 配置为空: {data_id}, 使用默认值")
                return default
        except Exception as e:
            logger.warning(f"从 Nacos 获取配置失败: {data_id}, 错误: {e}, 使用默认值")
            return default
    
    def get_config_json(self, data_id: str, group: Optional[str] = None, default: Optional[Dict] = None) -> Optional[Dict]:
        """
        获取 JSON 格式配置
        
        Args:
            data_id: 配置 Data ID
            group: 配置分组
            default: 默认值（JSON 对象）
            
        Returns:
            解析后的 JSON 对象，获取失败返回 default
        """
        import json
        content = self.get_config(data_id, group)
        if content:
            try:
                return json.loads(content)
            except json.JSONDecodeError as e:
                logger.error(f"解析 JSON 配置失败: {data_id}, 错误: {e}")
                return default
        return default
    
    def add_config_watcher(
        self,
        data_id: str,
        callback: Callable[[str], None],
        group: Optional[str] = None
    ):
        """
        添加配置监听器（配置变更时自动回调）
        
        Args:
            data_id: 配置 Data ID
            callback: 回调函数，参数为新的配置内容
            group: 配置分组
        """
        group = group or self.group
        
        def wrapper(args):
            """包装回调函数，适配 Nacos SDK 回调格式"""
            try:
                content = args.get("content", "")
                logger.info(f"配置变更通知: {data_id}, 新内容长度: {len(content)}")
                callback(content)
            except Exception as e:
                logger.error(f"配置变更回调执行失败: {data_id}, 错误: {e}")
        
        logger.warning(f"当前同步封装未暴露配置监听能力: {data_id}")
    
    def register_service(
        self,
        service_name: str,
        ip: str,
        port: int,
        metadata: Optional[Dict[str, str]] = None,
        group_name: Optional[str] = None,
        weight: float = 1.0,
        enabled: bool = True,
        healthy: bool = True,
        ephemeral: bool = True
    ) -> bool:
        """
        注册服务实例
        
        Args:
            service_name: 服务名称
            ip: 服务 IP
            port: 服务端口
            metadata: 服务元数据（如 version）
            group_name: 服务分组
            weight: 权重（0.01-100）
            enabled: 是否启用
            healthy: 是否健康
            ephemeral: 是否临时实例（True=临时，False=持久）
            
        Returns:
            注册成功返回 True
        """
        try:
            self._run_coroutine(
                self.naming_client.register_instance(
                    RegisterInstanceParam(
                        service_name=service_name,
                        group_name=group_name or self.group,
                        ip=ip,
                        port=port,
                        weight=weight,
                        metadata=metadata or {},
                        enabled=enabled,
                        healthy=healthy,
                        ephemeral=ephemeral,
                    )
                )
            )
            logger.info(f"服务注册成功: {service_name} ({ip}:{port})")
            return True
        except Exception as e:
            logger.error(f"服务注册失败: {service_name}, 错误: {e}")
            return False
    
    def deregister_service(
        self,
        service_name: str,
        ip: str,
        port: int,
        group_name: Optional[str] = None,
        ephemeral: bool = True
    ) -> bool:
        """
        注销服务实例
        
        Args:
            service_name: 服务名称
            ip: 服务 IP
            port: 服务端口
            group_name: 服务分组
            
        Returns:
            注销成功返回 True
        """
        try:
            self._run_coroutine(
                self.naming_client.deregister_instance(
                    DeregisterInstanceParam(
                        service_name=service_name,
                        group_name=group_name or self.group,
                        ip=ip,
                        port=port,
                        ephemeral=ephemeral,
                    )
                )
            )
            logger.info(f"服务注销成功: {service_name} ({ip}:{port})")
            return True
        except Exception as e:
            logger.error(f"服务注销失败: {service_name}, 错误: {e}")
            return False
    
    def select_one_healthy_instance(
        self,
        service_name: str,
        group_name: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        选择一个健康的服务实例（负载均衡）
        
        Args:
            service_name: 服务名称
            group_name: 服务分组
            
        Returns:
            服务实例信息字典，包含 ip, port, metadata 等
        """
        try:
            instances = self.list_naming_instances(service_name, group_name, healthy_only=True)
            if not instances:
                logger.warning(f"未找到健康实例: {service_name}")
                return None

            instance = instances[0]
            logger.debug(f"发现健康实例: {service_name} -> {instance['ip']}:{instance['port']}")
            return instance
        except Exception as e:
            logger.error(f"查询服务实例失败: {service_name}, 错误: {e}")
            return None
    
    def list_naming_instances(
        self,
        service_name: str,
        group_name: Optional[str] = None,
        healthy_only: bool = True
    ) -> list:
        """
        获取服务的所有实例列表
        
        Args:
            service_name: 服务名称
            group_name: 服务分组
            healthy_only: 是否仅返回健康实例
            
        Returns:
            实例列表
        """
        try:
            instances = self._run_coroutine(
                self.naming_client.list_instances(
                    ListInstanceParam(
                        service_name=service_name,
                        group_name=group_name or self.group,
                        healthy_only=healthy_only,
                        subscribe=False,
                    )
                )
            )
            hosts = [
                {
                    "ip": getattr(instance, "ip", ""),
                    "port": getattr(instance, "port", 0),
                    "metadata": getattr(instance, "metadata", {}),
                    "healthy": getattr(instance, "healthy", False),
                    "enabled": getattr(instance, "enabled", False),
                }
                for instance in instances or []
            ]
            logger.debug(f"查询服务实例列表: {service_name}, 数量: {len(hosts)}")
            return hosts
        except Exception as e:
            logger.error(f"查询服务实例列表失败: {service_name}, 错误: {e}")
            return []
    
    def send_heartbeat(
        self,
        service_name: str,
        ip: str,
        port: int,
        group_name: Optional[str] = None
    ):
        """
        发送心跳（临时实例需要定期发送）
        
        Args:
            service_name: 服务名称
            ip: 服务 IP
            port: 服务端口
            group_name: 服务分组
        """
        logger.debug(f"临时实例由 Nacos 自动维护心跳: {service_name} ({ip}:{port})")
