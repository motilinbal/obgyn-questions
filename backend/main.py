# FastAPI backend for OBGYN Mastery App
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import questions, images

app = FastAPI(
    title="OBGYN Mastery API",
    description="Private API for OBGYN question study app",
    version="1.0.0"
)

# CORS for development (restrict in production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(questions.router, prefix="/api", tags=["questions"])
app.include_router(images.router, prefix="/api", tags=["images"])


@app.get("/")
def root():
    return {"status": "online", "app": "OBGYN Mastery API"}


@app.get("/health")
def health():
    return {"status": "healthy"}
