import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

DATABASE_URL = os.getenv('SUPABASE_URL')

engine = create_engine(DATABASE_URL)

try:
    with engine.connect() as connect:
        result = connect.execute(text('SELECT version()'))
        version = result.fetchone()
        print(f'Kết nối Supabase thành công!')
        print(f'PostgreSQL version: {version[0]}')
except Exception as e:
    print(f'Lỗi kết nối: {e}')