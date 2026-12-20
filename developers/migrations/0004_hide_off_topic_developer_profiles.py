from django.db import migrations

# Public profiles reviewed on 2026-12-20 that advertise exam dumps or unrelated
# local businesses rather than a Django developer. They stay reachable at their
# URLs, but leave the directory and sitemap and become noindex. Reversible in the
# Django admin with the "Show selected profiles in the directory" action.
OFF_TOPIC_PROFILE_IDS = [
    # Exam-dump and certification question sellers
    "c04d47ad-0e55-4ae1-a0be-829b85e5e4f9",
    "ef1dd05b-e81b-422d-b6af-7257f99a49c0",
    "20b17552-b8ef-41a9-94d1-fd3f0db680da",
    "93d7874b-a27e-4a98-8e96-fe3dcd956e35",
    "a0474da1-06d1-40ed-a6d3-4f0d075d630c",
    "caf18a81-98e5-4530-8cb0-6eead116db27",
    "d9c147a1-3bb4-4aa0-a7ce-f6773dd1d347",
    # Unrelated businesses and product adverts
    "967550e7-fc52-417c-b961-31a115475ddb",
    "22798974-fb21-492b-ba12-0c7133ee91c4",
    "42ae0988-120b-472a-bf5a-43501f11ceea",
    "b0f37433-99d0-440c-a123-89a6280e9821",
    "24b641be-7c98-4664-8abf-e6a916b7ddbc",
    "25bd48b7-6b13-4f54-a0bb-b127c3aec98e",
]


def hide_profiles(apps, schema_editor):
    Developer = apps.get_model("developers", "Developer")
    Developer.objects.filter(pk__in=OFF_TOPIC_PROFILE_IDS).update(hidden_from_directory=True)


def show_profiles(apps, schema_editor):
    Developer = apps.get_model("developers", "Developer")
    Developer.objects.filter(pk__in=OFF_TOPIC_PROFILE_IDS).update(hidden_from_directory=False)


class Migration(migrations.Migration):
    dependencies = [
        ("developers", "0003_developer_hidden_from_directory"),
    ]

    operations = [
        migrations.RunPython(hide_profiles, show_profiles),
    ]
