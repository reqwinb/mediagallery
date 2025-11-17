from fastapi import FastAPI
import redis
import os

app = FastAPI()

redis_client = redis.Redis(host=os.getenv('REDIS_HOST', 'localhost'), port=6379, decode_responses=True)

@app.get("/")
def read_root():
    redis_client.incr('visits')
    visits = redis_client.get('visits')
    return {"message": "Hello Docker Compose", "visits": visits}

@app.get("/cache/{key}")
def set_cache(key: str, value: str = "default"):
    redis_client.set(key, value)
    return {"key": key, "value": value}

@app.get("/cache/{key}/get")
def get_cache(key: str):
    value = redis_client.get(key)
    return {"key": key, "value": value}
