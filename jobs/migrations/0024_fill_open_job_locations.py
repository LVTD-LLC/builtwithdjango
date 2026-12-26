from datetime import datetime, timezone

from django.db import migrations

# Read from each employer's own Ashby or Lever listing on 2026-12-26, when all
# nine were open and full-time. Keys end the listing URL.
LONDON = {"office_city": "London", "office_country": "United Kingdom"}
SAN_FRANCISCO = {"office_city": "San Francisco", "office_region": "CA", "office_country": "United States"}
LOCATIONS = {
    "55d672a5-823b-4ad3-9e06-5c7f8aff529a": SAN_FRANCISCO,  # Outset
    "adce896c-3fbe-4345-875d-ead3b48e6cef": SAN_FRANCISCO,  # New Lantern
    "3454b308-4463-4900-a96c-3d293df598c9": {"office_city": "Wrocław", "office_country": "Poland"},  # MasterBorn
    "73094430-16ea-4eaf-a1b7-a942724250c6": {"applicant_country": "United States"},  # NewtonX
    "79610104-659b-4a7a-bb21-1817d4d34c5d": {"applicant_country": "United States"},  # NetBox Labs
    "f3e6e9d8-cf0f-4722-81ec-d842995ec470": {**LONDON, "applicant_country": "United Kingdom"},  # iwoca, remote
    "67ebda58-bab2-4560-967e-5a4cc038b0cd": LONDON,  # iwoca
    "fc8bab64-6bac-460f-b7c6-dd595739b182": LONDON,  # iwoca
    "d992de0a-dc1f-4db1-8aa0-959edbd21288": {  # Plane
        "office_city": "Hyderabad",
        "office_region": "Telangana",
        "office_country": "India",
    },
}
# The job pages change with this release, so their sitemap date should too.
CHANGED_AT = datetime(2026, 12, 26, 9, 0, tzinfo=timezone.utc)


def fill_locations(apps, schema_editor):
    Job = apps.get_model("jobs", "Job")
    for listing_id, location in LOCATIONS.items():
        Job.objects.filter(listing_url__endswith=listing_id).update(
            employment_type="FULL_TIME", updated_datetime=CHANGED_AT, **location
        )


class Migration(migrations.Migration):
    dependencies = [("jobs", "0023_job_search_location_fields")]

    operations = [migrations.RunPython(fill_locations, migrations.RunPython.noop)]
