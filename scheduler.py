
import schedule
import subprocess
import sys
import time
import logging
from pathlib import Path


# Project directory
BASE_DIR = Path(__file__).resolve().parent

# Main Python file
MAIN_FILE = BASE_DIR / "main.py"


# Configure logging
logging.basicConfig(
    filename=BASE_DIR / "scheduler.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def run_main():

    try:
        logging.info("Starting main.py execution...")

        result = subprocess.run(
            [sys.executable, str(MAIN_FILE)],
            cwd=BASE_DIR,
            capture_output=True,
            text=True
        )

        if result.returncode == 0:
            logging.info("main.py executed successfully.")
            logging.info(result.stdout)
        else:
            logging.error("main.py execution failed.")
            logging.error(result.stderr)

    except Exception as e:
        logging.exception(f"Scheduler error: {e}")


# Schedule execution every day at 5:15 PM
schedule.every().day.at("17:36").do(run_main)


print("===================================")
print("       DAILY ETL SCHEDULER")
print("===================================")
print("Main.py scheduled at 08:15 PM")
print("Scheduler is running...")
print("Press CTRL + C to stop.")


while True:
    schedule.run_pending()
    time.sleep(30)
