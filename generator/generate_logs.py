from faker import Faker
from pathlib import Path
from urllib.parse import urlparse
from datetime import datetime, timedelta
import secrets
import unicodedata
import random
import argparse


COMPANY_DOMAIN = "acmecorp.example"

VICTIM_COUNTRY = "IT"

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "data" / "generated"

OPERATING_SYSTEMS = [
    "Windows 10 Pro x64",
    "Windows 11 Pro x64",
    "Windows 11 Home x64",
]

TIME_ZONE = "(UTC+01:00) Amsterdam, Berlino, Berna, Roma, Stoccolma, Vienna"

PERSONAL_EMAIL_DOMAINS = [
    "gmail.com",
    "libero.it",
    "hotmail.com",
    "outlook.com",
    "yahoo.com",
]

CORPORATE_URLS = [
    f"https://vpn.{COMPANY_DOMAIN}/login",
    f"https://sso.{COMPANY_DOMAIN}/auth",
    f"https://mail.{COMPANY_DOMAIN}/owa",
]

PERSONAL_URLS = [
    "https://accounts.google.com/signin",
    "https://www.amazon.com/ap/signin",
    "https://www.instagram.com/accounts/login",
    "https://www.facebook.com/login",
    "https://netflix.com/login",
    "https://linkedin.com/login",
]

BROWSERS = [
    "Google_[Chrome]_Default",
    "Microsoft_[Edge]_Default",
]

fake = Faker("it_IT")


def clean_name(text):
    text = text.lower()
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("ascii")
    text = text.replace("'", "").replace(" ", "")
    return text


def make_employee():
    first_name = fake.first_name()
    last_name = fake.last_name()

    clean_first_name = clean_name(first_name)
    clean_last_name = clean_name(last_name)

    email = f"{clean_first_name}.{clean_last_name}@{COMPANY_DOMAIN}"

    personal_email_domain = random.choice(PERSONAL_EMAIL_DOMAINS)
    birth_year = random.randint(70, 99)
    personal_email = f"{clean_first_name}.{clean_last_name}{birth_year}@{personal_email_domain}"

    return {
        "first_name": first_name,
        "last_name": last_name,
        "email": email,
        "personal_email": personal_email,
    }


def choose_password(shared_password):
    if shared_password is not None and random.random() < 0.5:
        return shared_password
    else:
        return fake.password(length=12)


def make_credentials(employee):
    credentials = []
    browser = random.choice(BROWSERS)

    if random.random() < 0.4:
        shared_password = fake.password(length=12)
    else:
        shared_password = None

    n_corporate = random.randint(1, 3)
    for url in random.sample(CORPORATE_URLS, n_corporate):
        credentials.append({
            "url": url,
            "username": employee["email"],
            "password": choose_password(shared_password),
            "application": browser,
        })

    n_personal = random.randint(2, 5)
    for url in random.sample(PERSONAL_URLS, n_personal):
        if random.random() < 0.3:
            username = employee["email"]
        else:
            username = employee["personal_email"]

        credentials.append({
            "url": url,
            "username": username,
            "password": choose_password(shared_password),
            "application": browser,
        })

    return credentials


def make_machine(employee, infection_date):
    return {
        "hwid": fake.hexify(text="^^^^^^^^", upper=True),
        "computer_name": f"DESKTOP-{fake.hexify(text='^^^^^^^', upper=True)}",
        "user_name": employee["first_name"],
        "ip": fake.ipv4_public(),
        "country": VICTIM_COUNTRY,
        "os": random.choice(OPERATING_SYSTEMS),
        "language": "it-IT",
        "time_zone": TIME_ZONE,
        "infection_date": infection_date,
    }


def make_cookies(credentials, infection_date):
    cookies = []
    for cred in credentials:
        domain = urlparse(cred["url"]).hostname
        expires_date = infection_date + timedelta(days=random.randint(1, 30))
        cookies.append({
            "domain": f".{domain}",
            "path": "/",
            "secure": True,
            "expires": int(expires_date.timestamp()),
            "name": "session_id",
            "value": secrets.token_hex(16),
        })
    return cookies


def make_log_folder_name(machine):
    date_text = machine["infection_date"].strftime("%Y-%m-%dT%H_%M_%S")
    return f"{machine['country']}[{machine['hwid']}] [{date_text}]"


def write_password_file(log_dir, credentials):
    password_file = log_dir / "Passwords.txt"
    with open(password_file, "w", encoding="utf-8") as f:
        for cred in credentials:
            f.write(f"URL: {cred['url']}\n")
            f.write(f"Username: {cred['username']}\n")
            f.write(f"Password: {cred['password']}\n")
            f.write(f"Application: {cred['application']}\n")
            f.write("======================\n\n")


def write_user_information_file(log_dir, machine):
    info_file = log_dir / "UserInformation.txt"
    log_date = machine["infection_date"].strftime("%Y/%m/%d %H:%M:%S")
    with open(info_file, "w", encoding="utf-8") as f:
        f.write(f"HWID: {machine['hwid']}\n")
        f.write(f"Computer Name: {machine['computer_name']}\n")
        f.write(f"User Name: {machine['user_name']}\n")
        f.write(f"IP Address: {machine['ip']}\n")
        f.write(f"Country: {machine['country']}\n")
        f.write(f"Operating System: {machine['os']}\n")
        f.write(f"Language: {machine['language']}\n")
        f.write(f"Time Zone: {machine['time_zone']}\n")
        f.write(f"Log Date: {log_date}\n")


def write_cookies_file(log_dir, browser, cookies):
    cookies_dir = log_dir / "Cookies"
    cookies_dir.mkdir(parents=True, exist_ok=True)
    cookies_file = cookies_dir / f"{browser} Network.txt"
    with open(cookies_file, "w", encoding="utf-8") as f:
        for cookie in cookies:
            secure = "TRUE" if cookie["secure"] else "FALSE"
            f.write(f"{cookie['domain']}\tTRUE\t{cookie['path']}\t{secure}\t{cookie['expires']}\t{cookie['name']}\t{cookie['value']}\n")



def generate_log(reference_date):
    employee = make_employee()
    credentials = make_credentials(employee)
    infection_date = fake.date_time_between(
        start_date=reference_date - timedelta(days=90),
        end_date=reference_date,
    )
    machine = make_machine(employee, infection_date)
    cookies = make_cookies(credentials, infection_date)

    log_dir = OUTPUT_DIR / make_log_folder_name(machine)
    log_dir.mkdir(parents=True, exist_ok=True)
    write_password_file(log_dir, credentials)
    write_user_information_file(log_dir, machine)
    write_cookies_file(log_dir, credentials[0]["application"], cookies)

    return log_dir


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate synthetic infostealer logs.")
    parser.add_argument("--count", type=int, default=1, help="number of logs to generate")
    parser.add_argument("--seed", type=int, help="seed for reproducible results")
    parser.add_argument(
        "--reference-date",
        type=datetime.fromisoformat,
        help="treat this date (YYYY-MM-DD) as today, for reproducible dates",
    )
    args = parser.parse_args()

    if args.seed is not None:
        random.seed(args.seed)
        Faker.seed(args.seed)

    if args.reference_date is not None:
        reference_date = args.reference_date
    else:
        reference_date = datetime.now()

    for _ in range(args.count):
        generate_log(reference_date)

    print(f"creati {args.count} log in {OUTPUT_DIR}")