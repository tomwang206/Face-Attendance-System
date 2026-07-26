import numpy as np
from database.supabase_db import SupabaseDB
from database.qdrant_db import QdrantDB
from fastapi import APIRouter, HTTPException
from api.schemas.attendance import AttendanceHistory, AttendanceCheck, AttendanceResult

router = APIRouter(prefix='/attendance', tags=['Attendance'])

@router.get('/history', response_model=list[AttendanceHistory])
def get_attendance_history():
    try:
        supabase = SupabaseDB()
        raw_data = supabase.get_attendance_history()
        records = []
        for student_id, name, class_name, time in raw_data:
            formatted_time = time.strftime('%H:%M:%S %d/%m/%Y') if hasattr(time, 'strftime') else str(time)
            records.append(AttendanceHistory(
                student_id=student_id,
                name=name,
                cl=class_name,
                time=formatted_time
            ))
        return records

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@router.post('', response_model=AttendanceResult)
def attend(check: AttendanceCheck):
    qdrant = QdrantDB()
    student_id, score = qdrant.search(np.array(check.embedding))
    if student_id is None:
        return AttendanceResult(status=0, student_id='—', 
                                name='—', cl='—', score=score)
    else:
        supabase = SupabaseDB()
        student = supabase.get_student(student_id)
        if supabase.save_attendance(student_id):
            return AttendanceResult(status=1, student_id=student[0],
                                    name=student[1], cl=student[2], score=score)
        else:
            return AttendanceResult(status=2, student_id=student[0],
                                    name=student[1], cl=student[2], score=score)
