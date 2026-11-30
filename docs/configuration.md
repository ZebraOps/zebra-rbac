# 配置参考（本仓库）

来源：`config/configs.yaml` 或环境变量。密钥/DSN 类改完需重启。统一汇总见 `zebra-ops/docs/operations/config.md`。

| 变量 | 说明 |
|---|---|
| `SECRET_KEY` | JWT 签名密钥。RBAC 是签发方，网关/RAG 等验签方必须一致 |
| `ZEBRA_APP_DATABASEURL` | PostgreSQL（`zebra_rbac`），格式 `postgresql+psycopg2://user:pass@host/db` |
| `ZEBRA_INTERNAL_TOKEN` | 读平台配置的内部令牌（`/internal/settings/effective`） |
| `NACOS_*` | 可选配置中心 / 注册；不配则跳过 |

平台开关（`platform_config`，热生效）：`rbac.password.min_length`、`rbac.access_token_expire_minutes`。
