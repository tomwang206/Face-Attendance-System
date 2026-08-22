# FACE-ATTENDANCE-SYSTEM

An automated attendance system utilizing facial detection and recognition, tailored for small-to-medium-sized businesses and organizations.

## 📸 Demo

![Home page](docs/images/home_page.png)

![Attendance page](docs/images/attendance_page.png)

![Statistics page](docs/images/statistics_page.png)

## ✨ Features

- 📝 Face registration (collect 30 face frames, calculate average embedding).
- 📷 Real-time attendance through webcam, automatically recognize faces.
- 📊 Check attendance history
- 📈 Data visualization (today attend, weekly data statistics,...).
- 🔄 Update UI spontaneously when new data becomes available

## 🏗️ System Architecture

```mermaid
flowchart TB
    subgraph CLIENT["🖥️ PyQt6 Client (Local)"]
        direction TB
        CAM["📷 Camera\n(OpenCV)"]
        FR["🧠 Face Detection & Recognition\n(InsightFace + CUDA/GPU)"]
        UI["🪟 UI Layer\n(QThread - Threading)"]
        CAM -->|Frames| FR
        FR -->|Vector embedding| UI
    end

    subgraph DOCKER["🐳 Docker Container"]
        direction TB
        API["⚡ FastAPI Server"]
        BL["📦 Business Logic"]
        DA["🔌 Database Access Layer"]
        API --> BL
        BL --> DA
    end

    subgraph DB["☁️ Cloud / Data Layer"]
        direction TB
        SB[("🐘 Supabase\nPostgreSQL")]
        QD[("🔍 Qdrant\nVector Database")]
    end

    UI -- "Request" --> API
    API -- "Response" --> UI

    DA -->|"SQL queries"| SB
    DA -->|"Vector search"| QD

    style CLIENT fill:#1e3a5f,stroke:#4a90d9,color:#e8f4fd
    style DOCKER fill:#1a3a2a,stroke:#4caf50,color:#e8f5e9
    style DB fill:#3a1a3a,stroke:#9c27b0,color:#f3e5f5
    style CAM fill:#0d2137,stroke:#4a90d9,color:#b3d9f7
    style FR fill:#0d2137,stroke:#ff9800,color:#ffe0b2
    style UI fill:#0d2137,stroke:#4a90d9,color:#b3d9f7
    style API fill:#0d1f0d,stroke:#4caf50,color:#c8e6c9
    style BL fill:#0d1f0d,stroke:#4caf50,color:#c8e6c9
    style DA fill:#0d1f0d,stroke:#4caf50,color:#c8e6c9
    style SB fill:#1a0d1a,stroke:#9c27b0,color:#e1bee7
    style QD fill:#1a0d1a,stroke:#e91e63,color:#fce4ec
```

## 🛠️ Tech Stack

**Client:**
- PyQt6 — UI Desktop
- OpenCV — Webcam
- InsightFace (ONNX Runtime + CUDA) — Face detection & embedding
- httpx — Send http request to API

**Backend:**
- FastAPI — RESTful API
- SQLAlchemy — ORM for PostgreSQL
- Pydantic — data validation & serialization
- Uvicorn — ASGI server

**Database:**
- Supabase (PostgreSQL) — Storing info student, attendance history
- Qdrant — Vector database for embedding research

**DevOps:**
- Docker — containerize API server

## 📁 Folder Structure

```
Face-Attendance-System/
├── api/                      # FastAPI backend
│   ├── routers/              # API endpoints 
│   ├── schemas/              # Pydantic models (request/response)
│   └── main.py               # API entry point
├── core/                     # Camera, FaceRecognizer (client)
├── database/                 # SupabaseDB, QdrantDB (data access layer)
├── presentation/             # PyQt6 UI
│   └── pages/                # Home page, Register page, Attendance page... 
├── services/                 # Business logic (Register/Attendance Service)
├── Dockerfile                # Containerize API Server
├── requirements.txt          # Library & Dependencies 
├── api/requirements.txt      # Dependencies for API (Docker)
└── main.py                   # Entry point client (PyQt6)
```
## 🚀 Setup & Run

