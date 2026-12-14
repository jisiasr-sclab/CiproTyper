"""Optional transactional email notifications via Brevo's HTTP API.

Fails soft by design:
- Disabled automatically when BREVO_API_KEY is empty.
- Runs in a background daemon thread so email delivery never slows down or breaks submissions or curation.
- Uses only Python's standard library (no extra pip dependencies).
"""
import html
import json
import logging
import threading
import urllib.error
import urllib.request

from .config import BREVO_API_KEY, BREVO_SENDER_EMAIL, BREVO_SENDER_NAME, SITE_URL, SPECIES, VERSION

log = logging.getLogger("ciprotyper.mailer")

BREVO_URL = "https://api.brevo.com/v3/smtp/email"
CONTACT_EMAIL = "jisiasr.sclab@gmail.com"
TIMEOUT_S = 12


def enabled() -> bool:
    return bool(BREVO_API_KEY and BREVO_SENDER_EMAIL)


def _send_sync(to_email: str, to_name: str, subject: str, html_body: str, text_body: str) -> bool:
    if not enabled() or not to_email:
        return False
    payload = {
        "sender": {"name": BREVO_SENDER_NAME or "CiproTyper", "email": BREVO_SENDER_EMAIL},
        "to": [{"email": to_email.strip(), "name": (to_name or "Submitter").strip()}],
        "subject": subject,
        "htmlContent": html_body,
        "textContent": text_body,
    }
    req = urllib.request.Request(
        BREVO_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "api-key": BREVO_API_KEY,
            "content-type": "application/json",
            "accept": "application/json",
            "User-Agent": f"CiproTyper/{VERSION}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_S) as resp:
            if 200 <= resp.status < 300:
                return True
            log.warning("Brevo returned HTTP %s for %s", resp.status, subject)
            return False
    except urllib.error.HTTPError as e:
        try:
            detail = e.read().decode("utf-8", errors="replace")[:200]
        except Exception:
            detail = ""
        log.warning("Brevo HTTP %s for %s: %s", e.code, subject, detail)
        return False
    except Exception as e:
        log.warning("Brevo email error (%s) for %s: %s", type(e).__name__, subject, e)
        return False


def _send_async(to_email: str, to_name: str, subject: str, html_body: str, text_body: str) -> None:
    if not enabled() or not to_email:
        return
    t = threading.Thread(
        target=_send_sync,
        args=(to_email, to_name, subject, html_body, text_body),
        daemon=True,
    )
    t.start()


def _track_url(job_id: str) -> str:
    return f"{SITE_URL}/#/submit?id={job_id}"


def _species_name(sp_key: str | None) -> str:
    if not sp_key:
        return "-"
    return SPECIES.get(sp_key, sp_key)


def _wrap_html(greeting: str, paragraphs: list[str], rows: list[tuple[str, str]],
               cta_label: str, cta_url: str, extra_link: tuple[str, str] | None = None) -> str:
    p_html = "".join(f"<p style='margin:0 0 12px;line-height:1.55'>{p}</p>" for p in paragraphs)
    tr_html = "".join(
        f"<tr><td style='padding:6px 12px 6px 0;color:#555;font-weight:600;white-space:nowrap'>{html.escape(k)}</td>"
        f"<td style='padding:6px 0;color:#111;font-family:monospace,sans-serif'>{html.escape(v)}</td></tr>"
        for k, v in rows if v
    )
    extra_html = ""
    if extra_link:
        extra_html = (
            f" &nbsp;&nbsp;<a href='{html.escape(extra_link[1], quote=True)}' "
            f"style='color:#1f5fa8;text-decoration:underline;font-size:14px'>{html.escape(extra_link[0])}</a>"
        )
    return (
        "<!doctype html><html><body style='margin:0;padding:24px;background:#f5f7fa;"
        "font-family:-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,Arial,sans-serif;color:#1a1a1a;font-size:15px'>"
        "<div style='max-width:580px;margin:0 auto;background:#ffffff;border:1px solid #e2e8f0;border-radius:8px;padding:28px'>"
        "<div style='font-size:18px;font-weight:700;color:#133b6e;margin-bottom:16px'>CiproTyper</div>"
        f"<p style='margin:0 0 14px;line-height:1.55'>Dear {html.escape(greeting)},</p>"
        f"{p_html}"
        f"<table style='border-collapse:collapse;margin:14px 0 18px;font-size:14px'>{tr_html}</table>"
        f"<p style='margin:18px 0'><a href='{html.escape(cta_url, quote=True)}' "
        "style='display:inline-block;background:#133b6e;color:#ffffff;text-decoration:none;"
        f"padding:10px 18px;border-radius:6px;font-weight:600;font-size:14px'>{html.escape(cta_label)}</a>{extra_html}</p>"
        "<hr style='border:none;border-top:1px solid #e2e8f0;margin:22px 0 14px'>"
        "<p style='margin:0;font-size:12.5px;color:#666;line-height:1.5'>"
        "<b>Please do not reply to this email.</b> This is a system-generated message from CiproTyper. "
        f"If you have any questions regarding your submission, please write to "
        f"<a href='mailto:{CONTACT_EMAIL}' style='color:#1f5fa8'>{CONTACT_EMAIL}</a>."
        "</p></div></body></html>"
    )


def _wrap_text(greeting: str, paragraphs: list[str], rows: list[tuple[str, str]],
               track_url: str, extra_line: str = "") -> str:
    lines = [f"Dear {greeting},", ""]
    for p in paragraphs:
        lines.append(p)
        lines.append("")
    for k, v in rows:
        if v:
            lines.append(f"{k}: {v}")
    lines.append("")
    lines.append(f"Track your submission: {track_url}")
    if extra_line:
        lines.append(extra_line)
    lines.extend([
        "",
        "---",
        "Please do not reply to this email. This is a system-generated message from CiproTyper.",
        f"For any questions regarding your submission, please contact {CONTACT_EMAIL}.",
    ])
    return "\n".join(lines)


def send_submission_received(sub: dict) -> None:
    """Email the submitter immediately after their isolate enters the curation queue."""
    to_email = (sub.get("email") or "").strip()
    job_id = (sub.get("job_id") or "").strip()
    if not to_email or not job_id:
        return
    name = (sub.get("submitter") or "").strip() or "Submitter"
    sp = _species_name(sub.get("species"))
    gid = str(sub.get("genome_id") or "").strip()
    cip = str(sub.get("septatype") or "").strip()
    url = _track_url(job_id)

    subject = f"CiproTyper Submission Received (ID: {job_id})"
    rows = [
        ("Submission ID", job_id),
        ("BV-BRC Genome ID", gid),
        ("Species", sp),
        ("Ciprotype", cip),
        ("Status", "In review"),
    ]
    paragraphs = [
        "Thank you for submitting your isolate to CiproTyper. Your submission has been received and added to the curation queue for review.",
        "You can check the current status of your submission at any time using the tracking link below.",
    ]
    html_body = _wrap_html(name, paragraphs, rows, "Track your submission", url)
    text_body = _wrap_text(name, paragraphs, rows, url)
    _send_async(to_email, name, subject, html_body, text_body)


def send_submission_approved(sub: dict, note: str = "") -> None:
    """Email the submitter when a curator approves their submission."""
    to_email = (sub.get("email") or "").strip()
    job_id = (sub.get("job_id") or "").strip()
    if not to_email or not job_id:
        return
    name = (sub.get("submitter") or "").strip() or "Submitter"
    sp = _species_name(sub.get("species"))
    gid = str(sub.get("genome_id") or "").strip()
    cip = str(sub.get("septatype") or "").strip()
    note_clean = (note or "").strip()
    url = _track_url(job_id)
    browse_url = f"{SITE_URL}/#/browse"

    subject = f"CiproTyper Submission Approved (ID: {job_id})"
    rows = [
        ("Submission ID", job_id),
        ("BV-BRC Genome ID", gid),
        ("Species", sp),
        ("Ciprotype", cip),
        ("Status", "Approved"),
    ]
    if note_clean:
        rows.append(("Curator note", note_clean))
    paragraphs = [
        "Your CiproTyper isolate submission has been reviewed and approved by a curator.",
        "The isolate is now live in the CiproTyper repository and included in the public Browse table, downloads, and summary statistics.",
    ]
    html_body = _wrap_html(name, paragraphs, rows, "View submission status", url, ("Browse repository", browse_url))
    text_body = _wrap_text(name, paragraphs, rows, url, f"Browse repository: {browse_url}")
    _send_async(to_email, name, subject, html_body, text_body)


def send_submission_rejected(sub: dict, note: str = "") -> None:
    """Email the submitter when a curator rejects their submission."""
    to_email = (sub.get("email") or "").strip()
    job_id = (sub.get("job_id") or "").strip()
    if not to_email or not job_id:
        return
    name = (sub.get("submitter") or "").strip() or "Submitter"
    sp = _species_name(sub.get("species"))
    gid = str(sub.get("genome_id") or "").strip()
    note_clean = (note or "").strip()
    url = _track_url(job_id)

    subject = f"CiproTyper Submission Update: Not Approved (ID: {job_id})"
    rows = [
        ("Submission ID", job_id),
        ("BV-BRC Genome ID", gid),
        ("Species", sp),
        ("Status", "Not approved"),
    ]
    if note_clean:
        rows.append(("Reason for rejection", note_clean))
    paragraphs_html = [
        "Thank you for submitting your isolate to CiproTyper. After curator review, this submission was not approved for inclusion in the repository.",
        (f"<b>Reason for rejection:</b> {html.escape(note_clean)}" if note_clean else "No additional curator note was provided."),
        "If you believe this was in error or have additional information to share, you may contact the curators using the email address listed below.",
    ]
    paragraphs_text = [
        "Thank you for submitting your isolate to CiproTyper. After curator review, this submission was not approved for inclusion in the repository.",
        (f"Reason for rejection: {note_clean}" if note_clean else "No additional curator note was provided."),
        "If you believe this was in error or have additional information to share, you may contact the curators using the email address listed below.",
    ]
    html_body = _wrap_html(name, paragraphs_html, rows, "View submission status", url)
    text_body = _wrap_text(name, paragraphs_text, rows, url)
    _send_async(to_email, name, subject, html_body, text_body)
