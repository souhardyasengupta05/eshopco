import os
from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from starlette.middleware.sessions import SessionMiddleware
from authlib.integrations.starlette_client import OAuth

app = FastAPI()
app.add_middleware(SessionMiddleware, secret_key="test-secret-123")

oauth = OAuth()
oauth.register(
    name="google",
    client_id="884768342431-u921a3mebqpujqanj268appf5qbucabt.apps.googleusercontent.com",
    client_secret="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",
    server_metadata_url="https://accounts.google.com/.well-known/openid_configuration",
    client_kwargs={"scope": "openid email profile"},
)

@app.get("/")
async def home(request: Request):
    user = request.session.get("user")
    if user:
        return f"Hello {user['email']}! <br><a href='/id_token'>Get ID Token</a> | <a href='/logout'>Logout</a>"
    
    if "code" in request.query_params:
        token = await oauth.google.authorize_access_token(request)
        request.session["user"] = token["userinfo"]
        request.session["id_token"] = token.get("id_token")
        return RedirectResponse("/")
    
    return "Welcome! <a href='/login'>Login with Google</a>"

@app.get("/login")
async def login(request: Request):
    return await oauth.google.authorize_redirect(request, "http://localhost:8000/")

@app.get("/id_token")
async def get_id_token(request: Request):
    id_token = request.session.get("id_token")
    user = request.session.get("user")
    if not id_token:
        return "No ID token found. Please login again."
    
    return {
        "id_token": id_token,
        "user_email": user.get("email") if user else None
    }

@app.get("/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, port=8000)