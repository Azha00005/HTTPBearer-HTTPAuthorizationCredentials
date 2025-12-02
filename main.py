from jose import jwt, JWTError

secret = 'o-|tdW}]>1Z6Dy66oqIr^(|eEnj{fA0*KB}TK0|GJ/z'

payload = {"sub":"12345@mail.com", "username":"LoLa", "role":"admin"}

token = jwt.encode(payload, secret, algorithm="HS256")


#ОБЯЗАТЕЛЬНО ПРИ ДЕКОДИРОВАНИИ
try:
    r=jwt.decode(token, secret, algorithms=["HS256"])
except JWTError as e:
    print(e)

