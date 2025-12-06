import argparse
import json

import grpc

from protos import model_pb2, model_pb2_grpc


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="localhost")
    parser.add_argument("--port", type=int, default=50051)
    parser.add_argument("--features", default="0.4,-0.2,0.1", help="comma separated numbers")
    parser.add_argument("--timeout", type=float, default=5.0)
    args = parser.parse_args()

    features = []
    for item in args.features.split(","):
        item = item.strip()
        if item:
            features.append(float(item))

    channel = grpc.insecure_channel(f"{args.host}:{args.port}")
    stub = model_pb2_grpc.PredictionServiceStub(channel)

    health = stub.Health(model_pb2.HealthRequest(), timeout=args.timeout)
    print(json.dumps({"status": health.status, "modelVersion": health.modelVersion}))

    response = stub.Predict(model_pb2.PredictRequest(features=features), timeout=args.timeout)
    print(
        json.dumps(
            {
                "prediction": response.prediction,
                "confidence": response.confidence,
                "modelVersion": response.modelVersion,
            }
        )
    )


if __name__ == "__main__":
    main()

