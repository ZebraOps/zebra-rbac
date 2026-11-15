# app/api/v1/endpoints/authorization.py
from typing import Any, List, Dict, Tuple
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import crud, models, schemas
from app.models.role_repo import RoleRepo
from app.schemas.response import ResponseModel as Response
from app.api.dependencies import get_current_active_user
from app.db.session import get_db

router = APIRouter()


def _unique_keep_order(values: List[str]) -> List[str]:
    seen = set()
    result: List[str] = []
    for value in values:
        if not value or value in seen:
            continue
        seen.add(value)
        result.append(value)
    return result


def _unique_functions(functions) -> List[Dict[str, str]]:
    """
    对 Function ORM 对象去重，返回 [{method, uri}] 列表。
    以 (method_type, uri) 为唯一键。
    """
    seen: set[Tuple[str, str]] = set()
    result: List[Dict[str, str]] = []
    for func in functions:
        method = (func.method_type or "").upper()
        uri = func.uri or ""
        if not uri:
            continue
        key = (method, uri)
        if key in seen:
            continue
        seen.add(key)
        result.append({"method": method, "uri": uri})
    return result

@router.get("", response_model=Response[Dict])
def get_user_authorization(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user),
) -> Any:
    """
    获取当前登录用户的权限信息，包括角色、菜单、功能点等
    """
    # 获取用户角色
    user_roles = crud.user.get_user_roles(db, user_id=current_user.user_id)
    role_ids = [role.role_id for role in user_roles]
    role_names = _unique_keep_order([role.role_name for role in user_roles if role and role.role_name])

    # 判断用户是否为管理员（检查是否拥有超级管理员角色）
    is_admin = crud.user.is_superuser(current_user)

    # 项目授权：角色 × 项目，用户取并集；管理员不受限（前端据此决定是否过滤）
    allowed_repo_ids: list[int] = []
    if not is_admin and role_ids:
        rows = db.query(RoleRepo).filter(RoleRepo.role_id.in_(role_ids)).all()
        allowed_repo_ids = sorted({r.repo_id for r in rows})

    if is_admin:
        component_labels: Dict[str, str] = {}
        # ── 超级管理员：拥有全部菜单、功能点、组件 ──
        all_menus = crud.menu.get_menu_tree(db)
        user_menus = _extract_menu_paths(all_menus)

        all_functions = crud.function.get_multi(db, skip=0, limit=10000)
        # get_multi returns (list, total)
        func_list = all_functions[0] if isinstance(all_functions, tuple) else all_functions
        user_functions = _unique_functions(func_list)

        all_components = crud.component.get_multi(db, skip=0, limit=10000)
        comp_list = all_components[0] if isinstance(all_components, tuple) else all_components
        user_components = {c.component_name: True for c in comp_list if c.component_name}
        # 组件的中文名给个人中心用：界面上只认 component_name 的话，用户看到的是
        # org_user_add 这种代码名，看不懂自己有哪些按钮权限。
        component_labels = {c.component_name: (c.comp_desc or c.component_name) for c in comp_list if c.component_name}
    else:
        # ── 普通用户：按角色查询 ──
        # 获取用户菜单权限
        user_menus = {}
        if role_ids:
            menus = crud.menu.get_menus_by_roles(db, role_ids=role_ids)
            user_menus = _extract_menu_paths(menus)

        # 获取用户功能点权限
        user_functions: list = []
        if role_ids:
            functions = crud.function.get_functions_by_roles(db, role_ids=role_ids)
            user_functions = _unique_functions(functions)

        # 获取用户组件权限
        user_components = {}
        component_labels: Dict[str, str] = {}
        if role_ids:
            components = crud.component.get_components_by_roles(db, role_ids=role_ids)
            user_components = {name: True for name in _unique_keep_order([comp.component_name for comp in components if comp.component_name])}
            component_labels = {comp.component_name: (comp.comp_desc or comp.component_name)
                                for comp in components if comp.component_name}

    # 构建返回数据
    auth_data = {
        "userId": current_user.user_id,
        "userName": current_user.username,
        "email": current_user.email,
        "nickName": current_user.nickname,
        "avatar": current_user.avatar,
        "roles": {
            "all": is_admin,
            "data": [] if is_admin else role_names
        },
        "menus": {
            "all": is_admin,
            "data": user_menus
        },
        "permissions": {
            "all": is_admin,
            "functions": user_functions,
            "components": user_components,
            "component_labels": component_labels
        },
        # 项目级管控：all=true 表示不限；否则前端/网关按 data 里的 repo_id 过滤
        "projects": {
            "all": is_admin,
            "data": allowed_repo_ids
        }
    }

    return Response(data=auth_data, message="获取用户权限信息成功")


def _extract_menu_paths(menu_items: List[models.Menu]) -> Dict[str, bool]:
    """
    从菜单列表中提取所有路径，构建成 {path: true} 的字典格式
    包含完整路径和父级路径，例如：/permission/menus 会生成 /permission/menus 和 /permission
    """
    paths = {}

    # 收集所有菜单项
    def collect_all_paths(menus):
        for menu in menus:
            # 获取菜单路径
            if hasattr(menu, 'path') and menu.path:
                full_path = menu.path
            elif isinstance(menu, dict) and 'path' in menu and menu['path']:
                full_path = menu['path']
            else:
                continue

            # 添加完整路径
            paths[full_path] = True

            # 添加所有父级路径
            path_parts = full_path.strip('/').split('/')
            if len(path_parts) > 1:
                for i in range(1, len(path_parts)):
                    parent_path = '/' + '/'.join(path_parts[:i])
                    paths[parent_path] = True

            # 递归处理子菜单
            if hasattr(menu, 'children') and menu.children:
                collect_all_paths(menu.children)
            elif isinstance(menu, dict) and 'children' in menu and menu['children']:
                collect_all_paths(menu['children'])

    collect_all_paths(menu_items)
    return paths

