import email
from email.header import decode_header
import logging
import re

logger = logging.getLogger()

GENERIC_DOMAINS = [
    'gmail.com', 'yahoo.com', 'hotmail.com', 'outlook.com', 'aol.com', 'icloud.com'
]

class EmailParser:
    @staticmethod
    def parse_email(raw_email_bytes):
        try:
            msg = email.message_from_bytes(raw_email_bytes)
            
            subject, encoding = decode_header(msg["Subject"])[0]
            if isinstance(subject, bytes):
                subject = subject.decode(encoding if encoding else "utf-8")
            
            sender = msg.get("From")
            # Extract email address from "Name <email@domain.com>" format
            email_match = re.search(r'<(.+?)>', sender)
            sender_email = email_match.group(1) if email_match else sender
            
            # Basic body extraction (text/plain preference)
            body = ""
            if msg.is_multipart():
                for part in msg.walk():
                    content_type = part.get_content_type()
                    content_disposition = str(part.get("Content-Disposition"))
                    
                    if "attachment" not in content_disposition:
                        if content_type == "text/plain":
                            body = part.get_payload(decode=True).decode()
                            break # Prefer plain text
                        elif content_type == "text/html" and not body:
                            body = part.get_payload(decode=True).decode()
            else:
                body = msg.get_payload(decode=True).decode()

            message_id = msg.get("Message-ID")

            return {
                "message_id": message_id,
                "sender": sender_email,
                "subject": subject,
                "body": body
            }
        except Exception as e:
            logger.error(f"Error parsing email: {e}")
            return None

    @staticmethod
    def is_corporate_email(sender_email):
        if not sender_email:
            return False
        domain = sender_email.split('@')[-1].lower()
        return domain not in GENERIC_DOMAINS
