import os
import smtplib
import ssl
import time
from email.message import EmailMessage
from flask import Flask, render_template, request, flash, redirect, url_for
from flask_wtf.csrf import CSRFProtect

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "replace-this-secret-before-deployment")
app.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024
CSRFProtect(app)

SOCIALS = {
    "facebook": "https://www.facebook.com/ernest.donkoh.12",
    "instagram": "https://www.instagram.com/acceptable_ernest",
    "tiktok": "https://www.tiktok.com/@acceptkeyz",
    "youtube": "https://www.youtube.com/@acceptable_ernest",
    "github": "https://github.com/Accept-ernestdon",
}

def send_contact_email(name, email, subject, message):
    host = os.environ.get("MAIL_SERVER", "smtp.gmail.com")
    port = int(os.environ.get("MAIL_PORT", "465"))
    username = os.environ.get("MAIL_USERNAME")
    password = os.environ.get("MAIL_PASSWORD")
    recipient = os.environ.get("CONTACT_RECIPIENT", "donkohernest2003@gmail.com")
    if not username or not password:
        raise RuntimeError("Email delivery has not been configured.")
    msg = EmailMessage()
    msg["Subject"] = f"Website enquiry: {subject}"
    msg["From"] = username
    msg["To"] = recipient
    msg["Reply-To"] = email
    msg.set_content(
        f"New message from the personal website contact form\n\n"
        f"Name: {name}\nEmail: {email}\nSubject: {subject}\n\n{message}\n"
    )
    context = ssl.create_default_context()
    if port == 465:
        with smtplib.SMTP_SSL(host, port, context=context, timeout=20) as server:
            server.login(username, password)
            server.send_message(msg)
    else:
        with smtplib.SMTP(host, port, timeout=20) as server:
            server.starttls(context=context)
            server.login(username, password)
            server.send_message(msg)

@app.context_processor
def inject_globals():
    return {"socials": SOCIALS, "current_year": time.gmtime().tm_year}

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/contact", methods=["POST"])
def contact():
    # Honeypot field: real visitors should leave this blank.
    if request.form.get("website", "").strip():
        flash("Thank you. Your message has been submitted.", "success")
        return redirect(url_for("home") + "#contact")

    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    subject = request.form.get("subject", "").strip()
    message = request.form.get("message", "").strip()

    if not all([name, email, subject, message]):
        flash("Please complete all fields before submitting.", "error")
        return redirect(url_for("home") + "#contact")
    if len(name) > 100 or len(email) > 254 or len(subject) > 150 or len(message) > 5000:
        flash("One or more fields exceed the allowed length.", "error")
        return redirect(url_for("home") + "#contact")
    if "@" not in email or "." not in email.rsplit("@", 1)[-1]:
        flash("Please enter a valid email address so a reply can be sent.", "error")
        return redirect(url_for("home") + "#contact")

    try:
        send_contact_email(name, email, subject, message)
        flash("Your message has been sent successfully. Thank you for reaching out.", "success")
    except Exception:
        app.logger.exception("Contact form email delivery failed")
        flash("The contact form is temporarily unable to deliver messages. Please try again later.", "error")
    return redirect(url_for("home") + "#contact")

@app.route("/health")
def health():
    return {"status": "ok"}, 200

@app.errorhandler(413)
def too_large(_error):
    flash("Your submission is too large. Please keep it under 1 MB.", "error")
    return redirect(url_for("home") + "#contact")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
