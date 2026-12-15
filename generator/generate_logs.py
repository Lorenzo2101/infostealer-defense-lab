from faker import Faker
import unicodedata
import random

COMPANY_DOMAIN = "acmecorp.example"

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

    return {
        "first_name": first_name,
        "last_name": last_name,
        "email": email,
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
            username = fake.free_email()

        credentials.append({
            "url": url,
            "username": username,
            "password": choose_password(shared_password),
            "application": browser,
        })

    return credentials


if __name__ == "__main__":
    employee = make_employee()
    credentials = make_credentials(employee)

    print(employee)
    for cred in credentials:
        print(cred)