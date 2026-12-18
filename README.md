# Infostealer Defense Lab

A hands-on lab on **infostealer malware and stolen session cookies**,
built to practise detection and response from a SOC analyst's point of view.

Infostealers steal saved passwords and **session cookies** from browsers.
A stolen session cookie lets an attacker skip both the password and MFA,
because MFA protects the login, not the session that follows it.
This project detects those exposures and responds to them.

> **All data in this project is synthetic.** No real stolen data is used,
> and the fictitious company uses the reserved domain `acmecorp.example`.

## Components

- **Synthetic log generator** – creates fake infostealer logs (credentials,
  session cookies, system info) in the formats used by real stealer families.
- **Exposure Monitor** – parses and normalises the logs, finds what affects
  the company, scores the risk and generates a response playbook.
- **Session Guard** – detects the reuse of a stolen session cookie
  (IP/ASN change, different browser, impossible travel) and revokes the session.

When the Exposure Monitor finds an exposed cookie, it asks the Session Guard
to revoke that session automatically: from detection to response.

## Status

- [x] Lab environment: Ubuntu Server VM, SSH key-only access, static IP, LVM
- [x] Docker and PostgreSQL (bound to localhost only)
- [x] Generator: fake employees and stolen credentials, with email and password reuse
- [x] Generator: `Passwords.txt`, `UserInformation.txt`, session cookies (Netscape format)
- [x] Generator: multiple logs from the command line, reproducible with `--seed` and `--reference-date`
- [ ] Generator: private (non-employee) victims, second stealer log format
- [ ] Exposure Monitor: parser, risk scoring, playbooks
- [ ] Session Guard: demo app with MFA, cookie replay detection
- [ ] Dashboard

## Tech stack

Linux (Ubuntu Server), Docker Compose, PostgreSQL, Python, Git/GitHub.

## Quick start

```bash
# Database
cp .env.example .env          # then set a strong password
docker compose up -d

# Generator
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python generator/generate_logs.py --count 10 --seed 42
```

## Author

Lorenzo Petrini 