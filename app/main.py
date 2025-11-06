from fastapi import FastAPI, Request, Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .db import init_db, get_session
from .auth import USERS, create_session, read_session, require_user, SESSION_COOKIE, logout_response
from .skills import render_tree_html, ensure_json
from sqlmodel import select
# app/main.py (only the relevant additions)
from fastapi import Depends, Form, HTTPException
from fastapi.responses import RedirectResponse
from sqlmodel import Session, select
from .db import engine
from .models import TeamMember
from .auth import require_user
from .pokeapi import get_all_names_sync, get_pokemon
# in /team GET route
from .models import TeamMember
from sqlmodel import Session, select

app = FastAPI(title="PokéRPG")

app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

@app.on_event("startup")
def _startup():
    init_db()
    ensure_json()

# ---------- Auth ----------
@app.get("/login", response_class=HTMLResponse)
def login_page(req: Request):
    return templates.TemplateResponse("login.html", {"request": req, "error": None})

@app.post("/login")
def do_login(req: Request, username: str = Form(...), password: str = Form(...)):
    if USERS.get(username) == password:
        resp = RedirectResponse("/team", status_code=303)
        resp.set_cookie(SESSION_COOKIE, create_session(username), httponly=True, samesite="lax")
        return resp
    return templates.TemplateResponse("login.html", {"request": req, "error": "Credenciais inválidas."})

@app.get("/logout")
def logout():
    return logout_response()

def current_user(req: Request):
    cookie = req.cookies.get(SESSION_COOKIE)
    return read_session(cookie) if cookie else None

# ---------- Team ----------
@app.get("/", response_class=HTMLResponse)
def home(req: Request):
    return RedirectResponse("/team")

@app.get("/team", response_class=HTMLResponse)
def team_page(request: Request, user=Depends(require_user)):
    with Session(engine) as s:
        rows = s.exec(select(TeamMember).where(TeamMember.user == user).order_by(TeamMember.id.desc())).all()
    context = {"request": request, "team": rows}
    return templates.TemplateResponse("team.html", context)

@app.post("/team/add")
async def add_to_team(poke: str = Form(...), user=Depends(require_user)):
    data = await get_pokemon(poke)  # accepts name or id
    # map stats
    stats = data["stats"]
    tm = TeamMember(
        user=user,
        poke_id=data["id"],
        name=data["name"],
        sprite_url=data["artwork"] or data["sprite"],
        types_csv=",".join(data["types"]),
        hp=stats.get("hp", 0),
        attack=stats.get("attack", 0),
        defense=stats.get("defense", 0),
        sp_atk=stats.get("special-attack", 0),
        sp_def=stats.get("special-defense", 0),
        speed=stats.get("speed", 0),
    )
    with Session(engine) as s:
        s.add(tm)
        s.commit()
    return RedirectResponse("/team", status_code=303)

@app.post("/team/remove")
def team_remove(req: Request, poke_id: int = Form(...), user: str = Depends(require_user)):
    from .db import engine
    from sqlmodel import Session, select
    with Session(engine) as s:
        p = s.get(Pokemon, poke_id)
        if p and p.owner == user:
            s.delete(p); s.commit()
    return RedirectResponse("/team", status_code=303)

@app.get("/pokemon/search")
def pokemon_search(q: str = "", user=Depends(require_user)):
    ql = q.strip().lower()
    options = get_all_names_sync()
    if ql:
        options = [o for o in options if ql in o["name"].lower()]
    return {"results": options[:50]}  # basic JSON for autocomplete

# ---------- Skills ----------
@app.get("/skills", response_class=HTMLResponse)
def skills_page(req: Request, user: str = Depends(require_user)):
    tree_html = render_tree_html()
    return templates.TemplateResponse("skills.html", {"request": req, "user": user, "tree_html": tree_html})