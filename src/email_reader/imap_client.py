import imaplib
import email
import os
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)

class IMAPClient:
    def __init__(self, host, user, password):
        self.host = host
        self.user = user
        self.password = password
        self.connection = None

    def connect(self):
        try:
            logger.info(f"Connecting to IMAP server: {self.host}")
            self.connection = imaplib.IMAP4_SSL(self.host)
            self.connection.login(self.user, self.password)
            logger.info("IMAP connection successful")
        except Exception as e:
            logger.error(f"Failed to connect to IMAP: {e}")
            raise

    def fetch_unread_emails(self):
        if not self.connection:
            self.connect()
        
        try:
            self.connection.select('inbox')
            # Search for all unread emails
            status, messages = self.connection.search(None, 'UNSEEN')
            
            if status != 'OK':
                logger.error("Failed to search emails")
                return []

            email_ids = messages[0].split()
            logger.info(f"Found {len(email_ids)} unread emails")
            
            # Limit to processing the latest 10 emails to avoid timeouts
            batch_limit = 10
            if len(email_ids) > batch_limit:
                logger.info(f"Limiting processing to the latest {batch_limit} emails")
                email_ids = email_ids[-batch_limit:]

            emails = []
            for e_id in email_ids:
                # Fetch the email body (RFC822)
                res, msg_data = self.connection.fetch(e_id, '(RFC822)')
                if res == 'OK':
                    emails.append((e_id, msg_data[0][1]))
                    # Mark the email as Seen so it won't be fetched again
                    try:
                        self.connection.store(e_id, '+FLAGS', '\\Seen')
                    except Exception as flag_err:
                        logger.error(f"Failed to set Seen flag for email {e_id}: {flag_err}")            
            return emails
        except Exception as e:
            logger.error(f"Error fetching emails: {e}")
            return []

    def close(self):
        if self.connection:
            try:
                self.connection.close()
                self.connection.logout()
            except:
                pass
