from fastapi import APIRouter
from app.services.sender import send_today

router = APIRouter(prefix="/messages", tags=["messages"])

@router.post("/send-today")
def send_today_api():
    send_today()
    return {"status": "queued"}