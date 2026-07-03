import os
import uuid
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct

load_dotenv()

QDRANT_API_KEY = os.getenv('QDRANT_API_KEY')
QDRANT_URL = os.getenv('QDRANT_URL')

class QdrantDB:
    def __init__(self):
        self.client = QdrantClient(
            url=QDRANT_URL ,
            api_key=QDRANT_API_KEY
        )
        self.collection_name = 'face_embeddings'

    def save_embedding(self, student_id, embedding):
        self.client.upsert(
            collection_name=self.collection_name,
            points=[
                PointStruct(
                    id=uuid.uuid4(),
                    vector=embedding.tolist(),
                    payload={'student_id': student_id}
                )
            ]
        )
        print(f'Đã lưu embedding cho sinh viên có id: {student_id}!')

    def search(self, embedding, threshold=0.4):
        res = self.client.query_points(
            collection_name=self.collection_name,
            query=embedding.tolist(),
            limit=1
        ).points

        if not res: return None, 0.0

        best = res[0]
        score = best.score
        student_id = best.payload['student_id']

        if score < threshold: return None, score

        return student_id, score