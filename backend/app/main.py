
from fastapi import FastAPI
from backend.app.database import Base, engine
from backend.app import models
from backend.app.api.customers import router as customer_router
from backend.app.api.products import router as product_router
from backend.app.api.sales import router as sales_router
app = FastAPI(
    title="BolHisab API",
    description="Backend API for AIRA — BolHisab's intelligent retail assistant.",
    version="2.0.0"
)
Base.metadata.create_all(bind=engine)
app.include_router(customer_router)
app.include_router(product_router)
app.include_router(sales_router)

@app.get("/")
def root():
    return {
        "message": "BolHisab API is running!",
        "assistant": "AIRA",
        "version": "2.0.0"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}
