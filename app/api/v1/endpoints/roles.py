from typing import Any, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import crud, models, schemas
from app.models.role_repo import RoleRepo
from app.models.role_collection import RoleCollection
from app.schemas.response import ResponseModel as Response, PageResponseModel, PageData
from app.api.dependencies import get_current_active_user, get_current_active_superuser
from app.db.session import get_db
from app.core.pagination import page_to_skip

router = APIRouter()

# roles.role_name 的全局唯一索引名（见 migrations/versions/a0d862cc3361_init.py）
_ROLE_NAME_UNIQUE_INDEX = "ix_roles_role_name"


def _is_role_name_unique_violation(exc: IntegrityError) -> bool:
    """判断 IntegrityError 是否来自 roles.role_name 的唯一索引。

    只有报错信息明确指向该索引（或明确指向 role_name 列的 UNIQUE 冲突）时
    才返回 True：并发竞态要转成 400，而外键、其它唯一约束等完整性错误必须
    继续上抛，不能被宽泛地吞成 400。
    """
    texts = [str(exc)]
    orig = getattr(exc, "orig", None)
    if orig is not None:
        texts.append(str(orig))
    lowered = " ".join(texts).lower()
    if _ROLE_NAME_UNIQUE_INDEX.lower() in lowered:
        return True
    # 兼容报错里不带索引名的驱动（如 SQLite 的
    # "UNIQUE constraint failed: roles.role_name"）
    return "unique" in lowered and "role_name" in lowered


@router.get("", response_model=PageResponseModel[schemas.Role])
def read_roles(
        db: Session = Depends(get_db),
        name: Optional[str] = None,
        group_id: Optional[int] = None,
        status: Optional[str] = None,
        current: int = 0,
        size: int = 100,
        current_user: models.User = Depends(get_current_active_user),
) -> Any:
    """
    获取角色列表
    """
    roles, total = crud.role.get_multi(db, skip=page_to_skip(current, size), limit=size, name=name, group_id=group_id, status=status)
    page_data = PageData(
        total=total,
        records=roles
    )
    return Response(data=page_data, message="获取角色列表成功")


@router.post("", response_model=Response[schemas.Role])
def create_role(
        *,
        db: Session = Depends(get_db),
        role_in: schemas.RoleCreate,
        current_user: models.User = Depends(get_current_active_superuser),
) -> Any:
    """
    创建新角色
    """
    # 检查分组是否存在
    group = crud.group.get(db, group_id=role_in.group_id)
    if not group:
        raise HTTPException(
            status_code=404,
            detail="分组不存在"
        )

    # 检查角色名在分组内是否唯一
    if crud.role.get_by_name_and_group(db, name=role_in.role_name, group_id=role_in.group_id):
        raise HTTPException(
            status_code=400,
            detail="角色名称在该分组内已存在"
        )

    # roles.role_name 有全局唯一索引，跨分组同名也必须提前拦下，
    # 否则会在 flush 时抛 IntegrityError 变成 500。
    if crud.role.get_by_name(db, name=role_in.role_name):
        raise HTTPException(
            status_code=400,
            detail="角色名已存在"
        )

    # 并发窗口：两个请求可能同时通过上面的预检查，其中一个写库时会撞上
    # roles.role_name 唯一索引。只在确认是该索引冲突时转成 400。
    try:
        role = crud.role.create(db, obj_in=role_in)
    except IntegrityError as exc:
        db.rollback()
        if not _is_role_name_unique_violation(exc):
            raise
        raise HTTPException(status_code=400, detail="角色名已存在") from exc
    return Response(data=role, message="创建角色成功")


@router.get("/{role_id}", response_model=Response[schemas.Role])
def read_role(
        *,
        db: Session = Depends(get_db),
        role_id: int,
        current_user: models.User = Depends(get_current_active_user),
) -> Any:
    """
    获取角色详情
    """
    role = crud.role.get(db, role_id=role_id)
    if not role:
        raise HTTPException(
            status_code=404,
            detail="角色不存在"
        )
    return Response(data=role, message="获取角色详情成功")


