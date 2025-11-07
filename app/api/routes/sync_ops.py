from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.db import get_db
from app.models import PortalConfig
from app.api.routes.config import _fetch_active_users
from app.isp.client import session_login_with

router = APIRouter(prefix="/sync", tags=["sync"])

@router.post("/active-users")
def sync_active(db: Session = Depends(get_db)):
    conf = db.scalars(select(PortalConfig).where(PortalConfig.active==True)).first()
    if not conf:
        raise HTTPException(400, "No portal config saved.")
    try:
        sess = session_login_with(conf.base_url, conf.username, conf.password)
    except Exception as e:
        # surface a 401 with the underlying message (which includes a small body snippet)
        raise HTTPException(401, f"Portal login failed: {e}")

    try:
        count = _fetch_active_users(sess, conf.base_url, db)
    except Exception as e:
        # downstream fetch problems (non-JSON, unexpected status, etc.)
        raise HTTPException(502, f"Fetching active users failed: {e}")

    return {"status":"ok", "active_users_synced": count}