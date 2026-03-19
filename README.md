# playwright-python-fw

End-to-end test framework built with [Playwright](https://playwright.dev/python/) and [pytest](https://docs.pytest.org/), targeting [SauceDemo](https://www.saucedemo.com) as the reference application.

---

## Stack

| Tool | Role |
|------|------|
| Python 3.12 | Language |
| Playwright | Browser automation |
| pytest | Test runner |
| pytest-html | HTML reporting |
| pytest-xdist | Parallel execution |
| python-dotenv | Environment config |
| Faker | Test data generation |

---

## Project Structure

```
playwright-python-fw/
├── pages/                  # Page Object Model
│   ├── base_page.py
│   ├── login_page.py
│   ├── inventory_page.py
│   └── cart_page.py
├── tests/
│   ├── test_login.py
│   ├── test_inventory.py
│   └── test_cart.py
├── utils/
│   ├── config.py           # Env-based config
│   └── logger.py           # Structured logging
├── data/
│   └── users.json          # Test data
├── .github/
│   └── workflows/
│       └── playwright.yml  # CI pipeline
├── conftest.py             # Fixtures
├── pytest.ini
├── Makefile
└── requirements.txt
```

---

## Setup

**1. Clone and install dependencies**

```bash
git clone https://github.com/<your-username>/playwright-python-fw.git
cd playwright-python-fw
make install
```

**2. Configure environment**

```bash
cp .env.example .env
# Edit .env if needed — defaults work out of the box against saucedemo.com
```

---

## Running Tests

```bash
# Full suite
make test

# Smoke tests only
make smoke

# Regression tests
make regression

# Specific marker
pytest -m login
pytest -m cart

# Headed (visible browser)
make headed

# Parallel (4 workers)
pytest -n 4

# Specific browser
pytest --browser firefox
```

---

## Reporting

After each run, an HTML report is generated at:

```
reports/report.html
```

Failure screenshots are saved automatically to:

```
reports/screenshots/FAIL_<test_name>.png
```

---

## CI / GitHub Actions

The pipeline runs on every push to `main` and `develop`, every PR targeting `main`, and nightly at 02:00 UTC.

It can also be triggered manually via **Actions → Run workflow** with options to select browser and test suite.

Artifacts (HTML report + failure screenshots) are retained for 14 days.

---

## Markers

| Marker | Description |
|--------|-------------|
| `smoke` | Critical path — fast feedback |
| `regression` | Full regression coverage |
| `login` | Authentication flows |
| `cart` | Cart and checkout flows |

---

## Roadmap

- [ ] Allure reporting integration
- [ ] Visual regression baseline (Percy / pixelmatch)
- [ ] API layer for test data setup
- [ ] Docker execution support
- [ ] Parallel execution across browsers in CI
