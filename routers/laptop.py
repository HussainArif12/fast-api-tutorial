from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException, Query
from pydantic import BaseModel, Field


def laptop_query_checker(laptop_name: Annotated[str, Query()]):
    if laptop_name != "Framework 13":
        raise HTTPException(status_code=400, detail="Laptop name must be Framework 13")


router = APIRouter(
    prefix="/laptop", tags=["laptop"], dependencies=[Depends(laptop_query_checker)]
)


class LaptopPrice(BaseModel):
    base_price: float = Field(title="Base price of the laptop", gt=100, lt=1000)
    top_price: float = Field(title="Top price of the laptop", gt=1000, lt=5000)


class Laptop(BaseModel):
    brand: str
    model: str
    price: LaptopPrice


class LaptopNoPrice(BaseModel):
    brand: str
    model: str


class LaptopForm(BaseModel):
    brand: str
    model: str
    base_price: float = Field(title="Base price of the laptop", gt=100, lt=1000)
    top_price: float = Field(title="Top price of the laptop", gt=1000, lt=5000)


laptops = []


@router.post("/", response_model=LaptopNoPrice)
async def add_laptop(laptop: Laptop) -> Laptop:
    laptops.append(laptop.model_dump())
    return laptop


@router.get("/")
async def get_laptops() -> list[Laptop]:
    return laptops


@router.get("/{laptop_id}", response_model_exclude={"price"})
async def get_laptop(laptop_id: int) -> Laptop:
    if laptop_id < 0 or laptop_id >= len(laptops):
        return {"error": "Laptop ID out of range"}
    return laptops[laptop_id]


@router.post("/form")
async def add_laptop_form(data: Annotated[LaptopForm, Form()]):
    print(data)
    price = LaptopPrice(base_price=data.base_price, top_price=data.top_price)
    laptops.append(
        {"brand": data.brand, "model": data.model, "price": price.model_dump()}
    )
    return data
