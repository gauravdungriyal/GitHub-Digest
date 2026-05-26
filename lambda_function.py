import json
import logging
from main import execute_digest_workflow

# Configure Lambda logger
logger = logging.getLogger()
logger.setLevel(logging.INFO)

def lambda_handler(event, context):
    logger.info("GitHub Daily Digest: Starting automated execution...")
    try:
        # Trigger the core daily digest workflow
        execute_digest_workflow()
        logger.info("GitHub Daily Digest: Dispatched successfully!")
        
        return {
            'statusCode': 200,
            'body': json.dumps('Daily Digest Sent Successfully!')
        }
    except Exception as e:
        logger.error(f"GitHub Daily Digest: Execution failed with error: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps(f'Execution Failed: {str(e)}')
        }
