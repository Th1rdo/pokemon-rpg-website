from fastapi import Request, HTTPException
from itsdangerous import URLSafeSerializer
from starlette.responses import RedirectResponse

# Hard-coded users (username: password)
USERS = {
    "tiago": "huntermode",
    "joao": "adsboss",
    "moura": "builder",
    "daniela": "psyqueen",
    "guest": "demo",
}

SECRET = "change-this-string"  # put env var in prod
serializer = URLSafeSerializer(SECRET, salt="pokemon-session")

SESSION_COOKIE = "poke_session"

def create_session(username: str) -> str:
    return serializer.dumps({"u": username})

def read_session(cookie: str):
    try:
        data = serializer.loads(cookie)
        return data.get("u")
    except Exception:
        return None

def require_user(req: Request):
    cookie = req.cookies.get(SESSION_COOKIE)
    user = read_session(cookie) if cookie else None
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return user

def logout_response():
    resp = RedirectResponse("/login", status_code=303)
    resp.delete_cookie(SESSION_COOKIE)
    return resp