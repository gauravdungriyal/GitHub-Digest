import os
import sys
import argparse
from datetime import datetime, timezone
from dotenv import load_dotenv

from src.database import init_db, has_sent_today, save_digest
from src.github_client import GitHubClient
from src.digest_builder import DigestBuilder
from src.email_sender import EmailSender
from src.scheduler import start_scheduler, logger

# Load environment variables from .env
load_dotenv()

def get_env_variable(name: str, required: bool = True) -> str:
    """Helper to safely fetch environment variables."""
    value = os.getenv(name)
    if required and not value:
        print(f"Error: Environment variable '{name}' is not set in .env")
        sys.exit(1)
    return value or ""

def execute_digest_workflow() -> None:
    """Core workflow that fetches, aggregates, checks database, sends email, and logs."""
    username = get_env_variable("GITHUB_USERNAME")
    token = os.getenv("GITHUB_TOKEN") # Optional

    # AWS SES settings
    aws_region = os.getenv("AWS_REGION", "us-east-1")
    email_from = get_env_variable("EMAIL_FROM")
    email_to = get_env_variable("EMAIL_TO")

    # Current run date identifier
    today_str = datetime.now().strftime("%Y-%m-%d")
    
    logger.info(f"--- Starting Digest Run for user '{username}' on {today_str} ---")
    
    # 1. Initialize SQLite Database Schema
    init_db()
    
    # 2. Check for Duplicate Send
    if has_sent_today(username, today_str):
        logger.info(f"Duplicate Send Prevention: A digest has already been sent to '{username}' for date {today_str}. Skipping.")
        return

    # 3. Connect to GitHub and fetch public activities
    logger.info(f"Fetching public events for '{username}'...")
    try:
        gh_client = GitHubClient(token=token)
        events = gh_client.fetch_user_events(username)
    except ValueError as ve:
        logger.error(f"GitHub client configuration error: {str(ve)}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Failed to fetch user events: {str(e)}")
        return

    # 4. Process and aggregate raw activity into a structural digest payload
    logger.info("Processing activities into an aggregated daily digest...")
    builder = DigestBuilder()
    digest = builder.build_digest(username, events)

    # 5. Format and dispatch the HTML email digest
    logger.info(f"Compiling HTML and dispatching email summary to '{email_to}'...")
    try:
        sender = EmailSender(
            email_from=email_from,
            aws_region=aws_region
        )
        sender.send_email(email_to, digest)
        logger.info("Email summary dispatched successfully!")
    except Exception as e:
        logger.error(f"Failed to compile or deliver email: {str(e)}")
        return

    # 6. Save execution record to SQLite to prevent duplicates
    logger.info("Recording execution payload and completion time to database...")
    try:
        save_digest(username, today_str, digest)
        logger.info("Database record stored successfully. Run complete!")
    except Exception as e:
        logger.error(f"Failed to save record to database: {str(e)}")

def main() -> None:
    parser = argparse.ArgumentParser(
        description="GitHub Activity Digest Bot - Daily Email Automation Tool",
        formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument(
        "command",
        choices=["run", "schedule"],
        help="Command to execute:\n"
             "  run      - Fetches activity and sends the daily email now.\n"
             "  schedule - Launches the background daily scheduler (runs at 8:00 AM)."
    )
    
    args = parser.parse_args()
    
    if args.command == "run":
        execute_digest_workflow()
    elif args.command == "schedule":
        # Launch scheduler with our core workflow function
        start_scheduler(execute_digest_workflow, run_time="08:00")

if __name__ == "__main__":
    main()