### Requires
- Python 3.11+
- Docker Desktop
- Tài khoản Supabase (PostgreSQL) và Qdrant Cloud
- GPU NVIDIA (khuyến nghị, để face recognition chạy nhanh hơn)

### 1. Clone repository
\`\`\`bash
git clone https://github.com/tomwang206/Face-Attendance-System.git
cd Face-Attendance-System
\`\`\`

### 2. Setup environment variable
Tạo file `.env` ở thư mục gốc:

\`\`\`env
SUPABASE_URL=postgresql://...
QDRANT_URL=https://...
QDRANT_API_KEY=...
\`\`\`

> ⚠️ **Lưu ý**: Nên dùng Supabase **Session Pooler** connection string thay vì 
> Direct Connection — container Docker không hỗ trợ IPv6 mặc định, trong khi 
> Direct Connection ưu tiên trả về địa chỉ IPv6.

### 3. Running API Server (Docker)
\`\`\`bash
docker build -t face-attendance-api .
docker run -d -p 8000:8000 --env-file .env --name FAS-api face-attendance-api
\`\`\`

Check server running: http://127.0.0.1:8000/docs

### 4. Running Client
\`\`\`bash
python -m venv .venv
.venv\\Scripts\\activate          # Windows
pip install -r requirements.txt
python main.py
\`\`\`

## 📡 API Reference

| Method | Endpoint | Describe |
|--------|----------|-------|
| `POST` | `/students` | Regiter new student (save information + embedding) |
| `GET` | `/students/{id}` | Get student infor by ID / check exists |
| `POST` | `/attendance` | Timekeeping — Vector search, save attendance |
| `GET` | `/attendance/history` | Get attendance history |
| `GET` | `/statistics` | Get statistics |

Full API docs (Swagger UI) : access it when server is running `http://127.0.0.1:8000/docs`

## 🧩 Resolved technical problems

- **Threading & Race Condition**: Đồng bộ dữ liệu real-time giữa nhiều 
  `QThread` (camera stream, API calls) mà không block UI thread. Áp dụng 
  debounce/throttle để tránh spam request khi nhiều người chấm công liên tục 
  trong thời gian ngắn.

- **Tách biệt Face Recognition khỏi Business Logic**: Face detection và 
  tạo embedding chạy ở client (tận dụng GPU local qua CUDA), chỉ gửi vector 
  embedding (~vài KB) lên server thay vì gửi ảnh gốc mỗi frame — giảm tải 
  network, giữ độ trễ thấp cho nhận diện real-time.

- **IPv6 Connectivity trong Docker**: Container không có route tới IPv6 
  mặc định, trong khi Supabase Direct Connection trả về địa chỉ IPv6 → 
  chuyển sang Supabase **Session Pooler** (IPv4-proxied) để giải quyết 
  triệt để, không ảnh hưởng hiệu năng.

- **Timezone Handling**: Chuẩn hóa thời gian điểm danh theo giờ Việt Nam 
  (`Asia/Ho_Chi_Minh`) ngay ở tầng SQL, tránh lỗi logic "đã điểm danh hôm nay 
  chưa" bị sai lệch do server lưu theo UTC.

## 🗺️ Roadmap

- [x] **Phase 1**: GUI (PyQt6) + tính năng cơ bản (đăng ký, chấm công, lịch sử, thống kê)
- [x] **Phase 2**: FastAPI Backend + Docker (tách kiến trúc client-server)
- [ ] **Phase 3**: Kafka + Spark Streaming — xử lý sự kiện điểm danh real-time
- [ ] **Phase 4**: Airflow + Spark Batch — pipeline báo cáo định kỳ
- [ ] **Phase 5**: ClickHouse — data warehouse cho phân tích dữ liệu lớn
- [ ] **Phase 6**: Deploy lên AWS
- [ ] **Phase 7**: Monitoring với Grafana

## 👤 Author

**[Duc Quang Tran]**
- GitHub: [tomwang206](https://github.com/tomwang206)
- Email: ducquangahihi@gmail.com