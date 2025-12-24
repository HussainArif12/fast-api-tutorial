from fastapi import FastAPI, Query
from enum import Enum
from typing import Annotated
from pydantic import BaseModel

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
    name: str
    age: int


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
    name_path_param: str,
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
