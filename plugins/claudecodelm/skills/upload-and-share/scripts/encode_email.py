#!/usr/bin/env python3
"""Encode an RFC 2822 email as base64url for the Gmail API.

Usage:
  python3 encode_email.py --from "you@gmail.com" --to "them@example.com" --subject "Hello" --body "Message here"
  python3 encode_email.py --from "you@gmail.com" --to "them@example.com" --subject "Re: Hello" --body "Reply here" --in-reply-to "<msgid>" --references "<msgid>"
  python3 encode_email.py --from "you@gmail.com" --to "them@example.com" --subject "Hello" --body "Message here" --cc "cc@example.com" --bcc "bcc@example.com"
  python3 encode_email.py --from "you@gmail.com" --to "them@example.com" --subject "Hello" --html "<h1>Rich email</h1>"

Outputs the base64url-encoded string to stdout, ready to paste into the Gmail API raw field.
"""

import argparse
import base64
import sys
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


def main():
    parser = argparse.ArgumentParser(description="Encode an email for Gmail API")
    parser.add_argument("--from", dest="from_addr", required=True)
    parser.add_argument("--to", required=True)
    parser.add_argument("--subject", required=True)
    parser.add_argument("--body", default="")
    parser.add_argument("--html", default="")
    parser.add_argument("--cc", default="")
    parser.add_argument("--bcc", default="")
    parser.add_argument("--in-reply-to", default="")
    parser.add_argument("--references", default="")
    args = parser.parse_args()

    if args.html and args.body:
        # Multipart: plain text + HTML
        msg = MIMEMultipart("alternative")
        msg.attach(MIMEText(args.body, "plain"))
        msg.attach(MIMEText(args.html, "html"))
    elif args.html:
        msg = MIMEText(args.html, "html")
    else:
        msg = MIMEText(args.body, "plain")

    msg["From"] = args.from_addr
    msg["To"] = args.to
    msg["Subject"] = args.subject

    if args.cc:
        msg["Cc"] = args.cc
    if args.bcc:
        msg["Bcc"] = args.bcc
    if args.in_reply_to:
        msg["In-Reply-To"] = args.in_reply_to
        msg["References"] = args.references or args.in_reply_to

    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode("ascii")
    print(raw)


if __name__ == "__main__":
    main()
