from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer

from app.db.session import Base


class RoleCollection(Base):
    """角色 × 知识库集合：限定这个角色能看到哪些集合里的文档。

    集合本体在 `zebra_rag.collections`，跨库只存 id，不建外键。
    语义与 role_repos 一致：用户取所有角色的并集；超管不受限。
    """

    __tablename__ = "role_collections"

    id = Column(Integer, primary_key=True, autoincrement=True)
    role_id = Column(Integer, ForeignKey("roles.role_id"), nullable=False, index=True)
    collection_id = Column(Integer, nullable=False, index=True, comment="zebra_rag.collections.collection_id")
    ctime = Column(DateTime, default=datetime.now)
