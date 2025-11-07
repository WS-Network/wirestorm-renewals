from app.services.sync import run_sync
from app.services.scheduler import schedule_messages
from app.services.sender import send_today

if __name__ == "__main__":
    run_sync()
    schedule_messages()
    send_today()
    print("Daily run completed.")