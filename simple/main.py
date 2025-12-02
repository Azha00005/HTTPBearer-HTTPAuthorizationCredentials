from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr

from simple.auth import Hash, create_access_token, get_current_user
from simple.db import User, get_db

app = FastAPI()

hash_hander = Hash()


class UserMode(BaseModel):
    email:EmailStr
    password: str


@app.post('/signup')
async def signup(body:UserMode, db: Session = Depends(get_db)):
    exist_user : User | None = db.query(User).filter(User.email == body.email).first()
    if exist_user:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail='Account exist')
    
    new_user=User(email=body.email, password = hash_hander.get_password_hash(body.password))
    db.add(new_user)
    db.commit()
    return {'id': new_user.id, "email": new_user.email}


@app.post('/login')
async def login(body:UserMode, db: Session = Depends(get_db)):
    user : User | None = db.query(User).filter(User.email == body.email).first()
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid email')
    if not hash_hander.verify_password(body.password, user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid password')
    
    access_token = await create_access_token(data={"sub":user.email})
    return {'access_token': access_token, "token_type": "bearer"}


@app.get("/")
async def secret(current_user: User = Depends(get_current_user)):
    return {"message:" f"{current_user}"}