# Acceptable Ernest Donkoh — Personal Website

A responsive Flask personal-brand website prepared for deployment on Render.

## Run locally

1. Install Python 3.11 or newer.
2. Create and activate a virtual environment.
3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Set environment variables (see below).
5. Run:

   ```bash
   python app.py
   ```

Visit `http://127.0.0.1:5000`.

## Contact form email setup

The email address is not displayed publicly. The form sends messages using Gmail SMTP.

In Render, open your web service → Environment and set:

- `MAIL_SERVER` = `smtp.gmail.com`
- `MAIL_PORT` = `465`
- `MAIL_USERNAME` = `donkohernest2003@gmail.com`
- `MAIL_PASSWORD` = a Google App Password (not your normal Gmail password)
- `CONTACT_RECIPIENT` = `donkohernest2003@gmail.com`
- `SECRET_KEY` = a long random secret (Render Blueprint can generate this automatically)

To create a Google App Password, first enable 2-Step Verification on the Google account, then create an App Password in Google Account security settings. Add it directly to Render's environment settings. Never put it in source code, GitHub, or this ZIP.

If the contact form reports a temporary delivery issue, check the Render service logs and confirm that Gmail SMTP access and the App Password are configured.

## Deploy to Render

1. Create a new GitHub repository, for example `acceptable-ernest-website`.
2. Extract this ZIP and upload the contents (the files inside the folder, not the enclosing folder) to the repository.
3. In Render, choose **New → Blueprint** and connect the repository. Render reads `render.yaml`.
4. When prompted for `MAIL_USERNAME` and `MAIL_PASSWORD`, enter them in Render's private environment settings.
5. Deploy. Render will provide a URL ending in `.onrender.com`.

The canonical URL in the page metadata currently uses `https://acceptableernestdonkoh.onrender.com/`. If Render assigns a different subdomain, update the canonical, Open Graph, JSON-LD, `robots.txt`, and `sitemap.xml` URLs before publishing.

## Before public launch

- Verify the final Render URL and update the canonical URLs if needed.
- Test the contact form from a separate email account.
- Confirm that all photographs are approved for public use. Obtain appropriate consent before publishing identifiable images of children.
- Add exact dates, programme outcomes, further certificates, and any confirmed leadership responsibilities when ready.
- Add a LinkedIn URL if you want it linked; none was supplied.
- This website describes software projects as concepts/prototypes where their completion or public release has not been confirmed.
- Search-engine and AI discovery can improve with consistent public information and structured metadata, but inclusion or ranking is not guaranteed.

## Privacy and operations

The site does not publish your email address in the page. Contact submissions are delivered to the configured recipient by email. No database or public message archive is created. Do not commit mail credentials or secrets to GitHub.
