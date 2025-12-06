# gRPC ML сервис — домашнее задание 2

Минимальный gRPC‑сервис с двумя методами `/health` и `/predict`, использующий заранее сохранённую модель (`models/model.pkl`). Сервис упакован в Docker и проверен клиентом на Python.

## Структура
- `protos/model.proto` — контракт gRPC.
- `protos/model_pb2.py`, `protos/model_pb2_grpc.py` — сгенерированные stub'ы.
- `server/server.py` — реализация сервера.
- `client/client.py` — простой клиент для /health и /predict.
- `models/model.pkl` — подготовленная модель; `models/dummy_model.py` — определение модели.
- `Dockerfile`, `.dockerignore`, `requirements.txt`.

## Установка зависимостей
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Локальный запуск сервера
```bash
python -m server.server
```
Переменные окружения: `PORT=50051`, `MODEL_PATH=models/model.pkl`, `MODEL_VERSION=v1.0.0`.

## Проверка эндпоинтов
```bash
# health через grpcurl
grpcurl -plaintext localhost:50051 mlservice.v1.PredictionService.Health

# predict через клиент
python -m client.client --features "0.4,-0.2,0.1"
```
Пример ответа клиента:
```json
{"status": "ok", "modelVersion": "v1.0.0"}
{"prediction": "1", "confidence": 0.63, "modelVersion": "v1.0.0"}
```

## Сборка и запуск Docker
```bash
docker build -t grpc-ml-service .
docker run -p 50051:50051 grpc-ml-service
```
Проверка внутри контейнера остаётся такой же (`grpcurl` или `python -m client.client` против `localhost:50051`).

