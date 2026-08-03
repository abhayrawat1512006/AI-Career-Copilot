import uuid
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from app.db.models import UserDB, ResumeDB, AnalysisDB
from app.parsing.schemas import Resume, ATSScoreBreakdown

class Repository:
    """DB Data Access Layer for Resumes, Analyses, and User accounts."""

    @staticmethod
    def create_user(db: Session, email: str, hashed_pw: str, full_name: Optional[str] = None) -> UserDB:
        user = UserDB(
            id=str(uuid.uuid4()),
            email=email,
            hashed_password=hashed_pw,
            full_name=full_name
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def get_user_by_email(db: Session, email: str) -> Optional[UserDB]:
        return db.query(UserDB).filter(UserDB.email == email).first()

    @staticmethod
    def save_resume(db: Session, resume: Resume, user_id: Optional[str] = None) -> ResumeDB:
        resume_record = ResumeDB(
            id=str(uuid.uuid4()),
            user_id=user_id,
            candidate_name=resume.candidate_name,
            raw_text=resume.raw_text,
            parsed_json=resume.model_dump()
        )
        db.add(resume_record)
        db.commit()
        db.refresh(resume_record)
        return resume_record

    @staticmethod
    def save_analysis(
        db: Session,
        job_title: str,
        job_description_raw: str,
        ats_score: ATSScoreBreakdown,
        resume_id: Optional[str] = None,
        user_id: Optional[str] = None
    ) -> AnalysisDB:
        analysis_record = AnalysisDB(
            id=str(uuid.uuid4()),
            user_id=user_id,
            resume_id=resume_id,
            job_title=job_title,
            job_description_raw=job_description_raw,
            ats_score=ats_score.overall_score,
            score_breakdown=ats_score.model_dump()
        )
        db.add(analysis_record)
        db.commit()
        db.refresh(analysis_record)
        return analysis_record

    @staticmethod
    def get_user_analyses(db: Session, user_id: str) -> List[AnalysisDB]:
        return db.query(AnalysisDB).filter(AnalysisDB.user_id == user_id).order_by(AnalysisDB.created_at.desc()).all()