@router.put("/{role_id}", response_model=Response[schemas.Role])
def update_role(
        *,
        db: Session = Depends(get_db),
        role_id: int,
        role_in: schemas.RoleUpdate,
        current_user: models.User = Depends(get_current_active_superuser),
) -> Any:
    """
    更新角色
    """
    role = crud.role.get(db, role_id=role_id)
    if not role:
        raise HTTPException(
            status_code=404,
            detail="角色不存在"
        )

    # 如果要更新分组，检查分组是否存在
    if role_in.group_id and role_in.group_id != role.group_id:
        group = crud.group.get(db, group_id=role_in.group_id)
        if not group:
            raise HTTPException(
                status_code=404,
                detail="分组不存在"
            )

    # 如果要更新角色名，检查新名称在分组内是否唯一
    if role_in.role_name and role_in.role_name != role.role_name:
        group_id = role_in.group_id if role_in.group_id else role.group_id
        if crud.role.get_by_name_and_group(db, name=role_in.role_name, group_id=group_id, exclude_id=role_id):
            raise HTTPException(
                status_code=400,
                detail="角色名称在该分组内已存在"
            )
        # 同上：全局唯一索引不允许改名撞上其它分组的角色名
        if crud.role.get_by_name(db, name=role_in.role_name, exclude_id=role_id):
            raise HTTPException(
                status_code=400,
                detail="角色名已存在"
            )

    # 同上：并发改名同样可能绕过预检查撞唯一索引，转 400 而不是 500
    try:
        role = crud.role.update(db, db_obj=role, obj_in=role_in)
    except IntegrityError as exc:
        db.rollback()
        if not _is_role_name_unique_violation(exc):
            raise
        raise HTTPException(status_code=400, detail="角色名已存在") from exc
    return Response(data=role, message="角色更新成功")


@router.delete("/{role_id}", response_model=Response[schemas.Role])
def delete_role(
        *,
        db: Session = Depends(get_db),
        role_id: int,
        current_user: models.User = Depends(get_current_active_superuser),
) -> Any:
    """
    删除角色
    """
    role = crud.role.get(db, role_id=role_id)
    if not role:
        raise HTTPException(
            status_code=404,
            detail="角色不存在"
        )

    # 检查是否有用户关联此角色
    if crud.role.has_users(db, role_id=role_id):
        raise HTTPException(
            status_code=400,
            detail="有用户关联此角色，不能删除"
        )

    role = crud.role.remove(db, role_id=role_id)
    return Response(data=role, message="角色删除成功")


@router.get("/{role_id}/users", response_model=Response[List[schemas.User]])
def get_role_users(
        *,
        db: Session = Depends(get_db),
        role_id: int,
        current_user: models.User = Depends(get_current_active_user),
) -> Any:
    """
    获取角色关联的用户列表
    """
    # 检查角色是否存在
    role = crud.role.get(db, role_id=role_id)
    if not role:
        raise HTTPException(
            status_code=404,
            detail="角色不存在"
        )

    # 获取角色关联的用户
    users = crud.role.get_role_users(db, role_id=role_id)

    return Response(data=users, message="获取角色用户列表成功")


@router.post("/{role_id}/users", response_model=Response[List[schemas.User]])
def assign_users_to_role(
        *,
        db: Session = Depends(get_db),
        role_id: int,
        user_ids: List[int],
        current_user: models.User = Depends(get_current_active_superuser),
) -> Any:
    """
    为角色分配用户
    """
    # 检查角色是否存在
    role = crud.role.get(db, role_id=role_id)
    if not role:
        raise HTTPException(
            status_code=404,
            detail="角色不存在"
        )

    # 检查用户是否存在
    users = []
    for user_id in user_ids:
        user = crud.user.get(db, user_id=user_id)
        if not user:
            raise HTTPException(
                status_code=404,
                detail=f"用户ID {user_id} 不存在"
            )
        users.append(user)

    # 为角色分配用户
    assigned_users = crud.role.assign_users(db, role_id=role_id, user_ids=user_ids)

    return Response(data=assigned_users, message="用户分配成功")


