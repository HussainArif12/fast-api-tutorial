from fastapi import (
    Body,
    Depends,
    FastAPI,
    File,
    Form,
    Header,
    Path,
    Query,
    HTTPException,
    UploadFile,
)
from enum import Enum
from typing import Annotated, List
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from routers import say_hello, laptop


def verify_header(x_token: Annotated[str, Header()]):
    if x_token != "fake-super-secret-token":
        raise HTTPException(status_code=400, detail="X-Token header invalid")
    return x_token


app = FastAPI(dependencies=[Depends(verify_header)])
app.include_router(say_hello.router)
app.include_router(laptop.router)


@app.get("/")
async def root():
    return {"message": "Hello, World!"}


# say_hello/myself
# -> Hello I am talking to myself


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


class LoginData(BaseModel):
    username: str = Field(title="Username of the user", max_length=50)
    password: str = Field(title="Password of the user", max_length=50)


def destructure_login_data(
    username: Annotated[str, Form()], password: Annotated[str, Form()]
) -> LoginData:
    return LoginData(username=username, password=password)


@app.post("/login")
async def login(
    login_data: Annotated[LoginData, Depends(destructure_login_data)],
    text_files: Annotated[List[UploadFile], File()],
):
    print(login_data)

    if login_data.username == "admin" and login_data.password == "password":
        for text_file in text_files:
            contents = await text_file.read()
            print(
                f"Contents of {text_file.filename} - (is {text_file.size} bytes large): {contents.decode('utf-8')}"
            )
        return {"message": "Login successful"}

    if login_data.username == "hussain":
        raise WrongUserException(name=login_data.username)

    return HTTPException(status_code=401, detail="Users other than admin not allowed")


def check_passport_dependency(
    name: Annotated[str, Body()], age: Annotated[int, Body()]
):
    if name == "Hussain" and age == 23:
        return "Passport is valid"

    raise HTTPException(status_code=401, detail="User not allowed on board")


@app.post("/check_passport")
async def check_passport(message: Annotated[str, Depends(check_passport_dependency)]):
    return {"status": message}


def get_db():
    return [
        {"id": 1, "name": "Alice"},
        {"id": 2, "name": "Bob"},
        {"id": 3, "name": "Charlie"},
    ]


def get_user_from_db(
    user_id: Annotated[int, Query()], db: Annotated[list, Depends(get_db)]
):
    print("1. Getting user")
    try:
        yield db[user_id]
    except IndexError:
        raise HTTPException(status_code=404, detail="We don't have many users")
    finally:
        print("3. Finished getting user")
        print("Cleaning up resources")


@app.get("/current_user")
async def current_user(user: Annotated[dict, Depends(get_user_from_db)]):
    print("2. User gotten")
    return {"current_user": user}


# get_db runs first
# and then get_user_from_db runs next. the value of get_db is injected into get_user_from_db
# the value of get_user_from_db is injected into current_user


class PassportChecker:
    def __init__(self, name: str, age: int):
        self.name = name
        self.age = age

    def __call__(self, name: Annotated[str, Query()], age: Annotated[int, Query()]):
        if self.name == name and self.age == age:
            return "Passport is valid"

        raise HTTPException(status_code=401, detail="User not allowed on board")


@app.get("/check_passport_class")
async def check_passport_class(
    message: Annotated[str, Depends(PassportChecker(name="Hussain", age=23))],
):
    return {"status": message}
