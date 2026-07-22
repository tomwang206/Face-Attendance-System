from fastapi import FastAPI
from api.routers import attendance, statistics, student

app = FastAPI(title='Face Attendance System API')
app.include_router(attendance.router)
app.include_router(statistics.router)
app.include_router(student.router)

@app.get('/status')
def status_check():
    return 'API chạy bình thường !'