@router.delete("/{role_id}/users", response_model=Response[List[schemas.User]])
def remove_role_users(
        *,
        db: Session = Depends(get_db),
        role_id: int,
        user_ids: List[int],
        current_user: models.User = Depends(get_current_active_superuser),
) -> Any:
    """
    移除角色关联的用户
    """
    # 检查角色是否存在
    role = crud.role.get(db, role_id=role_id)
    if not role:
        raise HTTPException(
            status_code=404,
            detail="角色不存在"
        )

    # 检查用户是否存在
    for user_id in user_ids:
        user = crud.user.get(db, user_id=user_id)
        if not user:
            raise HTTPException(
                status_code=404,
                detail=f"用户ID {user_id} 不存在"
            )

    # 移除角色关联的用户
    remaining_users = crud.role.remove_users(db, role_id=role_id, user_ids=user_ids)

    return Response(data=remaining_users, message="用户移除成功")


@router.get("/{role_id}/menus", response_model=Response[List[schemas.Menu]])
def get_role_menus(
        *,
        db: Session = Depends(get_db),
        role_id: int,
        skip: int = 0,
        limit: int = 100,
        current_user: models.User = Depends(get_current_active_user),
) -> Any:
    """
    获取角色关联的菜单列表
    """
    # 检查角色是否存在
    role = crud.role.get(db, role_id=role_id)
    if not role:
        raise HTTPException(
            status_code=404,
            detail="角色不存在"
        )

    # 获取角色关联的菜单
    menus = crud.role.get_role_menus(db, role_id=role_id, skip=skip, limit=limit)

    return Response(data=menus, message="获取角色菜单列表成功")


@router.post("/{role_id}/menus", response_model=Response[List[schemas.Menu]])
def assign_menus_to_role(
        *,
        db: Session = Depends(get_db),
        role_id: int,
        menu_ids: List[int],
        current_user: models.User = Depends(get_current_active_superuser),
) -> Any:
    """
    为角色分配菜单
    """
    # 检查角色是否存在
    role = crud.role.get(db, role_id=role_id)
    if not role:
        raise HTTPException(
            status_code=404,
            detail="角色不存在"
        )

    # 检查菜单是否存在
    menus = []
    for menu_id in menu_ids:
        menu = crud.menu.get(db, menu_id=menu_id)
        if not menu:
            raise HTTPException(
                status_code=404,
                detail=f"菜单ID {menu_id} 不存在"
            )
        menus.append(menu)

    # 为角色分配菜单
    assigned_menus = crud.role.assign_menus(db, role_id=role_id, menu_ids=menu_ids)

    return Response(data=assigned_menus, message="菜单分配成功")


@router.delete("/{role_id}/menus", response_model=Response[List[schemas.Menu]])
def remove_role_menus(
        *,
        db: Session = Depends(get_db),
        role_id: int,
        menu_ids: List[int],
        current_user: models.User = Depends(get_current_active_superuser),
) -> Any:
    """
    移除角色关联的菜单
    """
    # 检查角色是否存在
    role = crud.role.get(db, role_id=role_id)
    if not role:
        raise HTTPException(
            status_code=404,
            detail="角色不存在"
        )

    # 检查菜单是否存在
    for menu_id in menu_ids:
        menu = crud.menu.get(db, menu_id=menu_id)
        if not menu:
            raise HTTPException(
                status_code=404,
                detail=f"菜单ID {menu_id} 不存在"
            )

    # 移除角色关联的菜单
    remaining_menus = crud.role.remove_menus(db, role_id=role_id, menu_ids=menu_ids)

    return Response(data=remaining_menus, message="菜单移除成功")


@router.get("/{role_id}/components", response_model=Response[List[schemas.Component]])
def get_role_components(
        *,
        db: Session = Depends(get_db),
        role_id: int,
        current_user: models.User = Depends(get_current_active_user),
) -> Any:
    """
    获取角色关联的组件列表
    """
    # 检查角色是否存在
    role = crud.role.get(db, role_id=role_id)
    if not role:
        raise HTTPException(
            status_code=404,
            detail="角色不存在"
        )

    # 获取角色关联的组件
    components = crud.role.get_role_components(db, role_id=role_id)

    return Response(data=components, message="获取角色组件列表成功")


