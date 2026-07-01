import cv2 as cv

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
    frame = cv.flip(frame,1)
    cv.imshow('Face Attendance System - Test Webcam', frame)
    if cv.waitKey(1) & 0xFF == ord('q'): 
        break

cam.release()
cv.destroyAllWindows()
print('Đóng camera an toàn!')