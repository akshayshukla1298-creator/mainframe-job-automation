import os
import smtplib
import ssl
import pandas as pd
from datetime import date, timedelta
from email.message import EmailMessage

EMAIL = os.environ["GMAIL_ADDRESS"]
PASSWORD = os.environ["GMAIL_APP_PASSWORD"]

df = pd.read_csv("Recruiters.csv")

today = date.today()

for index, row in df.iterrows():

    status = str(row.get("Status", "Active"))

    if status != "Active":
        continue

    msg = EmailMessage()

    msg["Subject"] = "Mainframe Developer - Resume Attached"
    msg["From"] = EMAIL
    msg["To"] = row["Email"]

    msg.set_content(f"""
Hello {row['RecruiterName']},

I hope you are doing well.

I am a Mainframe Developer with experience in COBOL, JCL, CICS, DB2 and z/OS technologies.

Please find my resume attached for any relevant opportunities within {row['Company']}.

Thank you for your time.

Regards,
Akshay Shukla
""")

    with open("Mainframe_Resume.pdf", "rb") as f:
        msg.add_attachment(
            f.read(),
            maintype="application",
            subtype="pdf",
            filename="Mainframe_Resume.pdf"
        )

with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context()) as smtp:
    smtp.login(EMAIL, PASSWORD)
    smtp.send_message(msg)

    df.at[index, "LastSentDate"] = str(today)
    df.at[index, "NextEligibleDate"] = str(today + timedelta(days=30))

df.to_csv("Recruiters.csv", index=False)
