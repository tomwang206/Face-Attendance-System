from database.supabase_db import SupabaseDB
from fastapi import APIRouter, HTTPException
from api.schemas.statistics import DataStats, WeekRow

router = APIRouter(prefix='/statistics', tags=['Statistics'])

@router.get('', response_model= DataStats)
def get_statistics_data():
    try:
        supabase = SupabaseDB()
        stats = supabase.get_statistics()
        week_rows_converted = [WeekRow(day=str(row[0]), cnt=row[1]) for row in stats['week_rows']]

        return DataStats(total_students=stats['total_students'], 
                         today_attended=stats['today_attended'],
                         not_attended=max(stats['total_students'] - stats['today_attended'], 0), 
                         week_rows=week_rows_converted)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))