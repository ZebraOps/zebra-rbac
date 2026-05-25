# app/api/v1/endpoints/route.py
"""
前端路由接口 —— 根据当前用户的菜单权限，返回可访问的路由树。
"""
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import crud, models
from app.schemas.response import ResponseModel as Response
from app.api.dependencies import get_current_active_user
from app.db.session import get_db

router = APIRouter()


@router.get("/getUserRoutes", response_model=Response[Dict])
def get_user_routes(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user),
) -> Any:
    """
    获取当前用户可访问的前端路由树。
    管理员返回全部菜单，普通用户返回角色关联的菜单。
    """
    is_admin = crud.user.is_superuser(current_user)

    if is_admin:
        # 管理员：获取全部启用菜单
        menus = crud.menu.get_menu_tree(db)
    else:
        role_ids = [r.role_id for r in crud.user.get_user_roles(db, user_id=current_user.user_id)]
        if role_ids:
            menus = crud.menu.get_menus_by_roles(db, role_ids=role_ids)
            menus = _build_tree(menus)
        else:
            menus = []

    routes = _menus_to_routes(menus)

    return Response(
        data={"routes": routes, "home": "home"},
        message="获取用户路由成功",
    )


# ──────────────── helpers ────────────────


def _build_tree(menus: List[models.Menu]) -> List[models.Menu]:
    """将扁平菜单列表构建为树结构。"""
    by_id = {m.menu_id: m for m in menus}
    for m in menus:
        m.children = []
    roots: List[models.Menu] = []
    for m in menus:
        parent = by_id.get(m.parent_id)
        if parent:
            parent.children.append(m)
        else:
            roots.append(m)
    return roots


def _menus_to_routes(menus: List[models.Menu]) -> List[Dict]:
    """
    递归把菜单树转为前端 RouteItem[] 格式：
    {
      name: string,
      path: string,
      meta: { title, icon, order, i18nKey },
      children?: RouteItem[]
    }
    """
    result: List[Dict] = []
    for menu in menus:
        path = getattr(menu, "path", None) or ""
        name = _path_to_name(path) if path else (menu.menu_name or "")

        node: Dict[str, Any] = {
            "name": name,
            "path": path,
            "meta": {
                "title": menu.menu_name or "",
                "icon": menu.icon or "",
                "order": menu.order_num if menu.order_num is not None else 0,
                "i18nKey": f"route.{name}" if name else "",
            },
        }

        children = getattr(menu, "children", None) or []
        if children:
            node["children"] = _menus_to_routes(children)

        result.append(node)

    # 按 order 排序
    result.sort(key=lambda r: r["meta"].get("order", 0))
    return result


def _path_to_name(path: str) -> str:
    """
    /permission/menus  →  permission_menus
    /home              →  home
    """
    return path.strip("/").replace("/", "_")
