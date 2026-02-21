from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes.ai_services import router
from app.routes.quizzes_services import router as quizzes_router
app = FastAPI() 

@app.get("/health")
def health():
    return {"status": "ok"}

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router,tags=["AI Services"])
app.include_router(quizzes_router,tags=["Quiz Services"])