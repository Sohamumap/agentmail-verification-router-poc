import json
from router import route, extract, same_site

D = json.load(open("data/inbox.json"))
R = route(D["pending"], D["inbox"], D["now"])

def test_newest_code_after_signup_start():
    assert R["signup-figma"]["value"] == "482913"
    assert ("m1", "older than this signup") in R["signup-figma"]["rejected"]

def test_lookalike_sender_rejected_and_real_link_used():
    r = R["signup-notion"]
    assert r["kind"] == "link" and "notion.so/verify-email" in r["value"]
    assert any("look-alike" in why for _, why in r["rejected"])

def test_failed_auth_ignored():
    assert R["signup-linear"]["value"] == "905512"
    assert ("m5", "failed SPF/DKIM") in R["signup-linear"]["rejected"]

def test_expired_signup():
    assert R["signup-stripe"]["status"] == "expired"

def test_link_must_be_on_service_domain():
    mail = {"subject": "Verify", "body": "https://evil.example/verify?x=1"}
    assert extract(mail, "notion.so") is None
    assert same_site("www.notion.so", "notion.so") and not same_site("notion.so.evil.io", "notion.so")
