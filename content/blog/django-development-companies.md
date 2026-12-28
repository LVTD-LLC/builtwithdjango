---
id: 168
created: '2026-12-28T09:00:00+00:00'
modified: '2026-12-28T09:00:00+00:00'
title: 'Django Development Companies: 12 Agencies You Can Check'
slug: django-development-companies
status: PB
description: "Twelve agencies that build Django software for clients and fund Django itself, with location, best fit, published prices and code you can read before you call."
level: BEGINNER
type: ARTICLE
tag_list:
- id: 1
  name: Django
  slug: django
author: 1
---
Most lists of Django agencies rank companies by reviews or by who paid for a spot. This one starts from something you can check: the [corporate members of the Django Software Foundation](https://www.djangoproject.com/foundation/corporate-members/), the companies that pay for Django's upkeep.

We read that list on December 28, 2026, and kept 12 companies that build software for clients and show Django work on their own website or in public code. Then we looked at what each one offers, what it says about price, and how fresh its public code is.

**The order is alphabetical, not a ranking.** No company paid to be here or saw this page before it went live. We haven't hired any of them, so we can't tell you what they're like to work with.

## The 12 companies

| Company | Based in | Look here first if you need |
|---|---|---|
| [Blueshoe](#blueshoe) | Munich, Germany | Django on Kubernetes |
| [Caktus Group](#caktus-group) | Durham, North Carolina | A data-heavy app, or extra developers |
| [Fusionbox](#fusionbox) | Denver, Colorado | A stuck project finished, or a security audit |
| [Jonas und der Wolf](#jonas-und-der-wolf) | Berlin, Germany | Large, long-running systems in German |
| [Lincoln Loop](#lincoln-loop) | Remote, seven countries | Performance work or a CMS move |
| [Maykin](#maykin) | Amsterdam, Netherlands | Open-source software for Dutch government |
| [Nephila](#nephila) | Florence, Italy | A django CMS site |
| [REVSYS](#revsys) | Lawrence, Kansas | A code review or a Django upgrade |
| [Six Feet Up](#six-feet-up) | Fishers, Indiana | A larger build with data or AI work |
| [Software-Design](#software-design) | Freiburg, Germany | Custom web platforms in German |
| [Torchbox](#torchbox) | Bristol, UK | A Wagtail site, or a charity or public sector project |
| [Two Rock Software](#two-rock-software) | North Carolina | A small team you talk to directly |

If you need one person instead of a company, browse [Django developers open to work](https://builtwithdjango.com/developers/) or [post a job](https://builtwithdjango.com/jobs/new).

## What Django agencies charge

We found published prices from two of the 12:

- **REVSYS, code review:** [from $5,000](https://www.revsys.com/services/python/code-review/).
- **REVSYS, Django upgrades:** [from $20,000 a year](https://www.revsys.com/services/django/upgrades/) for two upgrades a year.
- **Fusionbox, hourly work:** [$175 to $195 an hour](https://www.fusionbox.com/blog/detail/how-much-does-custom-python-development-cost/658/), with the lower rate for long projects. That's from a 2022 post, so ask for the current rate.

Contact forms give a hint about project size. The lowest budget you can pick on [REVSYS's form](https://www.revsys.com/contact/) is "Less than $25K". On [Six Feet Up's form](https://sixfeetup.com/contact-us) it's "Less than $100k". Those are form options, not quotes or minimums.

## Company notes

### Blueshoe

[Blueshoe](https://www.blueshoe.io/technologies/python-django-agency/) builds web applications with Python and Django and runs them on Kubernetes. It maintains [django-o365](https://pypi.org/project/django-o365/), which sends Django email through Microsoft Exchange Online and had a release in November 2026. It also makes [Gefyra](https://github.com/gefyrahq/gefyra), a tool for developing against a Kubernetes cluster.

### Caktus Group

[Caktus](https://www.caktusgroup.com/) was founded in 2007 and builds custom Python and Django applications. It also [adds its developers to your team](https://www.caktusgroup.com/services/team-augmentation/). You can read a real client project: the code behind [hip.phila.gov](https://github.com/caktus/philly-hip), the city health department's information portal, last updated in October 2026. Its [PythonAnywhere deployment plugin](https://pypi.org/project/dsd-pythonanywhere/) was released in February 2026. Some older packages are quiet: [django-scribbler](https://pypi.org/project/django-scribbler/) was last released in 2022.

### Fusionbox

[Fusionbox](https://www.fusionbox.com/services/python-web-development/django-web-development/) says it has used only Django since 2013. It offers project rescue, upgrades, code audits, training and [security testing](https://www.fusionbox.com/services/code-security-auditing/). It maintains [django-authtools](https://pypi.org/project/django-authtools/) and [django-betterforms](https://pypi.org/project/django-betterforms/), both released in 2026.

### Jonas und der Wolf

[Jonas und der Wolf](https://www.jonasundderwolf.de) says in its [foundation profile](https://www.djangoproject.com/foundation/corporate-members/) that it has built only on Python and Django since 2007 and has more than 50 employees. Its main client is the German railway, Deutsche Bahn, so ask whether it's taking on new ones. It published [django-image-cropping](https://pypi.org/project/django-image-cropping/) and [django-admin-locking](https://pypi.org/project/django-admin-locking/), last released in 2022 and 2024. Its website is in German and doesn't mention Django.

### Lincoln Loop

[Lincoln Loop](https://lincolnloop.com/about/) has been remote since 2007 and wrote the 2014 book [*High Performance Django*](https://lincolnloop.com/high-performance-django/). It builds applications, moves sites to a new CMS and runs infrastructure. Its public code is active: [python-qrcode](https://github.com/lincolnloop/python-qrcode) and [goodconf](https://github.com/lincolnloop/goodconf) both had releases in December 2026, and [django-absurd](https://pypi.org/project/django-absurd/) supports Django 6.0 and 6.1.

### Maykin

[Maykin](https://www.maykin.nl/) builds open-source Django products for Dutch public bodies. You can read two of them in full: [Open Forms](https://github.com/open-formulieren/open-forms) and [Open Zaak](https://github.com/open-zaak/open-zaak), a case management system. Both had commits in the week we checked and used Django 5.2.20, the newest 5.2 release. The company's website is in Dutch.

### Nephila

[Nephila](https://www.nephila.digital/en/) has offices in Italy, Switzerland and the UK. It's a [core contributor to django CMS](https://www.nephila.digital/en/technologies/) and prefers it for content sites. It maintains [django-meta](https://pypi.org/project/django-meta/), which handles page metadata, and [djangocms-blog](https://pypi.org/project/djangocms-blog/). Both had releases in December 2026. The blog package needs django CMS 3 and lists support only up to Django 4.2, so ask about newer versions if you plan to use it.

### REVSYS

[REVSYS](https://www.revsys.com/services/django/consulting/) offers performance work, code reviews, upgrades, architecture advice and application development. It's small, and its contact page says "8+ experts". It released [django-test-plus](https://pypi.org/project/django-test-plus/) and [django-friendship](https://pypi.org/project/django-friendship/) in October 2026, and both list support for Django 6.1.

### Six Feet Up

[Six Feet Up](https://sixfeetup.com/company/about-us) works on applications, data pipelines, AI and cloud infrastructure, mainly in Python. Its [project list](https://sixfeetup.com/projects) marks which ones used Django or Wagtail, so start with those. Its public work includes [Scaf](https://github.com/getscaf/scaf), a tool for starting and updating projects from templates.

### Software-Design

[Software-Design](https://software-design.de) builds web platforms and apps. Its references list the technology behind each project. Django ones include an ordering and product configuration system for [Fischer Rista](https://software-design.de/referenzen/zielgruppe/mittelstand-unternehmen) and an intranet for [Dresden's city cleaning company](https://software-design.de/referenzen/zielgruppe/oeffentlicher-dienst). It also sells its own product, easyVerein, for managing clubs. The website is in German.

### Torchbox

[Torchbox](https://torchbox.com/services/wagtail-cms/) created [Wagtail](https://github.com/wagtail/wagtail), a widely used CMS built on Django, and sells Wagtail builds, audits, training and support. It has more than 100 people and works mostly with charities, health, culture and the public sector. Wagtail 8.1.1 came out in December 2026 and supports Django 5.2, 6.0 and 6.1. If your project isn't a content site, ask for examples closer to yours.

### Two Rock Software

[Two Rock](https://tworock.io) was started by two Django developers and builds internal tools such as case management, inventory and trust accounting. Its site says you have direct contact with the developers. Its GitHub account is mostly copies of other projects, so ask to see code from a past project.

## Who we left out

Three more members sell software development, but we couldn't check enough to describe them fairly:

- **Arcanite** lists Django among its technologies, but the project descriptions we read don't say which ones use it.
- **JBS Dev** has a website that blocked our request.
- **KUWAITNET** has [public Django code](https://github.com/KUWAITNET/djvue), but its website was down for maintenance.

Good agencies can also be missing because they don't pay for membership. It starts at [$2,200 a year](https://www.djangoproject.com/foundation/corporate-membership/), and it shows support for Django, not the quality of anyone's work.

## What to check before you sign

**Ask which Django version they'd use.** As of December 2026, [Django supports](https://www.djangoproject.com/download/#supported-versions) 5.2, 6.0 and 6.1. Version 5.2 gets security fixes until April 2028. Anything older gets none.

**Ask who will write the code.** Get names, and ask whether any work goes to subcontractors.

**Own everything from day one.** The code repository, hosting account, domain and database backups should be in your company's name, with the agency invited in.

**Agree on upgrades.** Django releases security fixes through the year. Decide who installs them after launch and what that costs.

**Start small.** A paid code review or a two-week first piece shows you more than a sales call.

## Four commands for any handover

If you already have a Django project, ask a developer to run these before you hire a new agency or accept work from the last one:

```bash
python manage.py check --deploy
python manage.py makemigrations --check --dry-run
python manage.py test
uvx pip-audit -r requirements.txt
```

1. The first lists unsafe production settings. Run it with your production settings, or the warnings won't mean much.
2. The second reports model changes that nobody made a migration for. It skips apps that have no `migrations` folder.
3. The third runs the tests. Read the count: a new project with no tests prints "Found 0 test(s)" and still exits without an error.
4. The fourth lists dependencies with known security holes. When we gave it Django 5.2.17, which is three releases behind, it reported 15. It needs [uv](https://docs.astral.sh/uv/) and a `requirements.txt`. Pin the versions in that file, or it checks the latest releases instead of the ones you run.

Send the output to each agency you're talking to. Their answers will be easier to compare when everyone is looking at the same problems.

If you run one of these companies and something here is wrong or out of date, [open an issue](https://github.com/LVTD-LLC/builtwithdjango/issues) and we'll fix it.
