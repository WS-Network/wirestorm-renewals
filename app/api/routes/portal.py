from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.db import get_db
from app.models import Customer, PortalAction, PortalConfig
from app.config import settings
from app.isp.client import (
    session_login,
    session_login_with,
    search_user_get_id,
    search_user_get_id_with,
    block as _block,
    unblock as _unblock,
    expire as _expire,
    block_with as _block_with,
    unblock_with as _unblock_with,
    expire_with as _expire_with,
    renew_with as _renew,
)

router = APIRouter(prefix="/portal", tags=["portal"])

def _active_conf(db: Session):
    return db.scalars(select(PortalConfig).where(PortalConfig.active == True)).first()

def _act(db: Session, username: str, action: str):
    conf = _active_conf(db)
    customer = db.get(Customer, username)
    stored_user_id = customer.user_id_numeric if customer and customer.user_id_numeric else None
    if conf:
        sess = session_login_with(conf.base_url, conf.username, conf.password)
        base = conf.base_url or ""
        uid = stored_user_id
        if uid is None:
            try:
                uid = search_user_get_id_with(sess, base, username)
            except RuntimeError as exc:
                raise HTTPException(502, f"Portal lookup failed: {exc}") from exc
    else:
        # fallback to env
        sess = session_login()
        base = settings.PORTAL_BASE or ""
        uid = stored_user_id
        if uid is None:
            try:
                uid = search_user_get_id(sess, username)
            except RuntimeError as exc:
                raise HTTPException(502, f"Portal lookup failed: {exc}") from exc
    if not uid:
        raise HTTPException(404, "userId not found")

    if action == "block":
        r = _block_with(sess, base, uid, username) if conf else _block(sess, uid, username)
    elif action == "unblock":
        r = _unblock_with(sess, base, uid, username) if conf else _unblock(sess, uid, username)
    elif action == "expire":
        r = _expire_with(sess, base, uid) if conf else _expire(sess, uid)
    elif action == "renew":
        r = _renew(sess, base, uid, username)
    else:
        raise HTTPException(400, "unknown action")

    ok = r.ok and ("success" in r.text.lower() or r.status_code == 200)

    db.add(PortalAction(username=username, action=action, user_id_numeric=uid,
                        result=("ok" if ok else f"error:{r.status_code}")))
    db.commit()
    return {"result": "ok" if ok else "error", "userId": uid}

@router.post("/block/{username}")
def api_block(username: str, db: Session = Depends(get_db)):
    return _act(db, username, "block")

@router.post("/unblock/{username}")
def api_unblock(username: str, db: Session = Depends(get_db)):
    return _act(db, username, "unblock")

@router.post("/expire/{username}")
def api_expire(username: str, db: Session = Depends(get_db)):
    return _act(db, username, "expire")

@router.post("/renew/{username}")
def api_renew(username: str, db: Session = Depends(get_db)):
    return _act(db, username, "renew")