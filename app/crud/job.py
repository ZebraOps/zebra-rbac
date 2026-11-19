# app/crud/job.py
from typing import List, Optional, Union, Dict, Any
from sqlalchemy.orm import Session

from app.models.job import Job
from app.models.user import User
from app.models.user_job import UserJob
from app.schemas.job import JobCreate, JobUpdate


class CRUDJob:
    def get(self,
            db: Session,
            job_id: int) -> Optional[Job]:
        return db.query(Job).filter(Job.job_id == job_id).first()

    def get_by_code(self,
                    db: Session,
                    code: str,
                    exclude_id: Optional[int] = None) -> Optional[Job]:
        query = db.query(Job).filter(Job.job_code == code)
        if exclude_id:
            query = query.filter(Job.job_id != exclude_id)
        return query.first()

    def get_by_name(self,
                    db: Session,
                    name: str) -> Optional[Job]:
        return db.query(Job).filter(Job.job_name == name).first()

    def get_multi(self, db: Session, *,
                  skip: int = 0,
                  limit: int = 100,
                  job_name: Optional[str] = None,
                  job_code: Optional[str] = None) -> List[Job]:
        query = db.query(Job)
        if job_name:
            query = query.filter(Job.job_name.ilike(f"%{job_name}%"))

        if job_code:
            query = query.filter(Job.job_code.ilike(f"%{job_code}%"))

        total = query.count()
        jobs = query.order_by(Job.job_id).offset(skip).limit(limit).all()

        return jobs, total

    def create(self,
               db: Session,
               *,
               obj_in: JobCreate) -> Job:
        db_obj = Job(
            job_name=obj_in.job_name,
            description=obj_in.description
        )
        db.add(db_obj)
        db.flush()

        db_obj.job_code = f"JOB-{db_obj.job_id:02d}"
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def update(self,
               db: Session, *,
               db_obj: Job,
               obj_in: Union[JobUpdate, Dict[str, Any]]) -> Job:
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.dict(exclude_unset=True)
        for field in update_data:
            setattr(db_obj, field, update_data[field])
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def remove(self,
               db: Session,
               *,
               job_id: int) -> Job:
        obj = db.query(Job).get(job_id)
        # 检查是否有用户关联
        user_count = db.query(UserJob).filter(UserJob.job_id == job_id).count()
        if user_count > 0:
            raise ValueError("有用户关联此岗位，不能删除")
        db.delete(obj)
        db.commit()
        return obj

    def assign_user(self,
                    db: Session,
                    job_id: int,
                    user_id: int) -> User:
        """
        为用户分配岗位

        岗位与用户是多对多（user_jobs 关联表），User 上没有 job_id 列。
        早先的实现写的是 user.job_id = job_id —— SQLAlchemy 允许给实例挂任意属性，
        但提交时根本不落库，接口还返回 200，属于「静默不生效」。
        """
        job = db.query(Job).filter(Job.job_id == job_id).first()
        if not job:
            raise ValueError("岗位不存在")

        user = db.query(User).filter(User.user_id == user_id).first()
        if not user:
            raise ValueError("用户不存在")

        exists = db.query(UserJob).filter(
            UserJob.job_id == job_id, UserJob.user_id == user_id
        ).first()
        if not exists:
            db.add(UserJob(job_id=job_id, user_id=user_id))
            db.commit()
        db.refresh(user)
        return user

    def remove_user(self,
                    db: Session,
                    user_id: int,
                    job_id: Optional[int] = None) -> User:
        """
        移除用户的岗位（不传 job_id 就移除该用户的全部岗位关联）
        """
        user = db.query(User).filter(User.user_id == user_id).first()
        if not user:
            raise ValueError("用户不存在")

        q = db.query(UserJob).filter(UserJob.user_id == user_id)
        if job_id is not None:
            q = q.filter(UserJob.job_id == job_id)
        q.delete(synchronize_session=False)
        db.commit()
        db.refresh(user)
        return user

    def get_job_users(self,
                      db: Session,
                      job_id: int,
                      skip: int = 0,
                      limit: int = 100) -> List[User]:
        """
        获取岗位关联的用户列表

        走 user_jobs 关联表；早先写的是 User.job_id（这个列根本不存在），
        接口一调就 AttributeError → 500。
        """
        return (db.query(User)
                .join(UserJob, UserJob.user_id == User.user_id)
                .filter(UserJob.job_id == job_id)
                .offset(skip).limit(limit).all())


job = CRUDJob()
