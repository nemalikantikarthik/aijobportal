from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import os, uuid

from app.core.database import get_db
from app.core.security import get_current_user
from app.models import User, Resume

router = APIRouter()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)
ALLOWED_TYPES = {"application/pdf", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"}


@router.post("/upload", status_code=201)
async def upload_resume(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail="Only PDF and DOCX files are allowed")

    ext = ".pdf" if file.content_type == "application/pdf" else ".docx"
    filename = f"{uuid.uuid4()}{ext}"
    filepath = os.path.join(UPLOAD_DIR, filename)

    content = await file.read()
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large (max 10MB)")

    with open(filepath, "wb") as f:
        f.write(content)

    # Check if first resume -> set as primary
    existing = await db.execute(select(Resume).where(Resume.user_id == current_user.id))
    is_primary = existing.first() is None

    resume = Resume(
        user_id=current_user.id,
        filename=file.filename,
        file_url=f"/uploads/{filename}",
        file_size=len(content),
        is_primary=is_primary,
        skills=[],
        experience=[],
        education=[],
    )
    db.add(resume)
    await db.flush()
    await db.refresh(resume)

    # TODO: trigger async parsing task: parse_resume.delay(resume.id)

    return {
        "id": resume.id,
        "filename": resume.filename,
        "file_url": resume.file_url,
        "is_primary": resume.is_primary,
        "message": "Resume uploaded successfully. Parsing in background.",
    }


@router.get("/")
async def list_resumes(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Resume).where(Resume.user_id == current_user.id).order_by(Resume.created_at.desc())
    )
    resumes = result.scalars().all()
    return {
        "resumes": [
            {
                "id": r.id,
                "filename": r.filename,
                "file_url": r.file_url,
                "is_primary": r.is_primary,
                "ats_score": r.ats_score,
                "skills": r.skills or [],
                "created_at": r.created_at,
            }
            for r in resumes
        ]
    }


@router.get("/{resume_id}")
async def get_resume(
    resume_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Resume).where(Resume.id == resume_id, Resume.user_id == current_user.id)
    )
    resume = result.scalar_one_or_none()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    return {
        "id": resume.id,
        "filename": resume.filename,
        "file_url": resume.file_url,
        "is_primary": resume.is_primary,
        "skills": resume.skills or [],
        "experience": resume.experience or [],
        "education": resume.education or [],
        "certifications": resume.certifications or [],
        "ats_score": resume.ats_score,
        "ats_feedback": resume.ats_feedback or [],
        "created_at": resume.created_at,
    }


@router.patch("/{resume_id}/set-primary")
async def set_primary_resume(
    resume_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Unset all primaries
    all_result = await db.execute(select(Resume).where(Resume.user_id == current_user.id))
    for r in all_result.scalars().all():
        r.is_primary = (r.id == resume_id)
    await db.flush()
    return {"message": "Primary resume updated"}


@router.delete("/{resume_id}")
async def delete_resume(
    resume_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Resume).where(Resume.id == resume_id, Resume.user_id == current_user.id)
    )
    resume = result.scalar_one_or_none()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    await db.delete(resume)
    return {"message": "Resume deleted"}
