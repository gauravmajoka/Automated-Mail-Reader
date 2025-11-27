import boto3
import os
import logging
from datetime import datetime

logger = logging.getLogger()

class DBUtils:
    def __init__(self):
        self.dynamodb = boto3.resource('dynamodb')
        self.processed_table_name = os.environ.get('PROCESSED_TABLE', 'ProcessedEmails')
        self.config_table_name = os.environ.get('CONFIG_TABLE', 'SystemConfig')
        self.processed_table = self.dynamodb.Table(self.processed_table_name)
        self.config_table = self.dynamodb.Table(self.config_table_name)

    def is_email_processed(self, message_id):
        try:
            response = self.processed_table.get_item(
                Key={'message_id': message_id}
            )
            return 'Item' in response
        except Exception as e:
            logger.error(f"Error checking DynamoDB: {e}")
            return False

    def mark_email_as_processed(self, message_id, sender_email, status="SUCCESS"):
        try:
            self.processed_table.put_item(
                Item={
                    'message_id': message_id,
                    'sender_email': sender_email,
                    'status': status,
                    'processed_at': datetime.utcnow().isoformat()
                }
            )
        except Exception as e:
            logger.error(f"Error updating DynamoDB: {e}")

    def is_system_active(self):
        try:
            response = self.config_table.get_item(
                Key={'config_key': 'system_status'}
            )
            if 'Item' in response:
                return response['Item'].get('value', 'ON') == 'ON'
            return True # Default to ON if config missing
        except Exception as e:
            logger.error(f"Error checking system status: {e}")
            return True
