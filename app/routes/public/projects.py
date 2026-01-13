
from fastapi import APIRouter, HTTPException
from app.db.supabase import supabase

router = APIRouter(prefix="/projects", tags=["Public Projects"])

@router.get("/")
def list_projects():
    projects = supabase.table("projects").select("*").execute()

    for p in projects.data:
        highlights = supabase.table("project_highlights") \
            .select("highlight") \
            .eq("project_id", p["id"]) \
            .execute()
        p["highlights"] = [h["highlight"] for h in highlights.data]

    return projects.data

@router.get("/{project_id}")
def get_project(project_id: int):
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