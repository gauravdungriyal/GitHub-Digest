import schedule
import time
import logging
from typing import Callable

# Configure logging for scheduler activities
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("Scheduler")

def start_scheduler(job_callback: Callable[[], None], run_time: str = "08:00") -> None:
    """
    Starts a blocking scheduler loop that executes the job_callback daily at the specified time.
    
    Args:
        job_callback: The function to run daily.
        run_time: Daily run time in "HH:MM" format (default "08:00").
    """
    logger.info(f"Initializing schedule... Job registered to run daily at {run_time}.")
    
    # Schedule the daily job
    schedule.every().day.at(run_time).do(job_callback)
    
    logger.info("Scheduler started successfully. Press Ctrl+C to terminate.")
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(10) # check every 10 seconds to conserve CPU
    except KeyboardInterrupt:
        logger.info("Scheduler execution stopped by user command.")
    except Exception as e:
        logger.error(f"Scheduler encountered an unexpected crash: {str(e)}")
        raise e
