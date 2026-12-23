---
id: 1
created: '2021-08-29 03:51:12.344000+00:00'
modified: '2026-12-23T10:00:00+00:00'
title: Switch to a Custom User Model Mid-Project in Django
slug: custom-user-model-migration-mid-project-django
status: PB
description: 'Move an existing Django project from auth.User to a custom user model and keep users, passwords and groups. Tested on PostgreSQL and SQLite, with a rollback.'
unsplashID: V72Hk6LjjjI
icon: image/upload/v1659728552/blog-post-icon-prod/wjbpttmewkslzlwmftlu.png
level: INTERMEDIATE
type: TUTORIAL
tag_list:
- id: 1
  name: Django
  slug: django
- id: 2
  name: Models
  slug: models
- id: 3
  name: Custom User Model
  slug: custom-user-model
author: 1
---
You can move an existing Django project from the built-in `auth.User` to your own user model without recreating the user table. The new model takes over the `auth_user` table, one management command updates two pieces of Django's bookkeeping, and later changes are ordinary migrations.

We ran the switch, the rollback and the later model changes on Django 5.2.20 and 6.1.4, on both SQLite and PostgreSQL, in a small project with django-allauth installed. User IDs, password hashes, a logged-in session, groups, permissions and related records all survived. We did not test social login or MySQL. Your project has more in it than ours did, so rehearse on a restored copy of your database first.

> Correction, October 22, 2026: an earlier version of this guide told you to delete migration files and clear the migration history. Don't do that to a database you want to keep. The method below keeps every existing migration, though you may need to edit an old one that names `auth.User` directly.

## Do you need a custom user model?

