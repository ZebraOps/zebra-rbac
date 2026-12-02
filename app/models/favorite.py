from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, UniqueConstraint

from app.db.session import Base


class UserFavorite(Base):
    """用户收藏的菜单（个人快捷入口）。

    为什么按用户存而不是按角色存：这是"我每天点哪几个"，同一角色的两个人
    关心的页面往往不同。所以权限走角色、收藏走个人。

    存 menu_key 而不是菜单 id：菜单重排/改名时 key 不变，收藏不会指向一条
    已经不存在的记录；渲染时前端拿 key 去菜单树里解析名称与路径。

    sort_order 即用户拖出来的顺序，写入时整表替换（见 PUT /favorites），
    避免并发拖拽时序号互相踩。
    """

    __tablename__ = "user_favorites"
    __table_args__ = (
        UniqueConstraint("user_id", "menu_key", name="uq_user_favorite"),
    )

    favorite_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False, index=True, comment="收藏归属用户")
    menu_key = Column(String(64), nullable=False, comment="菜单 key（menus.menu_key）")
    sort_order = Column(Integer, nullable=False, default=0, comment="用户排序位置，小在前")
    ctime = Column(DateTime, default=datetime.now)
