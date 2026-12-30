from contextlib import asynccontextmanager

from fastapi import FastAPI
from backend.core.config import APP_NAME, APP_VERSION
from backend.routes.auth import router as auth_router
from backend.routes.customer import router as customer_router
from backend.routes.airline import router as airline_router
from backend.routes.assistance import router as assistance_router


from database.db import initialize_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize database when the application starts
    initialize_database()
    yield
    # Application shutdown

app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    lifespan=lifespan,
)

app.include_router(auth_router)
app.include_router(customer_router)
app.include_router(airline_router)
app.include_router(assistance_router)

@app.get("/")
def root():
    return {
        "message": "Airline Support Assistance API is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
