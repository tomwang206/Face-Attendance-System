from pydantic import BaseModel

class WeekRow(BaseModel):
    day: str
    cnt: int

class DataStats(BaseModel):
    total_students: int
    today_attended: int
    not_attended: int
    week_rows: list[WeekRow]