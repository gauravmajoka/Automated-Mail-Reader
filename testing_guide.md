# Testing Guide - Mailbox CRM Automation

This guide will walk you through deploying the system to your new AWS account (`ap-south-1`) and performing an end-to-end test.

## Phase 1: Deployment

1.  **Install Prerequisites** (if not already done):
    *   [AWS CLI](https://aws.amazon.com/cli/)
    *   [AWS SAM CLI](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html)
    *   Run `aws configure` and enter your AWS Access Key and Secret Key. Set region to `ap-south-1`.

2.  **Build & Deploy**:
    Open your terminal in the `mailbox-crm-python` folder and run:
    ```bash
    sam build
    sam deploy --guided
    ```
    *   **Stack Name**: `mailbox-crm-stack`
    *   **AWS Region**: `ap-south-1`
    *   **Confirm changes before deploy**: `Y`
    *   **Allow SAM CLI IAM role creation**: `Y`
    *   **Save arguments to configuration file**: `Y`

## Phase 2: Configuration

1.  **Go to AWS Console**:
    *   Open [AWS Lambda Console](https://ap-south-1.console.aws.amazon.com/lambda/home?region=ap-south-1).
    *   Find the function named `mailbox-crm-stack-MailboxReaderFunction-...`.

2.  **Set Environment Variables**:
    *   Click on the **Configuration** tab -> **Environment variables**.
    *   Click **Edit**.
    *   Add the following (using your real email details):
        *   `IMAP_HOST`: e.g., `imap.gmail.com` (for Gmail)
        *   `IMAP_USER`: `your-email@gmail.com`
        *   `IMAP_PASSWORD`: `your-app-password` (NOTE: For Gmail, use an [App Password](https://myaccount.google.com/apppasswords), not your login password).
        *   `CRM_API_KEY`: `placeholder` (Since you don't have it yet).
    *   Click **Save**.

## Phase 3: End-to-End Test

1.  **Send a Test Email**:
    *   From a **different** email address (e.g., a personal Yahoo/Outlook account, or use the `tools/generate_eml.py` to see what it looks like, but for real testing send a real email), send an email to the `IMAP_USER` account you configured.
    *   **Subject**: "Test Project Inquiry"
    *   **Body**: "Hello, I am interested in your services."

2.  **Trigger the System**:
    *   The system runs automatically every 5 minutes.
    *   To test immediately:
        *   Go to the Lambda function in AWS Console.
        *   Click the **Test** tab.
        *   Create a new event (name it `TestRun`, leave default JSON).
        *   Click **Test**.

3.  **Verify Results**:
    *   **Logs**: You should see "Execution result: succeeded".
    *   **DynamoDB**:
        *   Go to [DynamoDB Console](https://ap-south-1.console.aws.amazon.com/dynamodbv2/home?region=ap-south-1#tables).
        *   Open `ProcessedEmails` table -> **Explore items**.
        *   **Check the Status**:
            *   **SUCCESS**: If you sent the email from a **corporate/business domain** (e.g., `name@company.com`).
            *   **IGNORED**: If you sent the email from a **generic domain** (e.g., `gmail.com`, `yahoo.com`). The system is designed to filter these out, but it *will* create a row in DynamoDB to record that it saw it.

## Phase 4: Dashboard Test (Optional)

1.  **Get API URL**:
    *   (Note: The current setup uses a direct Lambda invocation or mock for the dashboard. For a full live dashboard, we would need to deploy an API Gateway. For now, you can test the `dashboard/index.html` locally with the mock data to see the UI).
    *   Open `dashboard/index.html` in your browser.
