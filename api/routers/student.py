from database.supabase_db import SupabaseDB
from database.qdrant_db import QdrantDB
from fastapi import APIRouter, HTTPException
from api.schemas.student import StudentRegister, StudentInfo

router = APIRouter(prefix='/students', tags=['Students'])

@router.post('')
def register(student: StudentRegister):
    try:
        supabase = SupabaseDB()
        supabase.save_student(student.id, student.name, student.cl)

        qdrant = QdrantDB()
        qdrant.save_embedding(student.id, student.embedding)

        return {'message': 'Đăng ký thành công'}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@router.get('/{id}', response_model=StudentInfo)
def get_student(id: str):
    supabase = SupabaseDB()
    student = supabase.get_student(id)

    if student is None:
        raise HTTPException(status_code=404, detail=f'Không tìm thấy sinh viên có mã {id}')

    return StudentInfo(id=student[0], name=student[1], cl=student[2])