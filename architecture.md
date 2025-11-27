# Architecture - Mailbox CRM Automation

## Overview
This system automates the process of reading emails from a mailbox, filtering them, and creating contacts in a CRM. It uses AWS Serverless services for scalability and low maintenance.

## Architecture Diagram

```mermaid
graph TD
    EmailServer[(Mailbox (IMAP))]
    Scheduler(EventBridge Scheduler)
    Lambda[AWS Lambda Function]
    DynamoDB[(DynamoDB Table)]
    CRM[CRM API]
    CloudWatch[CloudWatch Logs]
    Dashboard[Admin Dashboard]
    APIGateway[API Gateway]

    Scheduler -->|Trigger every 5 mins| Lambda
    Lambda -->|1. Connect & Fetch Unread| EmailServer
    Lambda -->|2. Check if processed| DynamoDB
    Lambda -->|3. Filter & Extract| Lambda
    Lambda -->|4. Check/Create Contact| CRM
    Lambda -->|5. Store Processed ID| DynamoDB
    Lambda -->|Logs| CloudWatch

    Dashboard -->|Get Stats / Toggle| APIGateway
    APIGateway --> Lambda
```

## Components

1.  **EventBridge Scheduler**: Triggers the Lambda function every 5 minutes.
2.  **AWS Lambda (Python)**:
    *   **IMAP Handler**: Connects to the email server using IMAP (SSL).
    *   **Parser**: Extracts sender email, subject, and body. Filters out generic domains (gmail.com, yahoo.com, etc.).
    *   **Logic**:
        *   Checks DynamoDB to ensure the email hasn't been processed (idempotency).
        *   Queries CRM API to check if contact exists.
        *   Creates contact in CRM if new.
        *   Updates DynamoDB with the processed email Message-ID.
3.  **Amazon DynamoDB**:
    *   Table: `ProcessedEmails`
    *   Key: `message_id`
    *   Attributes: `processed_at`, `status`, `sender_email`
    *   Table: `SystemConfig` (for Remote Switch)
    *   Key: `config_key` (e.g., "system_status")
    *   Value: "ON" / "OFF"
4.  **CRM API**: External system (API Key to be provided).
5.  **CloudWatch**: Stores logs for debugging and monitoring.
6.  **Dashboard**:
    *   Simple HTML/JS frontend.
    *   Displays: Leads Transferred, Success Rate, Failure Rate.
    *   Control: Remote Switch (ON/OFF).
    *   Backend: API Gateway + Lambda (or same Lambda with different event handler).

## Data Flow
1.  Scheduler triggers Lambda.
2.  Lambda checks `SystemConfig` in DynamoDB. If OFF, exit.
3.  Lambda connects to IMAP.
4.  Fetches unread emails.
5.  For each email:
    *   Check `ProcessedEmails` table. If found, skip.
    *   Parse email. If generic domain, skip (or log as ignored).
    *   Call CRM API to create contact.
    *   If successful, write to `ProcessedEmails` and increment stats.
    *   If failed, log error.

## Security
*   IMAP Credentials stored in AWS Secrets Manager or Environment Variables (encrypted).
*   CRM API Key stored in AWS Secrets Manager or Environment Variables.
*   IAM Roles with least privilege.
