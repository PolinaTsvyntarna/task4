import os
from flask import Flask, jsonify
import redis
import time


def create_redis_client() -> redis.Redis:
	redis_host = os.getenv("REDIS_HOST", "localhost")
	redis_port = int(os.getenv("REDIS_PORT", "6379"))
	client = redis.Redis(host=redis_host, port=redis_port, decode_responses=True)
	# Wait for Redis to be ready on container startup to avoid race conditions
	max_attempts = int(os.getenv("REDIS_WAIT_ATTEMPTS", "30"))
	delay_seconds = float(os.getenv("REDIS_WAIT_DELAY", "0.5"))
	for attempt in range(1, max_attempts + 1):
		try:
			client.ping()
			break
		except Exception:
			if attempt == max_attempts:
				raise
			time.sleep(delay_seconds)
	return client


app = Flask(__name__)
redis_client = create_redis_client()


@app.get("/")
def index() -> str:
	count = redis_client.incr("hits")
	return f"Hello from Docker Compose! Hits: {count}\n"


@app.get("/health")
def health():
	try:
		redis_client.ping()
		return jsonify(status="ok"), 200
	except Exception as exc:  # noqa: BLE001 - return as json error
		return jsonify(status="error", error=str(exc)), 500


if __name__ == "__main__":
	app.run(host="0.0.0.0", port=5000)


