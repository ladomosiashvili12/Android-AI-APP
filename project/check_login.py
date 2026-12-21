import asyncio
import re
import secrets
import smtplib
from email.message import EmailMessage
import ssl
from email_validator import validate_email, EmailNotValidError
from customer_db import check_login

import os
from dotenv import load_dotenv
load_dotenv()
SENDER = os.getenv("GMAIL_SENDER", "").strip()
APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD", "").replace(" ", "").strip()


# ---------- პაროლის შემოწმება ----------
# აბრუნებს True-ს, თუ პაროლი კარგია, სხვა შემთხვევაში შეცდომის ტექსტს
def check_password(password):
    if len(password) < 8:
        return ("პაროლი უნდა შეიცავდეს მინიმუმ 8 სიმბოლოს")

    if not re.search(r"[A-Z]", password):
        return ("პაროლი უნდა შეიცავდეს მინიმუმ ერთ დიდ ლათინურ ასოს")

    if not re.search(r"\d", password):
        return ("პაროლი უნდა შეიცავდეს მინიმუმ ერთ ციფრს")

    if not re.fullmatch(r"[A-Za-z\d]*", password):
        return ("პაროლი უნდა შეიცავდეს მხოლოდ ლათინურ ასოებსა და ციფრებს")

    return True


# ---------- მეილის შემოწმება ----------
# ამოწმებს ფორმატს და დომენს (არსებობს თუ არა ფოსტის სერვერი).
# აბრუნებს True-ს ან შეცდომის ტექსტს
def check_email(email):
    try:
        validate_email(email.strip(), check_deliverability=False)  # check_deliverability=True შეიძლება იყოს, მაგრამ ეს უფრო ნელა მუშაობს
        return True
    except EmailNotValidError:
        return "ელ-ფოსტა არასწორია"


# ---------- კოდის გენერაცია ----------
# აბრუნებს შემთხვევით 6-ნიშნა კოდს, მაგ. "482915"
def generate_code():
    return f"{secrets.randbelow(1_000_000):06d}"


# ---------- კოდის გაგზავნა მეილზე ----------
# აბრუნებს True-ს, თუ გაიგზავნა, და False-ს, თუ ვერ გაიგზავნა.
# subject და body არასავალდებულოა: რეგისტრაციისთვის იყენებს ნაგულისხმევ ტექსტს,
# ხოლო პაროლის აღდგენისთვის შეგვიძლია გადავცეთ საკუთარი სათაური და შინაარსი.
def send_code(to_email, code, subject="ვერიფიკაციის კოდი", body=None):
    sender = os.getenv("GMAIL_SENDER", SENDER).strip()
    app_password = os.getenv("GMAIL_APP_PASSWORD", APP_PASSWORD).replace(" ", "").strip()
    recipient = to_email.strip().lower()

    if not sender or not app_password:
        print("მეილის გაგზავნის შეცდომა: აკლია SENDER ან APP_PASSWORD")
        return False

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = recipient
    msg.set_content(body if body is not None else f"თქვენი ვერიფიკაციის კოდია: {code}")

    context = ssl.create_default_context()

    for mode in ("ssl", "starttls"):
        try:
            if mode == "ssl":
                with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=15, context=context) as server:
                    server.login(sender, app_password)
                    server.send_message(msg)
            else:
                with smtplib.SMTP("smtp.gmail.com", 587, timeout=15) as server:
                    server.ehlo()
                    server.starttls(context=context)
                    server.ehlo()
                    server.login(sender, app_password)
                    server.send_message(msg)
            return True
        except smtplib.SMTPAuthenticationError as e:
            print(f"ავტორიზაციის შეცდომა ({mode}): {e.smtp_code} {e.smtp_error}")
            return False
        except Exception as e:
            print(f"მეილის გაგზავნის შეცდომა ({mode}): {type(e).__name__}: {e}")

    return False


# ---------- კოდის ასინქრონული გაგზავნა ----------
# უშვებს send_code()-ს ცალკე ნაკადში, რომ Flet UI არ გაიყინოს.
# ასევე იღებს არასავალდებულო subject და body პარამეტრებს პაროლის აღდგენის მეილისთვის.
async def send_code_async(to_email, code, subject="ვერიფიკაციის კოდი", body=None):
    return await asyncio.to_thread(send_code, to_email, code, subject, body)

