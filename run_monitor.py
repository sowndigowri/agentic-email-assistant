from apscheduler.schedulers.blocking import (
    BlockingScheduler
)

from config import Config
from services.monitor_service import (
    monitor_inbox
)


def main():
    print("Agentic Email Monitor started.")
    print(
        "Checking every",
        Config.CHECK_INTERVAL_SECONDS,
        "seconds."
    )
    print("Press Ctrl+C to stop.")

    scheduler = BlockingScheduler()

    scheduler.add_job(
        monitor_inbox,
        trigger="interval",
        seconds=Config.CHECK_INTERVAL_SECONDS,
        id="gmail_monitor",
        replace_existing=True,
        max_instances=1,
        coalesce=True
    )

    monitor_inbox()

    try:
        scheduler.start()

    except (KeyboardInterrupt, SystemExit):
        print("Email monitor stopped.")


if __name__ == "__main__":
    main()