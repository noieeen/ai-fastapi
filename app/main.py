from fastapi import Depends, FastAPI

from .dependencies import get_query_token, get_token_header
from app.internal import admin
from app.routers import items
from app.routers import users


app = FastAPI(title="E-commerce API", version="1.0.0")

# Users router without token protection (public)
app.include_router(users.router)

# Items router with mixed protection (some routes protected, some public)
app.include_router(items.router)
app.include_router(
    admin.router,
    prefix="/admin",
    tags=["admin"],
    dependencies=[Depends(get_token_header)],
    responses={418: {"description": "I'm a teapot"}},
)


# Root endpoint without token protection (public)
@app.get("/")
async def root():
    return {"message": "Hello Bigger Applications!"}

# Protected endpoint with token at individual route level
@app.get("/protected", dependencies=[Depends(get_query_token)])
async def protected_route():
    return {"message": "This is a protected route"}

openapi = app.openapi()
