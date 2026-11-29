from django.db import migrations


def add_healthchecks_source(apps, schema_editor):
    project = apps.get_model("projects", "Project")
    project.objects.using(schema_editor.connection.alias).filter(
        slug="healthchecks",
        url__in=["https://healthchecks.io", "https://healthchecks.io/"],
        github_url="",
    ).update(github_url="https://github.com/healthchecks/healthchecks", is_open_source=True)


class Migration(migrations.Migration):
    dependencies = [("projects", "0038_alter_featurepurchase_project")]
    operations = [migrations.RunPython(add_healthchecks_source, migrations.RunPython.noop)]
