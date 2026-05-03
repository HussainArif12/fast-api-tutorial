from fastapi import APIRouter

router = APIRouter(prefix="/say_hello", tags=["say_hello"])


@router.get("/myself")
async def say_hello():
    return {"message": "Hello! I am talking to myself"}


@router.get("/{name}")
async def say_hello(name):
    return {"message": f"Hello, {name}!"}
