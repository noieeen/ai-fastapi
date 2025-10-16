from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import get_token_header

router = APIRouter(
    prefix="/items",
    tags=["items"],
    responses={404: {"description": "Not found"}},
)


fake_items_db = {"plumbus": {"name": "Plumbus"}, "gun": {"name": "Portal Gun"}}


# Public route - no token required
@router.get("/")
async def read_items():
    return fake_items_db


# Protected route - token required
@router.get("/{item_id}", dependencies=[Depends(get_token_header)])
async def read_item(item_id: str):
    if item_id not in fake_items_db:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"name": fake_items_db[item_id]["name"], "item_id": item_id}


# Protected route - token required for updates
@router.put(
    "/{item_id}",
    tags=["custom"],
    responses={403: {"description": "Operation forbidden"}},
    dependencies=[Depends(get_token_header)]
)
async def update_item(item_id: str):
    if item_id != "plumbus":
        raise HTTPException(
            status_code=403, detail="You can only update the item: plumbus"
        )
    return {"item_id": item_id, "name": "The great Plumbus"}


# Public route - no token required
@router.get("/public/{item_id}")
async def get_public_item_info(item_id: str):
    return {"item_id": item_id, "description": "This is public information"}
