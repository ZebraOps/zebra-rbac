from typing import Any, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app import crud, models, schemas
from app.core import platform_config
from app.schemas.response import ResponseModel as Response, PageResponseModel, PageData
from app.api.dependencies import get_current_active_user, get_current_active_superuser
from app.db.session import get_db
from app.core.pagination import page_to_skip
from app.core.security import verify_password
from app.models.user_grant import UserGrant

router = APIRouter()

# 新建账号默认挂「基础设施只读」：首页的「平台状态 / 我的发布」是公开视图，
# 任何登录账号都该看得到；不给角色的账号连首页都只能看到「尚未授权任何模块」。
# 但「省略 role_ids」和「显式传空数组」是两件事：前者走默认，后者表示调用方
# 明确要建一个没有任何角色的账号（权限冒烟测试、待分配账号都靠它）——
# 之前用 `if not role_ids` 把空数组也当成省略，结果是「无角色用户」根本造不出来。
DEFAULT_ROLE_NAME = "基础设施只读"


@router.get("", response_model=PageResponseModel[schemas.User])
def read_users(
        db: Session = Depends(get_db),
        username: Optional[str] = Query(None),
        nickname: Optional[str] = Query(None),
        email: Optional[str] = Query(None),
        tel: Optional[str] = Query(None),
        department: Optional[str] = Query(None),
        superuser: Optional[str] = Query(None),
        current: int = 0,
        size: int = 100,
        status: Optional[str] = "all",
        key: Optional[str] = None,
        value: Optional[str] = None,
        is_all: bool = Query(False, alias="isAll"),
        current_user: models.User = Depends(get_current_active_user),
) -> Any:
    """
    获取用户列表
    """
    if (key and value) or username or nickname or email or tel or department or superuser:
        users, total = crud.user.search(db,
                                        key=key,
                                        value=value,
                                        skip=page_to_skip(current, size),
                                        limit=size,
                                        status=status,
                                        username=username,
                                        nickname=nickname,
                                        email=email,
                                        tel=tel,
                                        department=department,
                                        superuser=superuser,
                                        )
    else:
        if is_all:
            users, total = crud.user.get_multi(db, skip=0, limit=None, status=status)
        else:
            users, total = crud.user.get_multi(db, skip=page_to_skip(current, size), limit=size, status=status)

    page_data = PageData(
        total=total,
        records=users
    )
    return PageResponseModel(data=page_data, message="获取用户列表成功")


@router.post("", response_model=Response[schemas.User])
def create_user(
        *,
        db: Session = Depends(get_db),
        user_in: schemas.UserCreate,
        current_user: models.User = Depends(get_current_active_superuser),
) -> Any:
    """
    创建新用户
    """
    # 邮箱是可选的：不填就别拿 None 去查重——库里已有 email IS NULL 的账号时，
    # get_by_email(None) 会命中那一行，报「此邮箱已被注册」，导致第二个免邮箱账号建不出来。
    if user_in.email:
        user = crud.user.get_by_email(db, email=user_in.email)
        if user:
            raise HTTPException(
                status_code=400,
                detail="此邮箱已被注册",
            )
    user = crud.user.get_by_username(db, username=user_in.username)
    if user:
        raise HTTPException(
            status_code=400,
            detail="此用户名已被使用",
        )
    if user_in.role_ids is None:
        default_role = crud.role.get_by_name(db, name=DEFAULT_ROLE_NAME)
        if default_role:
            user_in.role_ids = [default_role.role_id]
    user = crud.user.create(db, obj_in=user_in)
    return Response(data=user, message="用户创建成功")


@router.put("/me/avatar")
def update_my_avatar(
        *,
        db: Session = Depends(get_db),
        payload: dict,
        current_user: models.User = Depends(get_current_active_user),
) -> Any:
    """
    改自己的头像（只改 avatar 这一个字段）。

    为什么单独开一个接口：普通用户没有 rbac:users:update 权限，走 PUT /users/{id}
    会被 403 挡掉；而头像属于个人偏好，不该要求管理员权限。这里只允许改自己那一行，
    且只写 avatar，避免顺手改了 superuser/status。
    """
    seed = payload.get("avatar")
    if seed is not None:
        seed = str(seed).strip()[:128] or None
        if seed and any(ord(ch) < 32 for ch in seed):
            raise HTTPException(status_code=400, detail="头像内容不合法")
    current_user.avatar = seed
    db.add(current_user)
    db.commit()
    db.refresh(current_user)
    return Response(data={"avatar": current_user.avatar}, message="头像已更新")


