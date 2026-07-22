from pydantic import BaseModel

class AttendanceHistory(BaseModel):
    student_id: str
    name: str
    cl: str
    time: str
