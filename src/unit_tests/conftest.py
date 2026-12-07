
import os

# Set safe database settings for unit tests.
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["SECRET_KEY"] = "unit-test-secret"
os.environ["TEST_ENV"] = "true"
