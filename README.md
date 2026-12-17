# Verification email router for agent inboxes

**An independent proof of concept for AgentMail, built by Soham Umap ([Narrator Systems](https://narrator.systems)).**

> I am not affiliated with AgentMail. I read your public site and launch post, worked out a problem I think you are likely to face as you grow, and built a small working answer to it. Everything here runs on made-up sample data. Nothing comes from your systems.

## What I understand you do

AgentMail is an API that gives AI agents their own email inboxes.

## The problem I think you face

The first thing most agents do with an inbox is sign up for something and wait for a code or a link. With many signups running at once, the agent has to match each mail to the right signup, ignore an older code from a retry, and refuse a look-alike sender or a link that points somewhere other than the service. Get it wrong and the agent either stalls or follows a phishing link with its credentials.

## What this proof of concept does

- Keeps a list of pending signups with the service's domain, inbox and expiry.
- Accepts mail only from that domain or its subdomains, with SPF and DKIM passing, and received after the signup started.
- Extracts the code, or a verification link whose host is the service's own domain.
- Uses the newest matching mail once, and reports why every other mail was ignored.

## How it works

```mermaid
flowchart TD
    P[Pending signup: domain, inbox, start, expiry] --> M[Mails to that inbox]
    M --> D{Sender on the service's domain?}
    D -->|no| L[Ignore, flag look-alikes]
    D -->|yes| T{Received after signup started?}
    T -->|no| O[Ignore old code]
    T -->|yes| A{SPF and DKIM pass?}
    A -->|no| X[Ignore]
    A -->|yes| E[Extract code or same-domain link]
    E --> N[Newest match wins, mark used]
    N --> R[Hand to the agent]
    P --> EX{Expired with nothing?}
    EX -->|yes| RS[Tell agent to resend]
```

## Architecture

```mermaid
flowchart LR
    AG[Agent signs up] --> PEND[(Pending signups)]
    SVC[Service sends mail] --> INBOX[AgentMail inbox + webhook]
    INBOX --> RT[router.route]
    PEND --> RT
    RT --> AG
    RT --> LOG[(Ignored mail with reasons)]
```

## Run it

Needs Python 3.10 or newer. No other packages are needed except `pytest` for the tests.

```bash
python3 demo.py          # runs the end-to-end demo on the sample data
python3 -m pytest -q     # runs the tests (5 passed)
```

## Demo output

```text
signup-figma    ready    code 482913 (from m2)
                ignored m1: older than this signup
signup-notion   ready    link https://www.notion.so/verify-email?token=Zx91 (from m4)
                ignored m3: look-alike sender notion-verify.co
signup-linear   ready    code 905512 (from m6)
                ignored m5: failed SPF/DKIM
signup-stripe   expired
```

## What's in the repo

| File | What it does |
|---|---|
| `router.py` | Sender, auth, timing and domain checks, code and link extraction |
| `data/inbox.json` | Four pending signups and six mock mails, including a look-alike and a failed-auth one |
| `demo.py` | Routes the inbox and shows what was ignored and why |
| `tests/` | Ordering, look-alikes, auth, expiry and link-domain checks |

## What I inferred, and the limits

I inferred this from AgentMail's public description of inboxes for AI agents. I don't know whether you already offer something like this; the services and mails here are mock, and a real version would read authentication results from your own headers and use a proper public-suffix list.

This is a starting point, sized to show the approach in an afternoon's read, not a finished product. In a real engagement I would build it against your actual stack, data and edge cases.

## Work with me

I'm Soham Umap, founder of [Narrator Systems](https://narrator.systems). I build practical AI agents and automation, and I'd be glad to take this further with your team, whether that means hardening this idea, building something adjacent, or a written review of where your product could improve.

- Website: [narrator.systems](https://narrator.systems)
- GitHub: [@Sohamumap](https://github.com/Sohamumap)
