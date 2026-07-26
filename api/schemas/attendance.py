from pydantic import BaseModel

class AttendanceHistory(BaseModel):
    student_id: str
    name: str
    cl: str
    time: str

class AttendanceCheck(BaseModel):
    embedding: list[float]

class AttendanceResult(BaseModel):
    status: int
    student_id: str 
    name: str
    cl: str
    score: float

