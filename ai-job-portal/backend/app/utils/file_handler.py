"""
File Handler Utility
Manages resume file uploads to local disk or AWS S3
"""
import os
import uuid
import asyncio
from pathlib import Path
from typing import Optional
import structlog

logger = structlog.get_logger()

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


class FileHandler:
    def __init__(self):
        self.use_s3 = bool(os.getenv("AWS_BUCKET_NAME"))
        self.s3_client = None
        if self.use_s3:
            try:
                import boto3
                self.s3_client = boto3.client(
                    "s3",
                    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
                    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
                    region_name=os.getenv("AWS_REGION", "us-east-1"),
                )
            except Exception as e:
                logger.warning("S3 init failed, using local storage", error=str(e))
                self.use_s3 = False

    async def save(self, content: bytes, original_filename: str, user_id: int) -> tuple[str, str]:
        """
        Save file and return (file_url, local_path).
        """
        ext = Path(original_filename).suffix.lower()
        unique_name = f"resumes/{user_id}/{uuid.uuid4()}{ext}"

        if self.use_s3:
            return await self._save_s3(content, unique_name), ""
        else:
            return self._save_local(content, unique_name)

    def _save_local(self, content: bytes, relative_path: str) -> tuple[str, str]:
        full_path = UPLOAD_DIR / relative_path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_bytes(content)
        return f"/uploads/{relative_path}", str(full_path)

    async def _save_s3(self, content: bytes, key: str) -> str:
        bucket = os.getenv("AWS_BUCKET_NAME")
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None,
            lambda: self.s3_client.put_object(
                Bucket=bucket,
                Key=key,
                Body=content,
                ContentType="application/octet-stream",
            ),
        )
        region = os.getenv("AWS_REGION", "us-east-1")
        return f"https://{bucket}.s3.{region}.amazonaws.com/{key}"

    async def delete(self, file_url: str):
        if self.use_s3 and "s3.amazonaws.com" in file_url:
            key = file_url.split(".amazonaws.com/")[-1]
            bucket = os.getenv("AWS_BUCKET_NAME")
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None, lambda: self.s3_client.delete_object(Bucket=bucket, Key=key)
            )
        else:
            # Local file
            path = UPLOAD_DIR / file_url.lstrip("/uploads/")
            if path.exists():
                path.unlink()