@router.post("/{role_id}/components", response_model=Response[List[schemas.Component]])
def assign_components_to_role(
        *,
        db: Session = Depends(get_db),
        role_id: int,
        component_ids: List[int],
        current_user: models.User = Depends(get_current_active_superuser),
) -> Any:
    """
    为角色分配组件
    """
    # 检查角色是否存在
    role = crud.role.get(db, role_id=role_id)
    if not role:
        raise HTTPException(
            status_code=404,
            detail="角色不存在"
        )

    # 检查组件是否存在
    components = []
    for component_id in component_ids:
        component = crud.component.get(db, component_id=component_id)
        if not component:
            raise HTTPException(
                status_code=404,
                detail=f"组件ID {component_id} 不存在"
            )
        components.append(component)

    # 为角色分配组件
    assigned_components = crud.role.assign_components(db, role_id=role_id, component_ids=component_ids)

    return Response(data=assigned_components, message="组件分配成功")


@router.delete("/{role_id}/components", response_model=Response[List[schemas.Component]])
def remove_role_components(
        *,
        db: Session = Depends(get_db),
        role_id: int,
        component_ids: List[int],
        current_user: models.User = Depends(get_current_active_superuser),
) -> Any:
    """
    移除角色关联的组件
    """
    # 检查角色是否存在
    role = crud.role.get(db, role_id=role_id)
    if not role:
        raise HTTPException(
            status_code=404,
            detail="角色不存在"
        )

    # 检查组件是否存在
    for component_id in component_ids:
        component = crud.component.get(db, component_id=component_id)
        if not component:
            raise HTTPException(
                status_code=404,
                detail=f"组件ID {component_id} 不存在"
            )

    # 移除角色关联的组件
    remaining_components = crud.role.remove_components(db, role_id=role_id, component_ids=component_ids)

    return Response(data=remaining_components, message="组件移除成功")


"""
角色和功能
"""


@router.get("/{role_id}/functions", response_model=Response[List[schemas.Function]])
def get_role_functions(
        *,
        db: Session = Depends(get_db),
        role_id: int,
        current_user: models.User = Depends(get_current_active_user),
) -> Any:
    """
    获取角色关联的功能点列表
    """
    # 检查角色是否存在
    role = crud.role.get(db, role_id=role_id)
    if not role:
        raise HTTPException(
            status_code=404,
            detail="角色不存在"
        )

    # 获取角色关联的功能点
    functions = crud.role.get_role_functions(db, role_id=role_id)

    return Response(data=functions, message="获取角色功能点列表成功")


@router.post("/{role_id}/functions", response_model=Response[List[schemas.Function]])
def assign_functions_to_role(
        *,
        db: Session = Depends(get_db),
        role_id: int,
        function_ids: List[int],
        current_user: models.User = Depends(get_current_active_superuser),
) -> Any:
    """
    为角色分配功能点
    """
    # 检查角色是否存在
    role = crud.role.get(db, role_id=role_id)
    if not role:
        raise HTTPException(
            status_code=404,
            detail="角色不存在"
        )

    # 检查功能点是否存在
    functions = []
    for function_id in function_ids:
        function = crud.function.get(db, func_id=function_id)
        if not function:
            raise HTTPException(
                status_code=404,
                detail=f"功能点ID {function_id} 不存在"
            )
        functions.append(function)

    # 为角色分配功能点
    assigned_functions = crud.role.assign_functions(db, role_id=role_id, function_ids=function_ids)

    return Response(data=assigned_functions, message="功能点分配成功")


