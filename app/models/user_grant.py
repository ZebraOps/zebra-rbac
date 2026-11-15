from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, UniqueConstraint

from app.db.session import Base


class UserGrant(Base):
    """用户级授权：在角色之外，单独给某个用户追加权限。

    语义是**只加不减**（allow-only union）：
      用户最终权限 = 角色权限 ∪ 用户级授权

    不提供 deny 是刻意的——一旦允许"角色给了但用户被拒"，排查任何一个 403 都要先看
    两层互相抵消的关系，最后没人说得清某个按钮为什么不见了。要收窄粒度就换更小的角色。

    四类目标：
      repo      项目（zebra_cicd.repos.id，跨库只存整数）
      function  功能点（functions.func_id，method+uri）
      menu      菜单（menus.menu_id）
      component 组件/按钮（components.component_id）
    """

    __tablename__ = "user_grants"
    __table_args__ = (
        UniqueConstraint("user_id", "target_type", "target_id", name="uq_user_grant"),
    )

    user_grant_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False, index=True, comment="被授权的用户")
    target_type = Column(String(32), nullable=False, index=True, comment="repo/function/menu/component")
    target_id = Column(Integer, nullable=False, comment="对应表的 id（跨库不建外键）")
    granted_by = Column(String(64), comment="谁授的（用户名）")
    ctime = Column(DateTime, default=datetime.now)
