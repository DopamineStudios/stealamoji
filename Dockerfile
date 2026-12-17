FROM python:3.15-slim AS builder
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvbin
WORKDIR /app
COPY . .
RUN /uvbin pip install --system .

FROM python:3.15-slim
WORKDIR /app
COPY --from=builder /usr/local/lib/python3.15/site-packages /usr/local/lib/python3.15/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin
COPY src/ /app/src/
COPY main.py /app/main.py
CMD ["python", "main.py"]
