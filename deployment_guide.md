# Deployment Guide - Mailbox CRM Automation

## Prerequisites
*   AWS Account
*   AWS CLI installed and configured
*   AWS SAM CLI installed
*   Python 3.9+ installed
*   IMAP Credentials (Host, Port, Username, Password)
*   CRM API Key

## Deployment Steps

### 1. Clone the Repository
```bash
git clone <repository-url>
cd mailbox-crm-python
```

### 2. Configure Credentials
Store your sensitive credentials in AWS Secrets Manager or System Manager Parameter Store.
For this guide, we will assume you are passing them as environment variables during deployment (NOT RECOMMENDED FOR PRODUCTION) or configuring them in the Lambda console after deployment.

### 3. Build the Application
```bash
sam build
```

### 4. Deploy to AWS
```bash
sam deploy --guided
```
Follow the prompts:
*   **Stack Name**: `mailbox-crm-stack`
*   **AWS Region**: `ap-south-1` (South Asia / Mumbai)
*   **Parameter Overrides**: Enter your IMAP details if prompted (or configure later).

### 5. Post-Deployment Configuration
1.  Go to the AWS Console -> Lambda.
2.  Find the `MailboxReaderFunction`.
3.  Update Environment Variables:
    *   `IMAP_HOST`: `imap.example.com`
    *   `IMAP_USER`: `your-email@example.com`
    *   `IMAP_PASSWORD`: `your-password` (Consider using Secrets Manager)
    *   `CRM_API_KEY`: `your-api-key`

### 6. Verify Deployment
*   Check EventBridge Scheduler to ensure the trigger is active.
*   Check DynamoDB tables (`ProcessedEmails`, `SystemConfig`) are created.
*   Send a test email to the mailbox.
*   Check CloudWatch Logs for the Lambda function.

## Dashboard Deployment
1.  Navigate to `dashboard/`.
2.  Open `index.html` locally or host it on S3/Amplify.
3.  Update `app.js` with the API Gateway URL (Output from `sam deploy`).


### 7. Deploy Dashboard to a Company Sub‑domain
1. **Create an S3 bucket** (globally unique name) and enable static‑website hosting.
2. **Upload** the `dashboard/` folder (`index.html`, `app.js`, assets) to the bucket.
3. **Request an ACM certificate** for `dashboard.yourcompany.com` (region us‑east‑1) and validate it via DNS.
4. **Create a CloudFront distribution**:
   - Origin = the S3 bucket.
   - Viewer Protocol Policy = Redirect HTTP → HTTPS.
   - Add the custom domain (`dashboard.yourcompany.com`) and attach the ACM cert.
   - Set the Default Root Object to `index.html`.
5. **Add a DNS record** (Route 53 or your DNS provider) that points `dashboard.yourcompany.com` to the CloudFront distribution (Alias A record).
6. **Update `app.js`** (if needed) with the API Gateway URL – CORS is already enabled, so the dashboard works from any domain.
7. **Verify** by opening `https://dashboard.yourcompany.com` – the UI should load and interact with the live API.

*Optional*: Enable an AWS WAF web ACL on the CloudFront distribution for extra security.
