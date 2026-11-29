---
name: redis-caching-patterns
description: Redis patterns: cache-aside, pub/sub, rate limiting, streams, distributed locks
tags: [redis, caching, pubsub, rate-limiting, streams, python, distributed-lock]
tier: on-demand
version: 1.0.0
---

# Redis Caching Patterns — Production Guide

## Connect
```python
import redis.asyncio as aioredis
redis_client = aioredis.from_url('redis://localhost:6379',
    password='secret', decode_responses=True, max_connections=20)
```

## Cache-Aside
```python
import json

async def get_user(user_id: str) -> dict:
    cached = await redis_client.get(f'user:{user_id}')
    if cached: return json.loads(cached)
    user = await db.users.find_one({'_id': user_id})
    if user: await redis_client.setex(f'user:{user_id}', 3600, json.dumps(user))
    return user

async def invalidate_user(user_id: str):
    await redis_client.delete(f'user:{user_id}')
```

## Sliding Window Rate Limit
```python
import time

async def is_rate_limited(identifier: str, limit=100, window=60) -> bool:
    now = time.time()
    key = f'rate:{identifier}'
    pipe = redis_client.pipeline()
    pipe.zremrangebyscore(key, 0, now - window)
    pipe.zadd(key, {str(now): now})
    pipe.zcard(key)
    pipe.expire(key, window)
    results = await pipe.execute()
    return results[2] > limit
```

## Pub/Sub
```python
async def publish(channel: str, event: dict):
    await redis_client.publish(channel, json.dumps(event))

async def subscribe(channel: str):
    pubsub = redis_client.pubsub()
    await pubsub.subscribe(channel)
    async for msg in pubsub.listen():
        if msg['type'] == 'message':
            await handle(json.loads(msg['data']))
```

## Distributed Lock (atomic)
```python
import uuid

async def acquire_lock(resource: str, ttl=30) -> str | None:
    lock_id = str(uuid.uuid4())
    acquired = await redis_client.set(f'lock:{resource}', lock_id, nx=True, ex=ttl)
    return lock_id if acquired else None

RELEASE_LUA = 'if redis.call("get",KEYS[1])==ARGV[1] then return redis.call("del",KEYS[1]) else return 0 end'

async def release_lock(resource: str, lock_id: str) -> bool:
    r = await redis_client.eval(RELEASE_LUA, 1, f'lock:{resource}', lock_id)
    return bool(r)
```

## Streams
```python
async def produce(stream: str, data: dict):
    await redis_client.xadd(stream, data, maxlen=10000)

async def consume(stream: str, group: str, consumer: str):
    try: await redis_client.xgroup_create(stream, group, '$', mkstream=True)
    except Exception: pass
    while True:
        msgs = await redis_client.xreadgroup(group, consumer, {stream: '>'}, count=10, block=5000)
        for _, items in msgs:
            for msg_id, fields in items:
                await process(fields)
                await redis_client.xack(stream, group, msg_id)
```

## Tips
- Use pipeline for batch ops (reduces round-trips)
- Avoid KEYS in production — use SCAN instead
- maxmemory-policy: allkeys-lru for caching use-case