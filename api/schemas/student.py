from pydantic import BaseModel

class StudentRegister(BaseModel):
    id: str
    name: str
    cl: str
    embedding: list[float]

class StudentInfo(BaseModel):
    id: str
    name: str
    cl: str