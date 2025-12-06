import os
import pickle
from concurrent import futures

import grpc

from protos import model_pb2, model_pb2_grpc

PORT = int(os.getenv("PORT", "50051"))
MODEL_PATH = os.getenv("MODEL_PATH", os.path.join("models", "model.pkl"))
MODEL_VERSION = os.getenv("MODEL_VERSION", "v1.0.0")

MODEL = None
try:
    with open(MODEL_PATH, "rb") as f:
        MODEL = pickle.load(f)
except Exception as e:
    print(f"Не удалось загрузить модель: {e}")


class PredictionService(model_pb2_grpc.PredictionServiceServicer):
    def Health(self, request, context):
        return model_pb2.HealthResponse(status="ok", modelVersion=MODEL_VERSION)

    def Predict(self, request, context):
        if MODEL is None:
            context.abort(grpc.StatusCode.NOT_FOUND, "Model is not loaded")

        features = list(request.features)
        if len(features) == 0:
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, "features are empty")

        try:
            pred = MODEL.predict([features])
            prediction = pred[0] if isinstance(pred, (list, tuple)) else pred

            confidence = 0
            if hasattr(MODEL, "predict_proba"):
                proba = MODEL.predict_proba([features])
                confidence = float(proba[0][1])
        except Exception as e:
            context.abort(grpc.StatusCode.INTERNAL, f"prediction failed: {e}")

        return model_pb2.PredictResponse(
            prediction=str(prediction),
            confidence=float(confidence),
            modelVersion=MODEL_VERSION,
        )


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=5))
    model_pb2_grpc.add_PredictionServiceServicer_to_server(PredictionService(), server)
    server.add_insecure_port(f"[::]:{PORT}")
    server.start()
    print(f"Server started on port {PORT}")
    server.wait_for_termination()


if __name__ == "__main__":
    serve()

