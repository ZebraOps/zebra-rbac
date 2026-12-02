# app/api/v1/endpoints/favorites.py
"""
我的收藏（个人菜单收藏）

边界很明确：**只操作「当前登录用户自己」的那一份**。
user_id 一律从 token 取，绝不接受客户端传入 —— 否则一个 500 人的平台里，
任何人都能改别人的收藏，而且出了问题看不出是谁的手笔。
"""
from typing import Any, List

from fastapi import APIRouter, Body, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app import models
from app.schemas.response import ResponseModel as Response
from app.api.dependencies import get_current_active_user
from app.db.session import get_db

router = APIRouter()


class FavoriteIn(BaseModel):
    """整表替换：前端拖完顺序一次性提交，天然带顺序语义。"""

    keys: List[str] = Field(default_factory=list, description="按显示顺序排列的菜单 key")


def _rows(db: Session, user_id: int) -> List[models.UserFavorite]:
    return (
        db.query(models.UserFavorite)
        .filter(models.UserFavorite.user_id == user_id)
        .order_by(models.UserFavorite.sort_order.asc(), models.UserFavorite.favorite_id.asc())
        .all()
    )


# 前端静态菜单树里有、menus 表里没有的 key。
# 具体就一个：「总览」组下的「首页」。前端 staticMenus 是 总览 > 首页 两级，
# 而 DB 里总览本身就是叶子（path=/home，path 有唯一约束，加不了第二个 /home）。
# 超管看的是前端静态树（所以会收藏 home），普通用户看的是 DB 树（收藏 overview）；
# 两种都得能存，否则超管收藏首页会被 400 拒掉。等菜单树对齐后再删这张表。
FRONTEND_ONLY_KEYS = {"home"}


def _validate_keys(db: Session, keys: List[str]) -> List[str]:
    """只接受菜单树里真实存在的 key。

    不静默丢弃而是直接 400：收藏一个不存在的菜单，页面会渲染出一条点不动的
    空行，用户以为"收藏坏了"。宁可当场拒绝。
    """
    if not keys:
        return []
    known = {
        k for (k,) in db.query(models.Menu.menu_key).filter(models.Menu.menu_key.in_(keys)).all()
    } | {k for k in keys if k in FRONTEND_ONLY_KEYS}
    unknown = [k for k in keys if k not in known]
    if unknown:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"未知菜单：{', '.join(unknown[:5])}",
        )
    # 去重但保留首次出现的顺序（拖拽时同一项可能被重复提交）
    seen, out = set(), []
    for k in keys:
        if k not in seen:
            seen.add(k)
            out.append(k)
    return out


@router.get("", response_model=Response[List[dict]])
@router.get("/", response_model=Response[List[dict]], include_in_schema=False)
def list_favorites(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user),
) -> Any:
    """当前用户的收藏，按用户自己拖出来的顺序。"""
    rows = _rows(db, current_user.user_id)
    return Response(data=[{"menu_key": r.menu_key, "sort_order": r.sort_order} for r in rows])


@router.put("", response_model=Response[dict])
@router.put("/", response_model=Response[dict], include_in_schema=False)
def replace_favorites(
    payload: FavoriteIn = Body(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user),
) -> Any:
    """整表替换当前用户的收藏（拖拽排序、批量添加都走这里）。"""
    keys = _validate_keys(db, payload.keys)

    db.query(models.UserFavorite).filter(models.UserFavorite.user_id == current_user.user_id).delete()
    for i, key in enumerate(keys):
        db.add(models.UserFavorite(user_id=current_user.user_id, menu_key=key, sort_order=i))
    db.commit()

    return Response(data={"count": len(keys), "keys": keys}, message="ok")


@router.post("/{menu_key}", response_model=Response[dict])
def add_favorite(
    menu_key: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user),
) -> Any:
    """追加一条到末尾（幂等：已收藏则原样返回）。"""
    _validate_keys(db, [menu_key])
    rows = _rows(db, current_user.user_id)
    if any(r.menu_key == menu_key for r in rows):
        return Response(data={"count": len(rows), "added": False})
    db.add(models.UserFavorite(user_id=current_user.user_id, menu_key=menu_key, sort_order=len(rows)))
    db.commit()
    return Response(data={"count": len(rows) + 1, "added": True})


@router.delete("/{menu_key}", response_model=Response[dict])
def remove_favorite(
    menu_key: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user),
) -> Any:
    """移除一条；顺带重排剩余项的 sort_order，避免序号出现空洞。"""
    db.query(models.UserFavorite).filter(
        models.UserFavorite.user_id == current_user.user_id,
        models.UserFavorite.menu_key == menu_key,
    ).delete()
    rest = _rows(db, current_user.user_id)
    for i, r in enumerate(rest):
        r.sort_order = i
    db.commit()
    return Response(data={"count": len(rest)})
