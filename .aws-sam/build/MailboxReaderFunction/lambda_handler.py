import os
import logging
import json
import boto3
from email_reader.imap_client import IMAPClient
from email_reader.parser import EmailParser
from utils.db_utils import DBUtils
from crm.crm_client import CRMClient

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Environment Variables
IMAP_HOST = os.environ.get('IMAP_HOST')
IMAP_USER = os.environ.get('IMAP_USER')
IMAP_PASSWORD = os.environ.get('IMAP_PASSWORD')
CRM_API_KEY = os.environ.get('CRM_API_KEY')
CRM_API_URL = os.environ.get('CRM_API_URL', 'https://api.crm.com/v1')

import json
import boto3
from boto3.dynamodb.conditions import Key

# ... imports ...

def lambda_handler(event, context):
    logger.info(f"Received event: {json.dumps(event)}")
    
    # Check if this is an API Gateway request
    if 'httpMethod' in event:
        return handle_api_request(event)
    
    # Otherwise, assume it's the Scheduled Event
    return handle_scheduled_event()

def handle_api_request(event):
    path = event.get('path')
    method = event.get('httpMethod')
    db = DBUtils()
    
    headers = {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Headers": "Content-Type",
        "Access-Control-Allow-Methods": "OPTIONS,POST,GET"
    }

    if method == 'OPTIONS':
        return {"statusCode": 200, "headers": headers, "body": ""}

    if path == '/stats' and method == 'GET':
        # Calculate stats from DynamoDB
        # Note: Scan is expensive in production, but fine for this scale
        try:
            table = db.processed_table
            response = table.scan()
            items = response.get('Items', [])
            
            total = len(items)
            success = len([i for i in items if i.get('status') == 'SUCCESS'])
            ignored = len([i for i in items if i.get('status') == 'IGNORED'])
            failed = total - success - ignored # Assuming others are failures
            
            # Leads Transferred = Success
            # Success Rate = Success / (Total - Ignored) * 100 (excluding ignored from rate?)
            # Let's keep it simple: Success / Total * 100
            
            success_rate = (success / total * 100) if total > 0 else 0
            failure_rate = (failed / total * 100) if total > 0 else 0
            
            stats = {
                "leads_transferred": success,
                "success_rate": round(success_rate, 1),
                "failure_rate": round(failure_rate, 1),
                "system_status": db.is_system_active()
            }
            return {"statusCode": 200, "headers": headers, "body": json.dumps(stats)}
        except Exception as e:
            logger.error(f"Error fetching stats: {e}")
            return {"statusCode": 500, "headers": headers, "body": json.dumps({"error": str(e)})}

    if path == '/config' and method == 'POST':
        try:
            body = json.loads(event.get('body', '{}'))
            status = body.get('status') # 'ON' or 'OFF'
            if status in ['ON', 'OFF']:
                db.config_table.put_item(Item={'config_key': 'system_status', 'value': status})
                return {"statusCode": 200, "headers": headers, "body": json.dumps({"message": "Updated"})}
            else:
                return {"statusCode": 400, "headers": headers, "body": json.dumps({"error": "Invalid status"})}
        except Exception as e:
            logger.error(f"Error updating config: {e}")
            return {"statusCode": 500, "headers": headers, "body": json.dumps({"error": str(e)})}

    return {"statusCode": 404, "headers": headers, "body": "Not Found"}

def handle_scheduled_event():
    logger.info("Starting Mailbox CRM Automation")
    
    db = DBUtils()
    
    # 1. Check System Status
    if not db.is_system_active():
        logger.info("System is switched OFF. Exiting.")
        return {"statusCode": 200, "body": "System is OFF"}

    # 2. Initialize Clients
    try:
        imap_client = IMAPClient(IMAP_HOST, IMAP_USER, IMAP_PASSWORD)
        crm_client = CRMClient(CRM_API_KEY, CRM_API_URL)
    except Exception as e:
        logger.error(f"Initialization failed: {e}")
        return {"statusCode": 500, "body": "Initialization failed"}

    # 3. Fetch Emails
    try:
        raw_emails = imap_client.fetch_unread_emails()
        logger.info(f"Fetched {len(raw_emails)} emails")
    except Exception as e:
        logger.error(f"Failed to fetch emails: {e}")
        return {"statusCode": 500, "body": "Failed to fetch emails"}
    finally:
        imap_client.close()

    processed_count = 0
    
    # 4. Process Emails
    for msg_id, raw_data in raw_emails:
        try:
            # Parse
            email_data = EmailParser.parse_email(raw_data)
            if not email_data:
                continue

            message_id = email_data['message_id']
            sender = email_data['sender']

            # Check Idempotency
            if db.is_email_processed(message_id):
                logger.info(f"Email {message_id} already processed. Skipping.")
                continue

            # Filter Corporate Emails
            if not EmailParser.is_corporate_email(sender):
                logger.info(f"Ignored generic email from: {sender}")
                db.mark_email_as_processed(message_id, sender, status="IGNORED")
                continue

            # Create CRM Contact
            success = crm_client.create_contact(
                email=sender,
                name=sender.split('@')[0], # Simple name extraction
                description=f"Subject: {email_data['subject']}\n\n{email_data['body'][:200]}..."
            )

            if success:
                db.mark_email_as_processed(message_id, sender, status="SUCCESS")
                processed_count += 1
            else:
                logger.error(f"Failed to create CRM contact for {sender}")
                # Optional: Don't mark as processed to retry later, or mark as FAILED
                # db.mark_email_as_processed(message_id, sender, status="FAILED")

        except Exception as e:
            logger.error(f"Error processing email {msg_id}: {e}")

    return {
        "statusCode": 200,
        "body": f"Processed {processed_count} emails"
    }
