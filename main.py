from fastapi import FastAPI, Form, Path, Query, UploadFile, File, HTTPException
from enum import Enum
from typing import Annotated, List
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

app = FastAPI()


@app.get("/")
async def root():
    return {"message": "Hello, World!"}


# say_hello/myself
# -> Hello I am talking to myself


@app.get("/say_hello/myself")
async def say_hello():
    return {"message": "Hello! I am talking to myself"}


@app.get("/say_hello/{name}")
async def say_hello(name):
    return {"message": f"Hello, {name}!"}


@app.get("/say_age/{age}")
async def say_age(age: int):
    return {"message": f"You are {age} years old!"}


class KpopGroup(str, Enum):
    twice = "TWICE"
    blackpink = "BLACKPINK"
    red_velvet = "RED VELVET"


@app.get("/kpop/{group}")
async def get_kpop_group(group: KpopGroup):
    if group == KpopGroup.twice:
        return {"message": "You selected TWICE! Great choice"}

    elif group == KpopGroup.blackpink:
        return {"message": "You selected BLACKPINK! Awesome! I love their songs!"}

    elif group == KpopGroup.red_velvet:
        return {"message": "You selected RED VELVET! They have a unique style!"}


names = [
    {"name": "Minji", "age": 21},
    {"name": "Hanni", "age": 21},
    {"name": "Danielle", "age": 20},
    {"name": "Haerin", "age": 20},
    {"name": "Hyein", "age": 17},
]


class FilterParams(BaseModel):
    index: int | None = None
    name: str | None = None


class Person(BaseModel):
    name: str = Field(
        title="Name of the member", max_length=50, pattern=r"^[A-Z][a-z]+$"
    )
    age: int = Field(title="Age of the member", gt=17, lt=100)


@app.get("/names/")
async def get_people(filter_query: Annotated[FilterParams, Query()]):
    index = filter_query.index
    name = filter_query.name

    if index is None and name is None:
        return {"message": names}

    if index is not None and name is None:

        if index < 0 or index >= len(names):
            return {"error": "Index out of range"}

        return names[index]

    if index is None and name is not None:
        for person in names:
            if person["name"] == name:
                return {"message": person}
        return {"error": "Name not found"}

    if index is not None and name is not None:
        return {"error": "Please provide either index or name, not both."}


@app.post("/names/")
async def add_person(person: Person):
    names.append(person.model_dump())
    return {"message": "Person added successfully", "person": person}


@app.get("/names/{name_path_param}")
async def get_people_new(
    filter_query: Annotated[FilterParams, Query()],
    name_path_param: Annotated[
        str, Path(title="Name to print out", max_length=50, pattern=r"^[A-Z][a-z]+$")
    ],
    person: Person | None = None,
):
    index = filter_query.index
    name = filter_query.name

    if index is None and name is None:
        return {"message": names, "path_param": name_path_param, "person": person}

    if index is not None and name is None:

        if index < 0 or index >= len(names):
            return {"error": "Index out of range"}

        return {
            "message": names[index],
            "path_param": name_path_param,
            "person": person,
        }

    if index is None and name is not None:
        for person in names:
            if person["name"] == name:
                return {
                    "message": person,
                    "path_param": name_path_param,
                    "person": person,
                }
        return {"error": "Name not found"}

    if index is not None and name is not None:
        return {"error": "Please provide either index or name, not both."}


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


laptops = []


@app.post("/laptop/", response_model=LaptopNoPrice)
async def add_laptop(laptop: Laptop) -> Laptop:
    laptops.append(laptop.model_dump())
    return laptop


@app.get("/laptop/")
async def get_laptops() -> list[Laptop]:
    return laptops


@app.get("/laptop/{laptop_id}", response_model_exclude={"price"})
async def get_laptop(laptop_id: int) -> Laptop:
    if laptop_id < 0 or laptop_id >= len(laptops):
        return {"error": "Laptop ID out of range"}
    return laptops[laptop_id]


class BandWithMembers(BaseModel):
    band_name: str
    members: list[Person]


bands = []


@app.post("/bands/")
async def add_band(band: BandWithMembers):
    bands.append(band.model_dump())
    members_length = len(band.members)
    return {"message": f"Band added successfully with {members_length}", "band": band}


@app.get("/bands/")
async def get_bands():
    return {"bands": bands}


class WrongUserException(Exception):
    def __init__(self, name: str):
        self.name = name


@app.exception_handler(WrongUserException)
async def wrong_user_exception_handler(request, exc: WrongUserException):
    return JSONResponse(
        status_code=400, content={"message": f"{exc.name} is not allowed"}
    )


@app.post("/login")
async def login(
    username: Annotated[str, Form()],
    password: Annotated[str, Form()],
    text_files: Annotated[List[UploadFile], File()],
):
    print(username, password)

    if username == "admin" and password == "password":
        for text_file in text_files:
            contents = await text_file.read()
            print(
                f"Contents of {text_file.filename} - (is {text_file.size} bytes large): {contents.decode('utf-8')}"
            )
        return {"message": "Login successful"}

    if username == "hussain":
        raise WrongUserException(name=username)

    return HTTPException(status_code=401, detail="Users other than admin not allowed")


class LaptopForm(BaseModel):
    brand: str
    model: str
    base_price: float = Field(title="Base price of the laptop", gt=100, lt=1000)
    top_price: float = Field(title="Top price of the laptop", gt=1000, lt=5000)


@app.post("/laptop/form")
async def add_laptop_form(data: Annotated[LaptopForm, Form()]):
    print(data)
    price = LaptopPrice(base_price=data.base_price, top_price=data.top_price)
    laptops.append(
        {"brand": data.brand, "model": data.model, "price": price.model_dump()}
    )
    return data
