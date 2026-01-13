from fastapi import Depends, HTTPException, Header
from app.db.supabase import supabase

def get_current_admin(authorization: str = Header(...)):
   
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid auth header")

    token = authorization.replace("Bearer ", "")

    try:
        user = supabase.auth.get_user(token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")

    user_id = user.user.id
    email = user.user.email

    # Check admin table
    admin = supabase.table("admins") \
        .select("id") \
        .eq("id", user_id) \
        .single() \
        .execute()

    if not admin.data:
        raise HTTPException(status_code=403, detail="Admin access required")

    return {
        "id": user_id,
        "email": email
    }
