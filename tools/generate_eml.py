import email
from email.message import EmailMessage
import os

def generate_eml(sender, subject, body, filename):
    msg = EmailMessage()
    msg.set_content(body)
    msg['Subject'] = subject
    msg['From'] = sender
    msg['To'] = 'receiver@example.com'
    msg['Message-ID'] = f"<{filename}@example.com>"

    with open(filename, 'wb') as f:
        f.write(msg.as_bytes())
    print(f"Generated {filename}")

if __name__ == "__main__":
    os.makedirs('sample_emails', exist_ok=True)
    generate_eml(
        "john.doe@corporate.com", 
        "Project Proposal", 
        "Hi, I would like to discuss the project.", 
        "sample_emails/corporate.eml"
    )
    generate_eml(
        "spammer@gmail.com", 
        "Free Offer", 
        "Click here!", 
        "sample_emails/generic.eml"
    )
