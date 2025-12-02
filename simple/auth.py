from datetime import datetime, timedelta, timezone

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel
from simple.db import User, get_db
from sqlalchemy.orm import Session

# to get a string like this run:
# openssl rand -hex 32
SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
token_schema=HTTPBearer()


class Hash:
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

#пароль верифицируется +хэш из базы, с которым сравнивают
    def verify_password(self, plain_password, hashed_password):
        return self.pwd_context.verify(plain_password, hashed_password)

#преобразовывает и возвращает хэш
    def get_password_hash(self, password):
        return self.pwd_context.hash(password)


#создаем токе ACCESS 
async def create_access_token(data: dict, expires_delta: float | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

#вызывается при попытке получения доступа к закрытому маршруту
#достает header
async def get_current_user(
        token: HTTPAuthorizationCredentials = Depends(token_schema),
        db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    #расшифровываем токен
    try:
        payload = jwt.decode(token.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user: User | None = db.query(User).filter(User.email == email).first()

    if user is None:
        raise credentials_exception
    #возвращаем пользователя если нет ошибки из БД
    return user