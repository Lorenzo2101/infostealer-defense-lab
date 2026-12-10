from faker import Faker

COMPANY_DOMAIN="acmecorp.example"

fake = Faker("It_IT")

def make_employee():
    first_name = fake.first_name()
    last_name = fake.last_name()

    email = f"{first_name.lower()}.{last_name.lower()}@{COMPANY_DOMAIN}"

    return {
        "first_name": first_name,
        "last_name": last_name,
        "email": email,
    }

if __name__ == "__main__":
    employee = make_employee()
    print(employee)