@router.delete("/{role_id}/functions", response_model=Response[List[schemas.Function]])
def remove_role_functions(
        *,
        db: Session = Depends(get_db),
        role_id: int,
        function_ids: List[int],
        current_user: models.User = Depends(get_current_active_superuser),
) -> Any:
    """
    移除角色关联的功能点
    """
    # 检查角色是否存在
    role = crud.role.get(db, role_id=role_id)
    if not role:
        raise HTTPException(
            status_code=404,
            detail="角色不存在"
        )

    # 检查功能点是否存在
    for function_id in function_ids:
        function = crud.function.get(db, func_id=function_id)
        if not function:
            raise HTTPException(
                status_code=404,
                detail=f"功能点ID {function_id} 不存在"
            )

    # 移除角色关联的功能点
    remaining_functions = crud.role.remove_functions(db, role_id=role_id, function_ids=function_ids)

    return Response(data=remaining_functions, message="功能点移除成功")

# ── 项目分配：角色 × 项目（仓库）──
# 项目本体在 zebra_cicd 库，RBAC 只存 repo_id。语义是「这个角色能看见哪些项目」，
# 用户最终能看到的项目 = 其所有角色的并集；超级管理员不受限。


@router.get("/{role_id}/repos", response_model=Response[dict])
def get_role_repos(
        *,
        db: Session = Depends(get_db),
        role_id: int,
        current_user: models.User = Depends(get_current_active_user),
) -> Any:
    role = crud.role.get(db, role_id=role_id)
    if not role:
        raise HTTPException(status_code=404, detail="角色不存在")
    rows = db.query(RoleRepo).filter(RoleRepo.role_id == role_id).all()
    return Response(data={"repo_ids": [r.repo_id for r in rows]}, message="获取角色项目成功")


@router.put("/{role_id}/repos", response_model=Response[dict])
def set_role_repos(
        *,
        db: Session = Depends(get_db),
        role_id: int,
        payload: dict,
        current_user: models.User = Depends(get_current_active_superuser),
) -> Any:
    """整体覆盖：传什么就是什么（空数组 = 收回全部项目）。"""
    role = crud.role.get(db, role_id=role_id)
    if not role:
        raise HTTPException(status_code=404, detail="角色不存在")

    raw = payload.get("repo_ids") or []
    repo_ids = sorted({int(x) for x in raw if str(x).strip().isdigit()})

    db.query(RoleRepo).filter(RoleRepo.role_id == role_id).delete()
    for rid in repo_ids:
        db.add(RoleRepo(role_id=role_id, repo_id=rid))
    db.commit()
    return Response(data={"repo_ids": repo_ids}, message=f"已分配 {len(repo_ids)} 个项目")

# ── 集合分配：角色 × 知识库集合（与项目分配同构）──
# 集合本体在 zebra_rag 库，这里只存 collection_id。


@router.get("/{role_id}/collections", response_model=Response[dict])
def get_role_collections(
        *,
        db: Session = Depends(get_db),
        role_id: int,
        current_user: models.User = Depends(get_current_active_user),
) -> Any:
    role = crud.role.get(db, role_id=role_id)
    if not role:
        raise HTTPException(status_code=404, detail="角色不存在")
    rows = db.query(RoleCollection).filter(RoleCollection.role_id == role_id).all()
    return Response(data={"collection_ids": [r.collection_id for r in rows]}, message="获取角色集合成功")


@router.put("/{role_id}/collections", response_model=Response[dict])
def set_role_collections(
        *,
        db: Session = Depends(get_db),
        role_id: int,
        payload: dict,
        current_user: models.User = Depends(get_current_active_superuser),
) -> Any:
    """整体覆盖：传什么就是什么（空数组 = 收回全部集合）。"""
    role = crud.role.get(db, role_id=role_id)
    if not role:
        raise HTTPException(status_code=404, detail="角色不存在")

    raw = payload.get("collection_ids") or []
    ids = sorted({int(x) for x in raw if str(x).strip().isdigit()})

    db.query(RoleCollection).filter(RoleCollection.role_id == role_id).delete()
    for cid in ids:
        db.add(RoleCollection(role_id=role_id, collection_id=cid))
    db.commit()
    return Response(data={"collection_ids": ids}, message=f"已分配 {len(ids)} 个集合")
