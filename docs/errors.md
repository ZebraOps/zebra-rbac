# 错误码（本仓库）

通用约定（HTTP 语义、信封结构、CORS 空 body 403 等）见 `zebra-ops/docs/errors.md`。以下为本仓库特有：


| 场景 | 返回 | 说明 |
|---|---|---|
| 登录失败 | 401 | 用户名或密码错误 |
| 无功能点权限 | 403 | 网关据此判定 |
| 参数校验失败 | 422/400 | 如 email 格式（写入走 EmailStr） |
| 唯一约束冲突 | 400/409 | 如重复用户名、同 group 重名 |
| 令牌过期 | 401 | 走 refresh-token 续期 |

> 平台统一错误约定：`zebra-ops/docs/errors.md`。
