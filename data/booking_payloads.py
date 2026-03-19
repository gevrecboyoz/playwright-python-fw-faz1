from faker import Faker

fake = Faker()


def valid_booking(
    firstname: str | None = None,
    lastname: str | None = None,
    totalprice: int | None = None,
    depositpaid: bool = True,
    checkin: str = "2025-01-15",
    checkout: str = "2025-01-20",
    additionalneeds: str = "Breakfast",
) -> dict:
    return {
        "firstname": firstname or fake.first_name(),
        "lastname": lastname or fake.last_name(),
        "totalprice": totalprice or fake.random_int(min=100, max=1000),
        "depositpaid": depositpaid,
        "bookingdates": {
            "checkin": checkin,
            "checkout": checkout,
        },
        "additionalneeds": additionalneeds,
    }


def partial_update_payload(firstname: str, lastname: str) -> dict:
    return {"firstname": firstname, "lastname": lastname}
