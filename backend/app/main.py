from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.core.db import create_tables
from app.routers.category import router as category_router
from app.routers.product import router as product_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_tables()
    yield


app = FastAPI(
    title="Product & Category Catalog API",
    description="FastAPI service for managing products, categories, attributes, and images.",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(category_router, prefix="/api")
app.include_router(category_router, include_in_schema=False)

app.include_router(product_router, prefix="/api")
app.include_router(product_router, include_in_schema=False)


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}
