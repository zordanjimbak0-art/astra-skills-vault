---
name: fastapi-rest-api
description: Production FastAPI REST API with Pydantic v2, async SQLAlchemy, JWT auth, Docker
tags: [python, fastapi, rest-api, backend, pydantic, sqlalchemy, jwt, docker]
tier: on-demand
version: 1.0.0
---

# FastAPI REST API — Production Guide

## Stack
- FastAPI 0.111+ async endpoints
- Pydantic v2 (model_config, field_validator)
- SQLAlchemy 2.0 async + asyncpg
- JWT auth via python-jose + passlib[bcrypt]

## Install
```bash
pip install fastapi uvicorn[standard] sqlalchemy[asyncio] asyncpg pydantic-settings python-jose[cryptography] passlib[bcrypt] alembic
```

## App Factory (main.py)
```python
from fastapi import FastAPI
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield

app = FastAPI(title='My API', version='1.0.0', lifespan=lifespan)
app.include_router(auth.router, prefix='/auth', tags=['auth'])
app.include_router(users.router, prefix='/users', tags=['users'])
```

## Async Database (core/database.py)
```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

DATABASE_URL = 'postgresql+asyncpg://user:pass@localhost/dbname'
engine = create_async_engine(DATABASE_URL, echo=False, pool_size=10)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)

class Base(DeclarativeBase): pass

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
```

## JWT Security (core/security.py)
```python
from datetime import datetime, timedelta, timezone
from jose import jwt
from passlib.context import CryptContext

SECRET_KEY = 'your-secret-key'
ALGORITHM = 'HS256'
pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')

def create_access_token(data: dict, expires_delta=None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=15))
    to_encode['exp'] = expire
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)
```

## Pydantic v2 Schema
```python
from pydantic import BaseModel, EmailStr, field_validator

class UserCreate(BaseModel):
    email: EmailStr
    password: str

    @field_validator('password')
    @classmethod
    def password_min_length(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        return v
```

## Protected Endpoint
```python
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl='/auth/token')

async def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get('sub')
        if not user_id: raise HTTPException(status_code=401, detail='Invalid token')
        return user_id
    except JWTError:
        raise HTTPException(status_code=401, detail='Invalid token')
```

## Tips
- `response_model_exclude_unset=True` avoids null field leaks
- Rate limiting: `slowapi` with Redis backend
- CORS: `CORSMiddleware` with explicit origin list in production
- Background tasks: `BackgroundTasks` for fire-and-forget email sends