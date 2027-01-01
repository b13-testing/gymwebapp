FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY server server
COPY web web
RUN useradd -m appuser && mkdir /data && chown appuser /data
USER appuser
ENV DATABASE_PATH=/data/fitness.db
EXPOSE 8000
CMD ["waitress-serve","--listen=0.0.0.0:8000","server.app:app"]
