from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
import uuid
from logging_middleware.logger import log_info, log_warning, log_error

app = FastAPI()


users = {}
user_counter = 0


@app.middleware("http")
async def logging_middleware(request: Request, call_next):
    log_info(f"Request: {request.method} {request.url}")
    response = await call_next(request)
    log_info(f"Response status: {response.status_code}")
    return response

class UserRegister(BaseModel):
    name: str
    email: str
    rollNo: str
    accessCode: str

class AuthRequest(BaseModel):
    name: str
    email: str
    rollNo: str
    accessCode: str
    client_id: str
    client_secret: str


@app.post("/evaluation-service/register")
def register(detail: UserRegister):
    global user_counter
    user_counter += 1
    client_id = str(uuid.uuid4())
    client_secret = str(uuid.uuid4())
    user_data = detail.dict()
    user_data.update({"client_id": client_id, "client_secret": client_secret})
    users[user_counter] = user_data
    log_info(f"User registered: {user_counter}")
    return {"id": user_counter, "data": users[user_counter]}


@app.post("/evaluation-service/auth")
def auth(req: AuthRequest):
    user = None
    for u in users.values():
        if (
            u["name"] == req.name
            and u["email"] == req.email
            and u["rollNo"] == req.rollNo
            and u["accessCode"] == req.accessCode
            and u["client_id"] == req.client_id
            and u["client_secret"] == req.client_secret
        ):
            user = u
            break
    if not user:
        log_warning("Invalid auth attempt")
        raise HTTPException(status_code=401, detail="Invalid credentials")
    access_token = str(uuid.uuid4())
    expires_in = 3600
    log_info(f"User authenticated: {req.name}")
    return {"token_type": "Bearer", "access_token": access_token, "expires_in": expires_in}


@app.get("/evaluation-service/users")
def get_users():
    return users


























































