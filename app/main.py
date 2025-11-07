from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles            # <-- add
from fastapi.responses import RedirectResponse         # <-- add

from app.api.routes import customers, portal, payments, messages, webhooks
from app.api.routes import config as config_routes
from app.api.routes import sync_ops as sync_routes

app = FastAPI(title="Wirestorm Renewals")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"],
)

# Serve the frontend folder at /frontend (and also /ui if you like)
app.mount("/frontend", StaticFiles(directory="frontend", html=True), name="frontend")
# Optional alias:
app.mount("/ui", StaticFiles(directory="frontend", html=True), name="ui")

# Redirect / -> /frontend/
@app.get("/")
def root():
    return RedirectResponse(url="/frontend/")

app.include_router(customers.router)
app.include_router(portal.router)
app.include_router(payments.router)
app.include_router(messages.router)
app.include_router(webhooks.router)
# NEW
app.include_router(config_routes.router)
app.include_router(sync_routes.router)