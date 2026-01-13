from fastapi import FastAPI
from app.routes.admin import projects as admin_projects
from app.routes.public import projects as public_projects
from app.routes import health
from fastapi.middleware.cors import CORSMiddleware
from app.routes.auth import router as auth_router

app = FastAPI(title="Yodhha Backend api")

# cors
origins = [
    "http://localhost:3000",  
    "http://localhost:5173",   
    "https://yodhhabuilders.com",  # Production frontend
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,            
    allow_credentials=True,          
    allow_methods=["*"],              
    allow_headers=["*"],              
)


app.include_router(auth_router)
app.include_router(health.router)
app.include_router(admin_projects.router)
app.include_router(public_projects.router)