@router.get("/{user_id}", response_model=Response[schemas.User])
def read_user(
        *,
        db: Session = Depends(get_db),
        user_id: int,
        current_user: models.User = Depends(get_current_active_user),
) -> Any:
    """
    获取用户详情
    """
    user = crud.user.get(db, user_id=user_id)
    if not user:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )
    return Response(data=user, message="获取用户成功")


@router.put("/{user_id}")
def update_user(
        *,
        db: Session = Depends(get_db),
        user_id: int,
        user_in: schemas.UserUpdate,
        current_user: models.User = Depends(get_current_active_superuser),
) -> Any:
    """
    更新用户信息
    """
    user = crud.user.get(db, user_id=user_id)
    if not user:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )
    crud.user.update(db, db_obj=user, obj_in=user_in)
    return Response(message="更新用户成功")


@router.delete("/{user_id}")
def delete_user(
        *,
        db: Session = Depends(get_db),
        user_id: int,
        current_user: models.User = Depends(get_current_active_superuser),
) -> Any:
    """
    删除用户
    """
    user = crud.user.get(db, user_id=user_id)
    if not user:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )
    if user.username == "admin":
        raise HTTPException(
            status_code=400,
            detail="不能删除管理员用户"
        )
    crud.user.remove(db, user_id=user_id)
    return Response(message="删除用户成功")


@router.post("/{user_id}/roles", response_model=Response[List[schemas.Role]])
def assign_roles_to_user(
        *,
        db: Session = Depends(get_db),
        user_id: int,
        role_ids: List[int],
        current_user: models.User = Depends(get_current_active_superuser),
) -> Any:
    """
    为用户分配角色
    """
    # 检查用户是否存在
    user = crud.user.get(db, user_id=user_id)
    if not user:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )

    # 检查角色是否存在
    for role_id in role_ids:
        role = crud.role.get(db, role_id=role_id)
        if not role:
            raise HTTPException(
                status_code=404,
                detail=f"角色ID {role_id} 不存在"
            )

    # 分配角色给用户
    assigned_roles = crud.user.assign_roles(db, user_id=user_id, role_ids=role_ids)

    return Response(data=assigned_roles, message="角色分配成功")


@router.get("/{user_id}/roles", response_model=Response[List[schemas.Role]])
def get_user_roles(
        *,
        db: Session = Depends(get_db),
        user_id: int,
        current_user: models.User = Depends(get_current_active_user),
) -> Any:
    """
    获取用户的角色列表
    """
    # 检查用户是否存在
    user = crud.user.get(db, user_id=user_id)
    if not user:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )

    # 获取用户角色
    user_roles = crud.user.get_user_roles(db, user_id=user_id)

    return Response(data=user_roles, message="获取用户角色成功")


@router.delete("/{user_id}/roles", response_model=Response[List[schemas.Role]])
def remove_user_roles(
        *,
        db: Session = Depends(get_db),
        user_id: int,
        role_ids: List[int],
        current_user: models.User = Depends(get_current_active_superuser),
) -> Any:
    """
    移除用户的角色
    """
    # 检查用户是否存在
    user = crud.user.get(db, user_id=user_id)
    if not user:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )

    # 检查角色是否存在
    for role_id in role_ids:
        role = crud.role.get(db, role_id=role_id)
        if not role:
            raise HTTPException(
                status_code=404,
                detail=f"角色ID {role_id} 不存在"
            )

    # 移除用户角色
    remaining_roles = crud.user.remove_roles(db, user_id=user_id, role_ids=role_ids)

    return Response(data=remaining_roles, message="角色移除成功")


@router.put("/{user_id}/roles", response_model=Response[List[schemas.Role]])
def update_user_roles(
        *,
        db: Session = Depends(get_db),
        user_id: int,
        role_ids: List[int],
        current_user: models.User = Depends(get_current_active_superuser),
) -> Any:
    """
    更新用户角色（替换现有角色）
    """
    # 检查用户是否存在
    user = crud.user.get(db, user_id=user_id)
    if not user:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )

    # 检查角色是否存在
    for role_id in role_ids:
        role = crud.role.get(db, role_id=role_id)
        if not role:
            raise HTTPException(
                status_code=404,
                detail=f"角色ID {role_id} 不存在"
            )

    # 更新用户角色
    updated_roles = crud.user.update_roles(db, user_id=user_id, role_ids=role_ids)

    return Response(data=updated_roles, message="用户角色更新成功")


