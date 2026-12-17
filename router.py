"""Route verification emails in an agent's inbox to the signup that is waiting for them.

An agent signs up to many services at once and each one sends a code or a link. The router:
1. keeps a list of pending signups (service domain, inbox address, when it was started, expiry);
2. for each incoming mail, checks the sender's domain against the pending signup's domain, and
   checks SPF/DKIM results from the headers, so a look-alike sender can't hand the agent a link;
3. extracts the code (digits near 'code'/'verification') or the verification link, and only
   accepts a link whose host is the service's own domain or a subdomain of it;
4. picks the newest matching mail after the signup started, ignores older ones, and marks the
   signup done so the same code is never used twice."""
import re
from datetime import datetime, timedelta

CODE = re.compile(r"(?i)(?:code|verification|otp|passcode)[^0-9]{0,30}(\d{4,8})\b|\b(\d{4,8})\b(?=[^.\n]{0,40}(?:verification|is your|code))")
LINK = re.compile(r"https://[^\s\"'<>]+")


def domain_of(addr):
    return addr.rsplit("@", 1)[-1].lower().strip(">")


def same_site(host, domain):
    host = host.lower()
    return host == domain or host.endswith("." + domain)


def authenticated(mail):
    a = mail.get("auth", {})
    return a.get("spf") == "pass" and a.get("dkim") == "pass"


def extract(mail, domain):
    body = mail["subject"] + "\n" + mail["body"]
    m = CODE.search(body)
    if m:
        return {"kind": "code", "value": m.group(1) or m.group(2)}
    for url in LINK.findall(body):
        host = url.split("/")[2].split(":")[0]
        if same_site(host, domain) and re.search(r"verif|confirm|activate|token", url, re.I):
            return {"kind": "link", "value": url}
    return None


def route(pending, inbox, now):
    results, used = {}, set()
    for p in pending:
        started = datetime.fromisoformat(p["started"])
        expires = started + timedelta(minutes=p.get("ttl_min", 15))
        candidates, rejected = [], []
        for mail in inbox:
            if mail["id"] in used or mail["to"] != p["inbox"]:
                continue
            sender = domain_of(mail["from"])
            if not same_site(sender, p["domain"]):
                if p["domain"].split(".")[0] in sender:
                    rejected.append((mail["id"], f"look-alike sender {sender}"))
                continue
            if datetime.fromisoformat(mail["received"]) < started:
                rejected.append((mail["id"], "older than this signup"))
                continue
            if not authenticated(mail):
                rejected.append((mail["id"], "failed SPF/DKIM"))
                continue
            found = extract(mail, p["domain"])
            if found:
                candidates.append((mail["received"], mail["id"], found))
        if datetime.fromisoformat(now) > expires and not candidates:
            results[p["id"]] = {"status": "expired", "rejected": rejected}
            continue
        if not candidates:
            results[p["id"]] = {"status": "waiting", "rejected": rejected}
            continue
        received, mid, found = max(candidates)
        used.add(mid)
        results[p["id"]] = {"status": "ready", "mail": mid, **found, "rejected": rejected}
    return results
