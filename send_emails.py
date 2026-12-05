import os
import smtplib
import ssl
import time
import pandas as pd
from datetime import date, timedelta
from email.message import EmailMessage

EMAIL = os.environ["GMAIL_ADDRESS"]
PASSWORD = os.environ["GMAIL_APP_PASSWORD"]

CSV_FILE = "Recruiters.csv"
RESUME_FILE = "Mainframe_Resume.pdf"
DAILY_LIMIT = 10
DELAY_SECONDS = 30

df = pd.read_csv(
    CSV_FILE,
    dtype={"LastSentDate": "object", "NextEligibleDate": "object"},
)
for col in ("LastSentDate", "NextEligibleDate"):
    if col not in df.columns:
        df[col] = None
    df[col] = df[col].astype("object")

today = date.today()


def is_eligible(row):
    if str(row.get("Status", "Active")) != "Active":
        return False
    if pd.isna(row.get("Email")) or not str(row["Email"]).strip():
        return False
    next_date = row.get("NextEligibleDate")
    if pd.isna(next_date) or not str(next_date).strip():
        return True
    return date.fromisoformat(str(next_date).strip()) <= today


with open(RESUME_FILE, "rb") as f:
    resume_bytes = f.read()

sent = 0

with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context()) as smtp:
    smtp.login(EMAIL, PASSWORD)

    for index, row in df.iterrows():
        if sent >= DAILY_LIMIT:
            break
        if not is_eligible(row):
            continue

        msg = EmailMessage()
        msg["Subject"] = "Mainframe Developer - Resume Attached"
        msg["From"] = EMAIL
        msg["To"] = row["Email"]
        msg.set_content(f"""Hello {row['RecruiterName']},

I hope you are doing well.

I am a Mainframe Developer with experience in COBOL, JCL, CICS, DB2 and z/OS technologies.

Please find my resume attached for any relevant opportunities within {row['Company']}.

Thank you for your time.

Regards,
Akshay Shukla
""")
        msg.add_attachment(
            resume_bytes,
            maintype="application",
            subtype="pdf",
            filename=RESUME_FILE,
        )

        try:
            smtp.send_message(msg)
        except Exception as e:
            print(f"Failed for {row['Email']}: {e}")
            continue

        df.at[index, "LastSentDate"] = str(today)
        df.at[index, "NextEligibleDate"] = str(today + timedelta(days=30))
        df.to_csv(CSV_FILE, index=False)  # save after every send

        sent += 1
        print(f"Sent to {row['Email']} ({sent}/{DAILY_LIMIT})")
        time.sleep(DELAY_SECONDS)

print(f"Done. Sent {sent} emails.")
