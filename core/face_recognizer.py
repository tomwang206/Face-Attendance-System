import numpy as np
from insightface.app import FaceAnalysis

class FaceRecognizer:
    def __init__(self):
        self.app = FaceAnalysis(
            name = 'buffalo_l',
            allowed_modules = ['detection', 'recognition'],
            providers = ['CUDAExecutionProvider', 'CPUExecutionProvider']
        )

    def start(self, det_size=(320, 320), det_thresh=0.6):
        self.app.prepare(ctx_id=0, det_size=det_size, det_thresh=det_thresh)
        print('FaceRecognizer đã khởi động!')

    def get(self, frame):
        faces = self.app.get(frame)
        if not faces: return faces
        results = []
        for face in faces:
            embedding = face.embedding / np.linalg.norm(face.embedding)
            results.append((face, embedding))
        return results  # list of (face, embedding)