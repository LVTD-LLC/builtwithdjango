from django.db import migrations

# Listings reviewed on 2026-12-29. Each promotes a business unrelated to Django,
# and the listed site itself is served by WordPress or Shopify. The review rules
# for submissions exclude both. The records stay in the database and the change is
# reversible in the Django admin by clearing "might be spam".
UNRELATED_LISTINGS = {
    # WordPress
    "bank-statement-generators": "https://bankstatementgenerators.com",
    "bank-statement-generatorsnet": "https://bankstatementgenerators.net",
    "infinity-autotech-industrial-shredder-machine-blad": "https://infinityautotech.com",
    "master-estimating": "https://masterestimating.us",
    "nyc-construction-estimating-services-trusted-cost": "https://nycestimatingservices.us",
    "precision-in-bidding-the-evolution-of-construction": "https://canadianestimators.ca",
    "we-provide-accurate-construction-estimates-in-uk": "https://blazeestimating.uk",
    "wedding-photographer-blog": "https://glareart.in",
    "your-cloud-hub": "https://yourcloudhub.ai",
    # Shopify
    "mens-work-denim-and-sports-kilts-choosing-the-righ": "https://allsafeshop.com",
    "silk-pearl-luxurious-collection-of-pure-silk-produ": "https://silkpearl.com",
}


def set_spam_flag(apps, schema_editor, value):
    projects = apps.get_model("projects", "Project").objects.using(schema_editor.connection.alias)
    for slug, url in UNRELATED_LISTINGS.items():
        # Matching the reviewed URL skips a listing whose owner has since changed it.
        projects.filter(slug=slug, url__in=[url, f"{url}/"], sponsored=False).update(might_be_spam=value)


def unlist(apps, schema_editor):
    set_spam_flag(apps, schema_editor, True)


def relist(apps, schema_editor):
    set_spam_flag(apps, schema_editor, False)


class Migration(migrations.Migration):
    dependencies = [("projects", "0039_healthchecks_source")]
    operations = [migrations.RunPython(unlist, relist)]