| What you need | What to do |
| --- | --- |
| Extra fields such as a timezone or biography | [Add a profile model](#the-simpler-alternative-add-a-profile-model). `AUTH_USER_MODEL` stays as it is. |
| Fields on the user itself, or email login later | Use the steps below, then change the model with normal migrations. |
| A new project with no data | Set the model before the first `migrate`. Follow the [Django authentication guide](/blog/user-authentication). |

These steps fit a project that uses Django's default `auth.User` and has no app called `users` yet. They don't cover replacing one custom user model with another, or a model built on `AbstractBaseUser` with a different set of columns.

## Why Django raises InconsistentMigrationHistory

If you change `AUTH_USER_MODEL`, create the first `users` migration and run `migrate`, Django stops:

```text
InconsistentMigrationHistory: Migration account.0001_initial is applied
before its dependency users.0001_initial on database 'default'.
```

The app named first depends on your project. Ours was allauth's `account`. Migrations that point at the user model depend on whichever app `AUTH_USER_MODEL` names. After the switch, that is `users`, and its first migration was never recorded in this database.

`python manage.py migrate --fake users 0001` fails with the same error, because Django checks the history before it fakes anything. The record has to be written another way, which is what the command in step 4 does.

## Step 1: Rehearse on a copy

Restore a recent backup into a separate database and point a local checkout at it. With the old code, run `python manage.py migrate` and confirm there is nothing left to apply. Write down the number of users and pick one account whose groups, permissions and related records you can check afterwards.

## Step 2: Create a model that matches the old table

```bash
python manage.py startapp users
```

```python
# users/models.py
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    class Meta(AbstractUser.Meta):
        db_table = "auth_user"
```

Keep the class name `User` and add no fields yet. With that name and `db_table`, the model uses the existing `auth_user`, `auth_user_groups` and `auth_user_user_permissions` tables.

Set the ID type in the app config. Django's `auth` app uses `AutoField`, while new projects default to `BigAutoField`. Without this line, Django would treat the existing integer IDs as 64-bit ones, and new installs would get a different column type from your current database.

```python
# users/apps.py
from django.apps import AppConfig


class UsersConfig(AppConfig):
    default_auto_field = "django.db.models.AutoField"  # same as django.contrib.auth
    name = "users"
```

Register the model, because the built-in user admin disappears after the switch:

```python
# users/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User

admin.site.register(User, UserAdmin)
```

If you already customize the user admin, delete the `admin.site.unregister(User)` line and register your own admin class for the new model instead.

Then add the app and the setting:

```python
# settings.py
INSTALLED_APPS = [
    # ... your existing apps
    "users",
]

AUTH_USER_MODEL = "users.User"
```

## Step 3: Replace direct references to auth.User

Run `python manage.py check`. Each model that still points at the built-in user gives you an `E301` error:

```text
notes.Note.owner: (fields.E301) Field defines a relation with the model
'auth.User', which has been swapped out.
```

Use the setting in models and `get_user_model()` everywhere else:

```python
# In models.py
from django.conf import settings

owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

# In views, forms, commands and tests
from django.contrib.auth import get_user_model

User = get_user_model()
```

`check` doesn't find everything. Search your code for these too:

- `from django.contrib.auth.models import User` in views, forms, signals and tests
- `UserCreationForm` and `UserChangeForm` used outside the admin. They are tied to `auth.User`, so a signup page that uses them directly fails after the switch. Use a subclass, shown below.
- `auth.add_user`, `auth.change_user`, `auth.delete_user` and `auth.view_user` in permission checks. They become `users.add_user` and so on.
- `admin:auth_user_change` and similar admin URL names. They become `admin:users_user_change`.
- raw SQL that names `auth_user`, if you plan to rename the table later

```python
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm


class SignUpForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = get_user_model()
```

Then search your old migrations for two things. Most projects have neither:

- `bases=('auth.user',)`, from a proxy or child model of `User`. Change it to `('users.user',)` and replace that migration's `auth` dependency with `migrations.swappable_dependency(settings.AUTH_USER_MODEL)`.
- `apps.get_model("auth", "User")` in a data migration. It breaks new installs and test databases. Change it to `apps.get_model(settings.AUTH_USER_MODEL)` and add the same swappable dependency.

Now create the first migration:

```bash
python manage.py makemigrations users
```

Open `users/migrations/0001_initial.py` and check that it creates `User` with `'db_table': 'auth_user'` and that `id` is a `models.AutoField`. Don't run `migrate` yet. Until step 5, running `makemigrations` again also gives the history error. If you need to regenerate this file, delete it first.

## Step 4: Add the switch command

Create `users/management/commands/adopt_auth_user.py`, with an empty `__init__.py` in both `management` and `commands`:

```python
from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction
from django.db.migrations.recorder import MigrationRecorder


class Command(BaseCommand):
    help = "Point an existing auth_user table at users.User. Run once per old database."

    def add_arguments(self, parser):
        parser.add_argument("--apply", action="store_true")
        parser.add_argument("--undo", action="store_true")

    def handle(self, *args, apply, undo, **options):
        recorder = MigrationRecorder(connection)
        applied = recorder.applied_migrations()
        if get_user_model()._meta.label != "users.User":
            raise CommandError("AUTH_USER_MODEL is not users.User.")
        if undo:
            return self.undo(recorder, applied)
        if ("users", "0001_initial") in applied:
            raise CommandError("users.0001_initial is already recorded. Nothing to do.")
        if ("auth", "0012_alter_user_first_name_max_length") not in applied:
            raise CommandError("Apply the auth migrations with the old code first.")
        if "auth_user" not in connection.introspection.table_names():
            raise CommandError("There is no auth_user table in this database.")
        if ContentType.objects.filter(app_label="users", model="user").exists():
            raise CommandError("A users.user content type already exists. Investigate first.")

        old_type = ContentType.objects.filter(app_label="auth", model="user")
        self.stdout.write(f"Users: {get_user_model().objects.count()}, content types: {old_type.count()}")
        if not apply:
            self.stdout.write("Dry run. Add --apply to write the changes.")
            return

        with transaction.atomic():
            old_type.update(app_label="users")
            recorder.record_applied("users", "0001_initial")
        self.stdout.write(self.style.SUCCESS("Recorded users.0001_initial."))

    def undo(self, recorder, applied):
        if {name for app, name in applied if app == "users"} != {"0001_initial"}:
            raise CommandError("Undo works only while 0001_initial is the sole users migration.")
        if ContentType.objects.filter(app_label="auth", model="user").exists():
            raise CommandError("An auth.user content type already exists. Investigate first.")
        with transaction.atomic():
            ContentType.objects.filter(app_label="users", model="user").update(app_label="auth")
            recorder.record_unapplied("users", "0001_initial")
        self.stdout.write("Removed the users.0001_initial record. Deploy the old code now.")
```

It makes two changes in one transaction:

1. **It renames the user content type** from `auth.user` to `users.user`. Permissions, admin history and generic relations all point at that row.
2. **It records `users.0001_initial` as applied.** The table already exists, so there is nothing to create.

Don't skip the content type. When we recorded only the migration, login still worked, but Django created a second content type and `has_perm("users.change_user")` returned `False` for someone who had held that permission before the switch.

The command uses Django's `MigrationRecorder`, an internal class that could change in a later release. It works on the default database only.

## Step 5: Run it and check the result

```bash
python manage.py adopt_auth_user           # dry run
python manage.py adopt_auth_user --apply
python manage.py migrate --plan            # expect: No planned migration operations.
python manage.py migrate
python manage.py makemigrations --check    # expect: No changes detected
```

If `migrate --plan` lists anything, stop and find out why before you go on. Then open `python manage.py shell` and look at the account you picked:

```python
from django.contrib.auth import get_user_model

User = get_user_model()
user = User.objects.get(username="alice")
print(User._meta.label, User.objects.count())
print(user.pk, list(user.groups.all()), sorted(user.get_all_permissions()))
```

Log in with an existing password, open the user in the admin, and try each sign-in method you offer. Create an empty database and run `migrate` there as well: new installs and your test suite build the user table from `users.0001_initial` and don't need the command.

## Step 6: Deploy it

Plan a short maintenance window. Once the command has run, processes still on the old code look for permissions under `auth.user` and won't find them.

1. Stop the web and worker processes, and turn off any automatic `migrate` in your deploy.
2. Take a backup.
3. Release the new code and run `adopt_auth_user --apply`, then `migrate`.
4. Repeat the checks from step 5 and start the processes.

### Rolling back

Until you add a second migration to `users`, you can go back:

```bash
python manage.py adopt_auth_user --undo
```

Stop all processes and run it with the new code, before the old code starts or runs `migrate`. Then deploy the old code. In our test the old code came back with the same login and permissions. If the old code has already run `migrate`, it has created a second `auth.user` content type, and the command refuses until you resolve the duplicate. After a second `users` migration the command refuses, and your backup is the way back.

## Step 7: Change the model

From here you use normal migrations. For example, add a field:

```python
# users/models.py
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    timezone = models.CharField(max_length=64, blank=True)

    class Meta(AbstractUser.Meta):
        db_table = "auth_user"
```

```bash
python manage.py makemigrations users
python manage.py migrate
```

You can also remove `db_table` and let Django rename the table to `users_user`. That worked in all four test setups, but it gains you little and breaks raw SQL and reports that use the old name.

For email login, find and fix duplicate or blank email addresses before you make the field unique. The [authentication guide](/blog/user-authentication) covers the rest.

## The simpler alternative: add a profile model

This example keeps `AUTH_USER_MODEL` unchanged. In an existing application named `profiles`, add:

```python
# profiles/models.py
from django.conf import settings
from django.db import models


class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    timezone = models.CharField(max_length=64, blank=True)
```

If that application does not exist, create it with `python manage.py startapp profiles` and add `"profiles"` to `INSTALLED_APPS` first. Keep its existing models if it already contains code. Then generate and inspect the additive migration:

```bash
python manage.py makemigrations profiles
python manage.py sqlmigrate profiles 0001
python manage.py migrate --plan
```

`0001` assumes this is the application's first migration; use the actual generated migration name otherwise. Review the operations against your database and follow your normal backup and deployment process before applying:

```bash
python manage.py migrate
```

A profile row is not created automatically for every user. Create or retrieve one explicitly in application code, for example in a Django shell:

```python
from django.contrib.auth import get_user_model
from profiles.models import Profile

User = get_user_model()
user = User.objects.get(username="alice")  # An existing test account.
profile, created = Profile.objects.get_or_create(user=user)
profile.timezone = "Europe/Istanbul"
profile.save(update_fields=["timezone"])
```

The lookup assumes a username-based user model and an account named `alice`; adapt it to your actual user identifier. Handle missing profiles in views, and plan a separate backfill if every existing account needs one. A profile does not change how users log in or make email addresses unique.

The additive example was checked with Python 3.11 and Django 5.2.18 on SQLite: an existing user's password, group membership and related record remained usable after the profile migration. That is a bounded example, not validation of your production database or third-party authentication stack.

## If you already followed the old recipe

Stop further migration changes and preserve the current database and code for diagnosis. Compare them with the last known-good backup and version-controlled migration files in an isolated environment. Do not blindly rerun migrations or copy old migration-history rows into the live database. Choose restoration or a forward repair only after identifying what changed.

The [original video](https://www.youtube.com/watch?v=k0GwrwC5uuo) is historical context, not a production migration procedure. Use the steps above instead of its reset steps.

## Sources

- [Changing to a custom user model mid-project](https://docs.djangoproject.com/en/5.2/topics/auth/customizing/#changing-to-a-custom-user-model-mid-project) in the Django documentation, which says the switch needs manual work
- [Django ticket #25313](https://code.djangoproject.com/ticket/25313), where Django developers discuss the steps, including keeping the `auth_user` table name
