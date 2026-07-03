import cv2 as cv
from insightface.app import FaceAnalysis

print('Đang khởi chạy chương trình...')
app = FaceAnalysis(
    name = 'buffalo_l', 
    allowed_modules = ['detection'],
    providers = ['CPUExecutionProvider']
    )
app.prepare(ctx_id = 0, det_size = (640, 640), det_thresh= 0.6)

cam = cv.VideoCapture(0)
if not cam.isOpened(): 
    print('Lỗi: Không mở được camera!')
    exit()

print('Đang mở camera...')
while True:
    res, frame = cam.read()
    if not res:
        print('Lỗi: Không thể nhận dữ liệu từ camera!')
        break

    frame = cv.flip(frame, 1)
    faces = app.get(frame)
    for face in faces:
        bbox = face.bbox.astype(int)
        x1, y1, x2, y2 = bbox
        score = face.det_score * 100
        cv.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv.putText(frame, f'Detect: {int(score)}%', (x1, y1 - 10), 
                    cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
    cv.imshow('Face-Attendance-System', frame)
    key = cv.waitKey(1) & 0xFF
    if key == ord('q') or key == ord('Q'):
        break

cam.release()
cv.destroyAllWindows()
print('Đóng camera an toàn!')

