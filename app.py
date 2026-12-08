
import json
import os
import time
import urllib.error
import urllib.request

from flask import Flask, render_template, request, flash, redirect, url_for
from flask_wtf.csrf import CSRFProtect


app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY",
    "replace-this-secret-before-deployment"
)
app.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024
CSRFProtect(app)


SOCIALS = {
    "facebook": "https://www.facebook.com/ernest.donkoh.12",
    "instagram": "https://www.instagram.com/acceptable_ernest",
    "tiktok": "https://www.tiktok.com/@acceptkeyz",
    "youtube": "https://www.youtube.com/@acceptable_ernest",
    "github": "https://github.com/Accept-ernestdon",
}


# IndexNow verification key
INDEXNOW_KEY = "8cb46a1371ef47b595f2a2969e7019b8"


def send_contact_email(name, email, subject, message):
    """
    Send a website enquiry through the Resend email API.
    """
    api_key = os.environ.get("RESEND_API_KEY")
    recipient = os.environ.get(
        "CONTACT_RECIPIENT",
        "donkohernest2003@gmail.com"
    )
    sender = os.environ.get(
        "RESEND_FROM_EMAIL",
        "onboarding@resend.dev"
    )

    if not api_key:
        raise RuntimeError("Resend API key has not been configured.")

    payload = {
        "from": sender,
        "to": [recipient],
        "reply_to": email,
        "subject": f"Website enquiry: {subject}",
        "text": (
            "New message from the personal website contact form\n\n"
            f"Name: {name}\n"
            f"Email: {email}\n"
            f"Subject: {subject}\n\n"
            f"{message}\n"
        ),
    }

    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        "https://api.resend.com/emails",
        data=data,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "Acceptable-Ernest-Website/1.0",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=20) as response:
            response_body = response.read().decode("utf-8")
            result = json.loads(response_body) if response_body else {}

            app.logger.info(
                "Contact email accepted by Resend. Email ID: %s",
                result.get("id", "not returned")
            )
            return result

    except urllib.error.HTTPError as error:
        error_body = error.read().decode("utf-8", errors="replace")

        app.logger.error(
            "Resend API returned HTTP %s: %s",
            error.code,
            error_body[:1000]
        )

        raise RuntimeError(
            f"Resend rejected the email request (HTTP {error.code})."
        ) from None

    except urllib.error.URLError as error:
        app.logger.error(
            "Could not reach the Resend API: %s",
            error.reason
        )
        raise RuntimeError(
            "Could not connect to the email delivery service."
        ) from None


@app.context_processor
def inject_globals():
    return {
        "socials": SOCIALS,
        "current_year": time.gmtime().tm_year
    }


@app.route("/robots.txt", methods=["GET"])
def robots():
    robots_txt = """User-agent: *
Allow: /

Sitemap: https://acceptable-ernest-digital-profile.onrender.com/sitemap.xml
"""
    return robots_txt, 200, {
        "Content-Type": "text/plain; charset=utf-8"
    }


# IndexNow key verification at the website root
@app.route(f"/{INDEXNOW_KEY}.txt", methods=["GET"])
def indexnow_verification():
    return INDEXNOW_KEY, 200, {
        "Content-Type": "text/plain; charset=utf-8"
    }


@app.route("/sitemap.xml", methods=["GET"])
def sitemap():
    sitemap_xml = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
    <url>
        <loc>https://acceptable-ernest-digital-profile.onrender.com/</loc>
        <changefreq>monthly</changefreq>
        <priority>1.0</priority>
    </url>
</urlset>"""

    return sitemap_xml, 200, {
        "Content-Type": "application/xml; charset=utf-8"
    }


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
        flash(
            "Please complete all fields before submitting.",
            "error"
        )
        return redirect(url_for("home") + "#contact")

    if (
        len(name) > 100
        or len(email) > 254
        or len(subject) > 150
        or len(message) > 5000
    ):
        flash(
            "One or more fields exceed the allowed length.",
            "error"
        )
        return redirect(url_for("home") + "#contact")

    if "@" not in email or "." not in email.rsplit("@", 1)[-1]:
        flash(
            "Please enter a valid email address so a reply can be sent.",
            "error"
        )
        return redirect(url_for("home") + "#contact")

    try:
        send_contact_email(name, email, subject, message)

        flash(
            "Your message has been sent successfully. Thank you for reaching out.",
            "success"
        )

    except Exception:
        app.logger.exception("Contact form email delivery failed")

        flash(
            "The contact form is temporarily unable to deliver messages. "
            "Please try again later.",
            "error"
        )

    return redirect(url_for("home") + "#contact")


@app.route("/health")
def health():
    return {"status": "ok"}, 200


@app.errorhandler(413)
def too_large(_error):
    flash(
        "Your submission is too large. Please keep it under 1 MB.",
        "error"
    )
    return redirect(url_for("home") + "#contact")


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )
