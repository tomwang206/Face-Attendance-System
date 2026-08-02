FROM python:3.11-slim

WORKDIR /app

# Cài dependencies trước để tận dụng Docker layer cache
COPY api/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy code cần thiết cho API
COPY api/ ./api/
COPY database/ ./database/

# Copy file .env (xem lưu ý bảo mật ở dưới)
# COPY .env .

EXPOSE 8000

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]