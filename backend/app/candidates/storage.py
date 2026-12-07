"""Resumes and candidate photos. Part 37.4: stored per company (<tenant_id>/resumes/, <tenant_id>/candidate-photos/)
through app.platform.files.store; the database keeps the short file name as before."""

from pathlib import Path

from app.platform.files import store as files

RESUMES = "resumes"
PHOTOS = "candidate-photos"


def save_resume_file(file_bytes: bytes, extension: str) -> str:
    return files.save(RESUMES, file_bytes, ext=extension)


def resolve_resume_path(resume_path: str) -> Path:
    return files.local_path(RESUMES, resume_path)


def save_photo_file(file_bytes: bytes, extension: str) -> str:
    return files.save(PHOTOS, file_bytes, ext=extension)


def resolve_photo_path(photo_path: str) -> Path:
    return files.local_path(PHOTOS, photo_path)
