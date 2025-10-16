from fastapi import APIRouter

router = APIRouter()


@router.get("/orders/", tags=["orders"])
async def read_orders():
    return [{"username": "Rick"}, {"username": "Morty"}]


@router.get("/orders/me", tags=["orders"])
async def read_user_me():
    return {"username": "fakecurrentuser"}


@router.get("/orders/{username}", tags=["orders"])
async def read_user(username: str):
    return {"username": username}