import smtplib, os, ssl, time
from email.message import EmailMessage
from dotenv import load_dotenv
load_dotenv()

SMTP_HOST = os.getenv('SMTP_HOST')
SMTP_PORT = int(os.getenv('SMTP_PORT', 587))
SMTP_USER = os.getenv('SMTP_USER')
SMTP_PASS = os.getenv('SMTP_PASS')
SMTP_USE_SSL = os.getenv('SMTP_USE_SSL', 'false').lower() in ['1','true','yes']
SMTP_STARTTLS = os.getenv('SMTP_STARTTLS', 'true').lower() in ['1','true','yes']
SMTP_FROM = os.getenv('SMTP_FROM')  # optional, defaults to SMTP_USER

def _build_message(to_email: str, otp: str) -> EmailMessage:
    msg = EmailMessage()
    msg['Subject'] = 'Career ChatBot OTP'
    msg['From'] = SMTP_FROM or SMTP_USER
    msg['To'] = to_email
    msg.set_content(f'Your OTP is: {otp}\n\nIt expires in 10 minutes.')
    return msg

def send_otp_email(to_email: str, otp: str):
    # Allow unauthenticated SMTP if host/port provided but user/pass absent (e.g., MailDev)
    if not SMTP_HOST:
        print('[EMAIL] SMTP not configured — printing OTP for testing:', otp)
        return

    msg = _build_message(to_email, otp)

    attempts = 3
    for attempt in range(1, attempts + 1):
        try:
            if SMTP_USE_SSL:
                context = ssl.create_default_context()
                with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, context=context) as smtp:
                    if SMTP_USER and SMTP_PASS:
                        smtp.login(SMTP_USER, SMTP_PASS)
                    smtp.send_message(msg)
            else:
                with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=20) as smtp:
                    if SMTP_STARTTLS:
                        context = ssl.create_default_context()
                        smtp.starttls(context=context)
                    if SMTP_USER and SMTP_PASS:
                        smtp.login(SMTP_USER, SMTP_PASS)
                    smtp.send_message(msg)
            print(f"[EMAIL] OTP mail sent to {to_email}")
            return
        except Exception as e:
            print(f"[EMAIL] Attempt {attempt}/{attempts} failed: {e}")
            if attempt < attempts:
                time.sleep(1.5)
            else:
                # Final failure: log helpful guidance instead of raising to avoid crashing background tasks
                error_text = str(e)
                if '535' in error_text and 'gsmtp' in error_text:
                    print('[EMAIL] Gmail authentication failed. Use an App Password (2FA required) or correct SMTP settings:')
                    print('        SMTP_HOST=smtp.gmail.com, SMTP_PORT=587, SMTP_STARTTLS=true, SMTP_USE_SSL=false')
                print('[EMAIL] Giving up on sending this email. No exception raised to keep request flow stable.')
                return
