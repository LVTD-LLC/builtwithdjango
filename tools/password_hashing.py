"""Default PBKDF2 iteration counts, read from django/contrib/auth/hashers.py on each stable branch."""

from datetime import date

CHECKED_ON = date(2026, 12, 25)

PBKDF2_ITERATIONS = [
    ("6.1", 1_500_000),
    ("6.0", 1_200_000),
    ("5.2", 1_000_000),
    ("5.1", 870_000),
    ("5.0", 720_000),
    ("4.2", 600_000),
    ("4.1", 390_000),
    ("4.0", 320_000),
    ("3.2", 260_000),
    ("3.1", 216_000),
    ("3.0", 180_000),
    ("2.2", 150_000),
    ("2.1", 120_000),
    ("2.0", 100_000),
    ("1.11", 36_000),
]

# Offered in the generator: supported releases, plus 4.2 for projects that have not upgraded yet.
GENERATOR_VERSIONS = ("6.1", "6.0", "5.2", "4.2")
