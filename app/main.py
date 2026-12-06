from app.assistant import handle_request
from app.audit_logger import AuditLogger
from app.human_review import ReviewQueue

if __name__ == "__main__":
    logger, queue = AuditLogger("logs/audit.log"), ReviewQueue()
    print("Support assistant (empty line to exit)")
    while True:
        msg = input("> ").strip()
        if not msg:
            break
        result = handle_request(msg, logger, queue)
        print(f"[{result['status']}] {result['response']}")
