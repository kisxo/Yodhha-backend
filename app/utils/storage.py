from supabase import Client
from fastapi import UploadFile, HTTPException
from typing import Optional
import uuid



def upload_image(
    supabase: Client,
    bucket: str,
    file: UploadFile,
    folder: Optional[str] = None,
) -> str:
  
    if not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail="Only image uploads are allowed"
        )

    # generate unique filename
    ext = file.filename.split(".")[-1]
    filename = f"{uuid.uuid4()}.{ext}"

    path = f"{folder}/{filename}" if folder else filename
    file_bytes = file.file.read()

    if not file_bytes:
        raise HTTPException(status_code=400, detail="Empty file")

    
    supabase.storage.from_(bucket).upload(
        path,
        file_bytes,
        {"content-type": file.content_type}
    )

    # return public URL
    return supabase.storage.from_(bucket).get_public_url(path)


def delete_image(
    supabase: Client,
    bucket: str,
    path: str,
) -> None:
    # deletes file from storage
    supabase.storage.from_(bucket).remove([path])



def extract_storage_path(
    public_url: str,
    bucket: str,
) -> str:
   
    # Converts public URL to storage path
    marker = f"/storage/v1/object/public/{bucket}/"

    if marker not in public_url:
        raise ValueError("Invalid Supabase public URL")

    return public_url.split(marker)[1]
