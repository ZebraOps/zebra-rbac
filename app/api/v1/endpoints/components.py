from typing import Any, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app import crud, models, schemas
from app.schemas.response import ResponseModel as Response, PageResponseModel, PageData
from app.api.dependencies import get_current_active_user, get_current_active_superuser
from app.db.session import get_db
from app.core.pagination import page_to_skip

router = APIRouter()


@router.get("", response_model=PageResponseModel[schemas.Component])
def read_components(
        db: Session = Depends(get_db),
        name: Optional[str] = None,
        status: Optional[str] = None,
        group_id: Optional[int] = None,
        current: int = 0,
        size: int = 100,
        current_user: models.User = Depends(get_current_active_user),
) -> Any:
    """
    获取组件列表
    """
    component, total = crud.component.get_multi(db, skip=page_to_skip(current, size), limit=size, name=name, status=status, group_id=group_id)
    page_data = PageData(
        total=total,
        records=component
    )
    return Response(data=page_data, message="获取组件数据成功")


@router.post("", response_model=Response[schemas.Component])
def create_component(
        *,
        db: Session = Depends(get_db),
        component_in: schemas.ComponentCreate,
        current_user: models.User = Depends(get_current_active_superuser),
) -> Any:
    """
    创建新组件
    """
    # 检查分组是否存在
    group = crud.group.get(db, group_id=component_in.group_id)
    if not group:
        raise HTTPException(
            status_code=404,
            detail="分组不存在"
        )

    # 检查组件名称在分组内是否唯一
    if crud.component.get_by_name_and_group(db, name=component_in.component_name, group_id=component_in.group_id):
        raise HTTPException(
            status_code=400,
            detail="组件名称在该分组内已存在"
        )

    component = crud.component.create(db, obj_in=component_in)
    component.group = group.group_name
    db.commit()
    db.refresh(component)
    return Response(data=component, message="创建组件成功")


@router.get("/{component_id}", response_model=Response[schemas.Component])
def read_component(
        *,
        db: Session = Depends(get_db),
        component_id: int,
        current_user: models.User = Depends(get_current_active_user),
) -> Any:
    """
    获取组件详情
    """
    component = crud.component.get(db, component_id=component_id)
    if not component:
        raise HTTPException(
            status_code=404,
            detail="组件不存在"
        )
    return Response(data=component, message="查看组件详情成功")


@router.put("/{component_id}", response_model=Response[schemas.Component])
def update_component(
        *,
        db: Session = Depends(get_db),
        component_id: int,
        component_in: schemas.ComponentUpdate,
        current_user: models.User = Depends(get_current_active_superuser),
) -> Any:
    """
    更新组件
    """
    component = crud.component.get(db, component_id=component_id)
    if not component:
        raise HTTPException(
            status_code=404,
            detail="组件不存在"
        )

    new_group = None
    if component_in.group_id and component_in.group_id != component.group_id:
        new_group = crud.group.get(db, group_id=component_in.group_id)
        if not new_group:
            raise HTTPException(
                status_code=404,
                detail="分组不存在"
            )

    # 如果要更新组件名称，检查新名称在分组内是否唯一
    if component_in.component_name and component_in.component_name != component.component_name:
        group_id = component_in.group_id if component_in.group_id else component.group_id
        if crud.component.get_by_name_and_group(db, name=component_in.component_name, group_id=group_id,
                                                exclude_id=component_id):
            raise HTTPException(
                status_code=400,
                detail="组件名称在该分组内已存在"
            )

    update_data = component_in.model_dump(exclude_unset=True)
    if new_group:
        update_data['group'] = new_group.group_name
    component = crud.component.update(db, db_obj=component, obj_in=update_data)
    return Response(data=component, message="更新组件成功")


@router.delete("/{component_id}", response_model=Response[schemas.Component])
def delete_component(
        *,
        db: Session = Depends(get_db),
        component_id: int,
        current_user: models.User = Depends(get_current_active_superuser),
) -> Any:
    """
    删除组件
    """
    component = crud.component.get(db, component_id=component_id)
    if not component:
        raise HTTPException(
            status_code=404,
            detail="组件不存在"
        )

    # 检查是否有角色关联此组件
    if crud.component.has_roles(db, component_id=component_id):
        raise HTTPException(
            status_code=400,
            detail="有角色关联此组件，不能删除"
        )

    component = crud.component.remove(db, component_id=component_id)
    return Response(data=component, message="删除组件成功")


@router.post("/sync", response_model=Response[schemas.ComponentSyncResult])
def sync_components(
        *,
        db: Session = Depends(get_db),
        items: List[schemas.ComponentSyncItem],
        current_user: models.User = Depends(get_current_active_superuser),
) -> Any:
    """按 component_name 做 upsert；group_name 对应分组不存在则自动创建"""
    from app.models.group import Group
    from app.models.component import Component as ComponentModel

    created = 0
    updated = 0
    skipped = 0
    group_cache: dict = {}

    for item in items:
        # 查分组（带缓存）
        if item.group_name not in group_cache:
            group_cache[item.group_name] = db.query(Group).filter(
                Group.group_name == item.group_name
            ).first()
        group = group_cache[item.group_name]
        if not group:
            # 分组不存在时自动创建
            group = Group(group_name=item.group_name, status='0')
            db.add(group)
            db.flush()  # 获取 group_id
            group_cache[item.group_name] = group

        # 按 component_name 查找已存在的记录
        existing = crud.component.get_by_name(db, name=item.component_name)
        if existing:
            # 更新：修改分组、描述
            crud.component.update(db, db_obj=existing, obj_in={
                'comp_desc': item.comp_desc,
                'group_id': group.group_id,
                'group': group.group_name,
            })
            updated += 1
        else:
            # 创建新记录
            crud.component.create(db, obj_in=schemas.ComponentCreate(
                component_name=item.component_name,
                comp_desc=item.comp_desc,
                group_id=group.group_id,
            ))
            created += 1
        db.commit()

    return Response(
        data=schemas.ComponentSyncResult(created=created, updated=updated, skipped=skipped),
        message="组件同步成功"
    )