# app/api/v1/endpoints/users.py
# 在适当位置添加以下接口

@router.get("/{user_id}/job", response_model=Response[List[schemas.Job]])
def get_user_job(
        *,
        db: Session = Depends(get_db),
        user_id: int,
        current_user: models.User = Depends(get_current_active_user),
) -> Any:
    """
    获取用户的岗位
    """
    # 检查用户是否存在
    user = crud.user.get(db, user_id=user_id)
    if not user:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )

    # 获取用户岗位：User 上只有 user_jobs 关联对象，没有 user.job 字段，
    # 直接访问会 AttributeError → 500。一个用户可以挂多个岗位，所以返回列表。
    jobs = [uj.job for uj in user.user_jobs if uj.job is not None]
    if not jobs:
        raise HTTPException(
            status_code=404,
            detail="用户未分配岗位"
        )

    return Response(data=jobs, message="获取用户岗位成功")

@router.post("/me/password", response_model=Response[dict])
def change_my_password(
    payload: schemas.PasswordChange,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user),
) -> Any:
    """
    个人中心：修改自己的登录密码。

    必须验原密码——登录 token 被借走时，光有 token 不应该能改掉账号密码。
    """
    if not verify_password(payload.old_password, current_user.password):
        raise HTTPException(status_code=400, detail="原密码不正确")
    new_pwd = (payload.new_password or "").strip()
    # 最短长度走平台配置（平台设置 → 权限与会话），拉不到就用 6
    min_len = platform_config.get_int("rbac.password.min_length", 6)
    if len(new_pwd) < min_len:
        raise HTTPException(status_code=400, detail=f"新密码至少 {min_len} 位")
    if new_pwd == payload.old_password:
        raise HTTPException(status_code=400, detail="新密码不能和原密码相同")
    crud.user.update_password(db, user_id=current_user.user_id, password=new_pwd)
    return Response(data={"user_id": current_user.user_id}, message="密码已修改，下次登录用新密码")

# ── 用户级授权（在角色之外单独追加，只加不减）──
#
# 场景：某个角色一次性带进来了十几个项目/按钮，但这个人只该多一个项目、或只该多一个只读接口。
# 与其为一个用户拆一个新角色，不如在用户上叠加一条授权。语义固定为并集：
#   最终权限 = 角色权限 ∪ 用户级授权
# 不提供 deny —— 允许「角色给了但用户被拒」会让每次 403 都要排查两层互相抵消。

GRANT_TYPES = ("repo", "function", "menu", "component", "collection")


def _grant_map(db: Session, user_id: int) -> dict:
    rows = db.query(UserGrant).filter(UserGrant.user_id == user_id).all()
    out = {t: [] for t in GRANT_TYPES}
    for r in rows:
        if r.target_type in out:
            out[r.target_type].append(r.target_id)
    for k in out:
        out[k] = sorted(set(out[k]))
    return out


@router.get("/{user_id}/grants", response_model=Response[dict])
def get_user_grants(
        *,
        db: Session = Depends(get_db),
        user_id: int,
        current_user: models.User = Depends(get_current_active_user),
) -> Any:
    user = crud.user.get(db, user_id=user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return Response(data=_grant_map(db, user_id), message="获取用户单独授权成功")


@router.put("/{user_id}/grants", response_model=Response[dict])
def set_user_grants(
        *,
        db: Session = Depends(get_db),
        user_id: int,
        payload: dict,
        current_user: models.User = Depends(get_current_active_superuser),
) -> Any:
    """某一类授权整体覆盖：传什么就是什么（空数组 = 全部收回）。

    只覆盖 payload 里出现的 target_type，没出现的类型保持原样——否则前端只改一个 tab，
    另外三个 tab 的授权会被一起清空。"""
    user = crud.user.get(db, user_id=user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    ttype = (payload.get("target_type") or "").strip()
    if ttype not in GRANT_TYPES:
        raise HTTPException(status_code=400, detail=f"target_type 只能是 {'/'.join(GRANT_TYPES)}")

    raw = payload.get("target_ids") or []
    ids = sorted({int(x) for x in raw if str(x).strip().isdigit()})

    db.query(UserGrant).filter(UserGrant.user_id == user_id, UserGrant.target_type == ttype).delete()
    for tid in ids:
        db.add(UserGrant(user_id=user_id, target_type=ttype, target_id=tid,
                         granted_by=current_user.username))
    db.commit()
    return Response(data=_grant_map(db, user_id), message=f"已保存 {ttype} 授权 {len(ids)} 条")
