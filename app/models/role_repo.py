from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer

from app.db.session import Base


class RoleRepo(Base):
    """角色 × 项目（仓库）授权。

    项目本体在 zebra_cicd.repos 里，跨库，所以这里只存 repo_id，不建外键
    （外键会逼着两个库同实例，部署时不一定成立）。
    """

    __tablename__ = "role_repos"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    role_id = Column(Integer, ForeignKey("roles.role_id"), index=True)
    repo_id = Column(Integer, index=True, comment="zebra_cicd.repos.id")
    ctime = Column(DateTime, default=datetime.now, comment="创建时间")
    utime = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")
