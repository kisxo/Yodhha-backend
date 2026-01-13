from fastapi import APIRouter, UploadFile, HTTPException
from typing import List, Optional
from app.db.supabase import supabase
from app.schemas.projects import ProjectCreate
from app.utils.storage import upload_image, delete_image, extract_storage_path
from fastapi import Depends
from app.core.security import get_current_admin

router = APIRouter(prefix="/admin/projects", tags=["Admin Projects"])




# CREATE PROJECT
@router.post("/")
def create_project(payload: ProjectCreate,admin=Depends(get_current_admin)):
    
    project = supabase.table("projects").insert(
        payload.dict(exclude={"highlights"})
    ).execute()

    if not project.data:
        raise HTTPException(status_code=400, detail="Project creation failed")

    project_id = project.data[0]["id"]

    # Insert highlights
    for h in payload.highlights:
        supabase.table("project_highlights").insert({
            "project_id": project_id,
            "highlight": h
        }).execute()

    return {"id": project_id}


# LIST ALL PROJECTS (ADMIN)

@router.get("/")
def list_projects(admin=Depends(get_current_admin)):
    projects = supabase.table("projects").select("*").execute()

    for p in projects.data:
        highlights = supabase.table("project_highlights") \
            .select("highlight") \
            .eq("project_id", p["id"]) \
            .execute()
        p["highlights"] = [h["highlight"] for h in highlights.data]

    return projects.data



# @router.get("/{project_id}")
# def get_project(project_id: int):
#     project = supabase.table("projects") \
#         .select("*") \
#         .eq("id", project_id) \
#         .single() \
#         .execute()

#     if not project.data:
#         raise HTTPException(status_code=404, detail="Project not found")

#     highlights = supabase.table("project_highlights") \
#         .select("highlight") \
#         .eq("project_id", project_id) \
#         .execute()

#     project.data["highlights"] = [h["highlight"] for h in highlights.data]

#     return project.data


@router.get("/{project_id}")
def get_project(project_id: int,admin=Depends(get_current_admin)):
    project = supabase.table("projects") \
        .select("*") \
        .eq("id", project_id) \
        .single() \
        .execute()

    if not project.data:
        raise HTTPException(status_code=404, detail="Project not found")

    # Fetch highlights
    highlights = supabase.table("project_highlights") \
        .select("highlight") \
        .eq("project_id", project_id) \
        .execute()
    project.data["highlights"] = [h["highlight"] for h in highlights.data]

    # Fetch gallery images (NEW)
    gallery = supabase.table("project_gallery") \
        .select("id, image_url") \
        .eq("project_id", project_id) \
        .execute()
    project.data["gallery_images"] = [g["image_url"] for g in gallery.data]

    return project.data


# UPDATE PROJECT
@router.put("/{project_id}")
def update_project(project_id: int, payload: ProjectCreate,admin=Depends(get_current_admin)):
    # Update main project fields
    supabase.table("projects").update(
        payload.dict(exclude={"highlights"})
    ).eq("id", project_id).execute()

    # Replace highlights
    supabase.table("project_highlights") \
        .delete() \
        .eq("project_id", project_id) \
        .execute()

    for h in payload.highlights:
        supabase.table("project_highlights").insert({
            "project_id": project_id,
            "highlight": h
        }).execute()

    return {"message": "Project updated"}


# UPLOAD / REPLACE IMAGE
@router.post("/{project_id}/image")
def upload_project_image(project_id: int, file: UploadFile,admin=Depends(get_current_admin)):
    # Fetch existing project
    project = supabase.table("projects") \
        .select("image_url") \
        .eq("id", project_id) \
        .single() \
        .execute()

    if not project.data:
        raise HTTPException(status_code=404, detail="Project not found")

    # Delete old image if exists
    old_url = project.data.get("image_url")
    if old_url:
        path = extract_storage_path(old_url, "project-images")
        delete_image(supabase, "project-images", path)

    # Upload new image
    image_url = upload_image(
        supabase=supabase,
        bucket="project-images",
        file=file,
        folder=str(project_id)
    )

    # Update project
    supabase.table("projects").update({
        "image_url": image_url
    }).eq("id", project_id).execute()

    return {"image_url": image_url}


# -----------------------------
# DELETE PROJECT
# -----------------------------
@router.delete("/{project_id}")
def delete_project(project_id: int,admin=Depends(get_current_admin)):
    project = supabase.table("projects") \
        .select("image_url") \
        .eq("id", project_id) \
        .single() \
        .execute()

    if not project.data:
        raise HTTPException(status_code=404, detail="Project not found")

    # Delete image if exists
    if project.data.get("image_url"):
        path = extract_storage_path(
            project.data["image_url"], "project-images"
        )
        delete_image(supabase, "project-images", path)

    # Delete project (highlights cascade)
    supabase.table("projects").delete().eq("id", project_id).execute()

    return {"message": "Project deleted successfully"}



@router.post("/{project_id}/gallery")
def upload_project_gallery(
    project_id: int,
    files: list[UploadFile],admin=Depends(get_current_admin)
):
    # Ensure project exists
    project = supabase.table("projects") \
        .select("id") \
        .eq("id", project_id) \
        .single() \
        .execute()

    if not project.data:
        raise HTTPException(status_code=404, detail="Project not found")

    uploaded_images = []

    for file in files:
        image_url = upload_image(
            supabase=supabase,
            bucket="project-images",
            file=file,
            folder=f"{project_id}/gallery"
        )

        supabase.table("project_gallery").insert({
            "project_id": project_id,
            "image_url": image_url
        }).execute()

        uploaded_images.append(image_url)

    return {
        "message": "Gallery images uploaded",
        "images": uploaded_images
    }



@router.delete("/{project_id}/gallery/{gallery_id}")
def delete_gallery_image(project_id: int, gallery_id: int,admin=Depends(get_current_admin)):
    image = supabase.table("project_gallery") \
        .select("image_url") \
        .eq("id", gallery_id) \
        .single() \
        .execute()

    if not image.data:
        raise HTTPException(status_code=404, detail="Image not found")

    path = extract_storage_path(
        image.data["image_url"],
        "project-images"
    )

    delete_image(supabase, "project-images", path)

    supabase.table("project_gallery").delete().eq("id", gallery_id).execute()

    return {"message": "Gallery image deleted"}
