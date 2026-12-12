from faker import Faker
import unicodedata

COMPANY_DOMAIN = "acmecorp.example"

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

if __name__ == "__main__":
    employee = make_employee()
    print(employee)