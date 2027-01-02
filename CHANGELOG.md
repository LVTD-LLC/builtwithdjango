# Changelog

## 2027-01-02

- Extend the Django environment variables guide: a database URL and host list, `.env` mistakes that load a wrong value without an error, why django-environ misreads a secret that starts with `$`, a tested comparison with python-dotenv and python-decouple, and which settings package each of 24 open-source projects uses (15 use none of the five we looked for). The secret key generator page now warns about keys that start with `$` and links to the explanation.

## 2027-01-01

- Publish a guide to choosing Gunicorn or Uvicorn for Django, tested on Django 5.2.20 and 6.1.4: what happens with many slow requests, why ASGI can use up database connections and how a pool fixes it, why streaming breaks after a switch, and what Gunicorn's timeout doesn't stop. It lists the server each of 24 open-source projects starts: 19 use WSGI and 5 use ASGI. Link it from the project setup and task queue guides.

- Publish a guide to Django's `format_html()`: how to fix "args or kwargs must be provided" on Django 6, a script that finds the calls to change, links in the admin and in messages, lists with `format_html_join()`, and what escaping doesn't protect. It includes what the script found in 24 open-source projects. Link it from the template formatter, which people looking for the Python function were landing on, and from the Unfold guide.

## 2026-12-31

- Add a page at `/projects/packages/` listing the Django packages that 24 open-source projects use most, read from their own dependency files: what each package does, which projects use it and when it was last released. The 24 project pages now list every Django package the project depends on, with links to the files. The project directory, sitemap and `/llms.txt` link to the new page.

## 2026-12-30

- Show verified 30-day traffic and confirmed newsletter subscribers on the advertising page. Add search, workplace, country and employment filters, sorting and a clearer application panel to Django jobs.
- Extend the Django MCP server guide with a step for connecting Claude Code, Claude, Cursor and Codex, a warning that Claude Code shows "Connected" even when the API key is wrong, and a tested way to reject bad keys before any tool runs. Move the guide to FastMCP 4.2.12, turn on its Host and Origin check, and fix the example redirect, which could send clients from HTTPS to HTTP behind a proxy.

## 2026-12-29

- Take 11 listings out of the project directory. Each promotes a business unrelated to Django, such as construction estimates, wedding photography or bank statement templates, and its own site is served by WordPress or Shopify, so "Built with Django" was wrong. Their pages now return 404 and leave the sitemap. The records are kept and can be listed again from the admin.
- Say on the project submission page what gets listed: products that run on Django, with public evidence for it.

## 2026-12-28

- Publish a guide to 12 Django development companies, picked from the Django Software Foundation's corporate members: where each is based, what it's a good fit for, published prices, and how recent its public code is. It also covers what to check before signing and four commands to run at a handover. Link it from the developer directory and the SaaS boilerplate comparison.

## 2026-12-27

- Publish a guide to the API frameworks 24 open-source Django projects use, read from their source: 21 on Django REST Framework, none on Django Ninja, one GraphQL only and two with no API framework. It shows the access rule each project gives a new view, how Django's login middleware treats DRF and Ninja views, and a test that lists DRF views without a login check. Link it from the task queue and object permission guides.
- Stop tables in guides from breaking names in the middle of a word on phones. Wide tables scroll sideways instead.

## 2026-12-26

- Make Django job pages valid for Google's job search. The structured data lacked the country Google requires and claimed every job was full-time with direct application. Jobs now store employment type, office location and the country remote applicants must live in; those are filled in for the nine open jobs from the employers' own listings. Pages without a country publish no job markup. Job pages also get a fuller search description.
- Group the job board into featured, remote, and office and hybrid roles, and give it a title and description that say how many jobs are open and how many are remote.

## 2026-12-25

- Publish a guide to the task queues 24 open-source Django projects use, read from their source: 14 on Celery, 10 on RQ, Django Q2, Huey, their own systems, cron or threads, and none on Django's Tasks framework in their own code. It includes a tested database job runner, a Celery eager-mode bug reproduced against a real worker, and a script to check any repository. Link it from the SaaS boilerplate comparison and the CSV export guide.

- Add a Django password hash generator and checker at `/tools/django-password-hash/`. It makes the `pbkdf2_sha256` value Django stores, checks a password against an existing hash and shows which Django version uses that iteration count. Hashing runs in the browser and passwords are not sent to the server or to analytics. The page also lists default iterations from Django 1.11 to 6.1 and explains why logins fail after a manual password change. The homepage, blog, footer, `/llms.txt`, sitemap and secret key page link to it.

## 2026-12-24

- Publish a tested guide to adding Tailwind CSS 4 to Django without Node.js: setup with django-tailwind-cli, why classes go missing, the two `collectstatic` errors that appear with hashed static files, and how django-tailwind-cli, django-tailwind and the plain Tailwind CLI differ. Tested on Django 5.2.20 and 6.1.4. Link it from the Webpack and django-allauth styling guides.

- Turn `/llms.txt` into instructions for AI agents: how to search projects and guides by URL with the accepted filter values, what a project page contains, where jobs and developers are, that featured and sponsored entries are not editorial rankings, and that submitting needs a signed-in person. It no longer lists every guide as a link.

- Publish `/llms.txt`, a plain-text map of the site for AI assistants: what the directory is, how many projects it lists, the project, maker and developer pages, every published guide with its update date, jobs, the two tools, the RSS feeds and the pages for contributing. Guides and the project count are read from the same sources as the sitemap, so new guides appear without an edit. The footer links to it.

## 2026-12-23

- Rewrite the custom user model guide with a tested way to switch an existing project from `auth.User` to `users.User` in place: a model that keeps the `auth_user` table, a management command that moves the content type and records the first migration, checks, deploy order and rollback. The article's code was run on Django 5.2.20 and 6.1.4 with SQLite and PostgreSQL. The profile model alternative stays.

## 2026-12-22

- Add a "Popular websites and apps built with Django" section to the project directory: 24 sites and apps with public source code, grouped by type (team chat, online shops, publishing, monitoring, maps and more), each with the Django version from its own dependency file and a link to that file. The same version and source link appear on those 24 project pages.

## 2026-12-21

- Link project pages to the published guides that feature them: a project's page now lists up to three guides whose text links to it (for example, Unfold Admin links to the Unfold setup guide and Mayan EDMS to the document management comparison), and its sitemap date reflects when the guide links appeared.

## 2026-12-20

- Add a "hidden from directory" flag for developer profiles: hidden profiles drop out of the Django developers directory and sitemap and are marked noindex, while their URLs stay reachable. Hide 13 profiles that advertised exam dumps or unrelated businesses (construction estimating, remodeling, translation, furniture, industrial shredders) instead of a Django developer, with admin actions to hide or restore any profile. Mark developer personal-website links as user-generated (`rel="ugc nofollow noopener"`).

## 2026-12-19

- Redesign the sponsorship page with dated PostHog and Listmonk figures, current placement screenshots, rates and direct booking inquiries.
- Publish a comparison of Django SaaS boilerplates: SaaS Pegasus (open-source and Pro), Cookiecutter Django, Djass and Django-SAAS-Boilerplate, checked from their dependency files and pricing pages, with install results for the two free repositories (Pegasus needs Python 3.14; Django-SAAS-Boilerplate pins the unsupported Django 4.2.11 and Pillow 10.3.0, which has no Python 3.13 wheels), a disclosure that Djass is made by the same company, and a script to re-check the Django pins. Link it from the Cookiecutter Django guide.

## 2026-12-18

- Publish a comparison of Django document management systems: Paperless-ngx and Mayan EDMS checked from their latest releases (Django pins, Celery worker setup, search, install path, license), why Papermerge is no longer a Django app since 3.3, a pip-install test of Mayan EDMS 4.12.2, and a standard-library script to re-check the dependency pins. Link it from the object-level permissions guide and the Paperless-ngx reading path on the projects page.
- Publish a tested Django Unfold admin setup guide: why listing `unfold` after `django.contrib.admin` leaves the admin empty with 404s, the Python 3.13 requirement since django-unfold 0.111, switching model admins and inlines, and re-registering User and Group with Unfold's forms. Tested on Django 5.2.20 and 6.1.4 with django-unfold 0.112.0. Link it from the reusable models guide.

## 2026-12-17

- Support provider-neutral external Postgres test runs via `make test-external-db`.
- Expand the Django secret key generator page: explain what `SECRET_KEY` protects (sessions, messages, password-reset tokens and signing) and that rotating it does not affect user passwords, add Django's own `get_random_secret_key()` command, shell quoting advice, and how `check --deploy` flags weak or `django-insecure-` keys (`security.W009`). Re-tested on Django 5.2.20 and 6.1.4.

## 2026-12-16

- Support Cloudflare R2 media uploads and separate public image URLs while retaining existing storage defaults.

- Rename the example app in the hosted Django MCP server guide to `account_mcp`, because the django-mcp-server package installs a `mcp_server` module that blocks `startapp mcp_server`, and add a section comparing the guide's FastMCP approach with that package, including its current `mcp` 2.x import failure. Re-tested on Django 5.2.20 and 6.1.4 with FastMCP 4.2.7.

## 2026-12-15

- Make the empty Django jobs board useful for job seekers: explain that listings stay up for 60 days, link the jobs RSS feed (now advertised to feed readers and dated per listing), and point visitors to projects built with Django to find teams using it.

## 2026-12-14

- Retitle the Django environment variables guide around django-environ and .env files, with a clearer description, and re-test its settings on Django 5.2.20.

## 2026-12-13

- Retarget the developer directory at teams hiring Django developers, with a clearer title, heading and description, a short guide to availability, engagement types and direct contact, and a link from the jobs board for visitors looking to hire.

## 2026-12-12

- Retitle the project directory around websites and apps built with Django, with a clearer heading, description and structured data, and update its sitemap date.

## 2026-12-11

- Correct source details in the Django object-level permissions guide: the Healthchecks read-write helper, Guardian grant cleanup, the Djass audit-log wording, the NetBox model link and Paperless-ngx's DRF permission class, and add a list-queryset example to the django-rules section.

- Publish a tested guide to Django object-level permissions comparing queryset scoping, django-rules and django-guardian, with links from the authentication and reusable-models guides.

- Retitle the basic Django setup guide around starting a Django project, add a tested venv and pip quick start that explains the startproject trailing dot, and re-test the Poetry walkthrough on Poetry 2.5.3 and Django 5.2.20.

## 2026-12-10

- Add a tested email-only login section to the Django user authentication guide and re-test it on django-allauth 65.23.1.

## 2026-12-09

- Retitle the GitHub login guide around django-allauth and re-test its setup steps on django-allauth 65.23.1.

## 2026-12-08

- Add a tested Cookiecutter Django generation section, including the psycopg build error, to the Django Cookiecutter guide.

- Shorten the Django Cookiecutter guide title so its page title is no longer cut off.

## 2026-12-07

- Update the Django MCP server guide to FastMCP 4.2.7 after re-testing its examples on Django 5.2 and 6.1.

## 2026-12-04

- Publish a tested guide to preserving the last successful Django CSV export.

## 2026-12-03

- Add a source-pinned Doccure booking walkthrough and link it from the project listing.

## 2026-11-29

- Link the Healthchecks listing to its official source repository and include it in open-source project discovery.

## 2026-11-27

- Publish a tested Django ORM guide to fixing inflated sums across related tables.

## 2026-11-25

### Fixed

- Fix resending the email verification link from the profile page.

## 2026-11-23

- Keep the job submission destination when a signed-out employer switches from login to signup.

## 2026-11-21

- Allow optional GitHub repository and Twitter/X links alongside the required project URL.

- Add a tested Django tutorial on enforcing one draft per user while keeping published versions.

- Queue URL-only project and free job submissions for review. Add Jobs to navigation and show more projects with compact logo cards.

## 2026-11-19

### Changed

- Link the allauth signup styling guide to the Django template formatter, with a local formatting option for private templates.

## 2026-11-17

### Fixed

- Keep curated project sitemap revision timestamps compatible with ordinary project timestamps when calculating the newest content date.

### Changed

- Connect the Pinry and Baby Buddy project listings to their existing source-code reading exercises, with direct section anchors and contextual click tracking. Preserve repository links, search snippets, and public-project access rules.

## 2026-11-06

### Changed

- Clarify the template formatter's distinction from Django's Python `format_html()` helper, with a tested escaping example and a direct documentation link.

## 2026-11-05

### Security

- Protect job submissions with hostname/action-validated Turnstile, shared-cache rate limits and a honeypot before saving records or queueing work. Preserve moderation and fail closed on verification/cache outages.
- Batch job-submission alerts into 10-minute count-only summaries so submitted payloads cannot flood admin notifications. Queue stable job IDs and save each valid form once.

### Changed

- Surface the existing guided Django source-code reading paths beside homepage project discovery, with a direct section link and contextual click tracking. Preserve project browsing, blog navigation, and the existing directory exercises.
- Keep the reading-path heading clear of the sticky header when following a direct section link.

## 2026-11-04

### Added
- Added a source-pinned Paperless-ngx reading path to the project directory, tracing checksum queries, configuration branches and duplicate-ingestion test assertions without requiring document uploads or deletion changes.

## 2026-11-03

### Fixed
- Correct the Django Cookiecutter tutorial’s invalid JSON, template/output paths and dependency setup, with tested generation checks and per-application secret configuration.

## 2026-11-02

### Fixed
- Preserve the Webpack guide’s `index.js`/`index.css` entry paths so its existing Stimulus continuation remains compatible.
- Correct the Webpack/Tailwind tutorial with a tested Tailwind 3 compatibility path, version-specific PostCSS setup and build/collectstatic verification.

## 2026-11-01

### Fixed
- Corrected the Django version-control guide with tested ignore, staging and tracked-file checks, credential-exposure guidance, and explicit migration/lockfile retention.

## 2026-10-30

### Added
- Added a pinned Healthchecks source-reading path to the project directory, tracing a failure ping through Django routes, view, model and test assertions. Existing reading paths and search metadata remain unchanged.

## 2026-10-29

### Changed

- Updated the allauth signup-styling tutorial with tested modern template overrides, escaped error rendering, configured routes and accessible field styling.

## 2026-10-28

### Fixed

- Corrected the GitHub authentication guide to preserve provider email-verification flags, use matching login/callback paths, and explain tested POST/CSRF, app configuration, and troubleshooting steps; linked it from the basic authentication walkthrough.

## 2026-10-27

### Changed
- Corrected the reusable-model tutorial to use the configured user model, explain UUID and timestamp limits, and provide a runnable abstract-model/partial-save regression example.

## 2026-10-24

### Fixed

- Keep the current project search and sort when switching to open-source matches, resetting pagination so relevant results are not skipped.

## 2026-10-23

### Fixed

- Corrected the environment-variable guide to preserve deployment settings over local .env values, with tested boolean parsing, required secrets, Git checks, and scoped production-safety guidance.

## 2026-10-22

### Fixed

- Replace unsafe migration-reset instructions in the custom-user guide with an additive profile example and a staged, data-preserving migration checklist.

## 2026-10-21

### Removed

- Disabled PostHog error tracking (browser and server exception capture). PostHog analytics, replay, and heatmaps are unchanged; errors continue to go to Sentry.

### Added

- Added two source-pinned code-reading paths to the project directory, connecting Pinry board filtering and Baby Buddy note views to their tests and project listings.

## 2026-10-19

### Added
- Connect the blog hub to the secret-key and template-formatting tools, with related environment-variable and pre-commit guides and contextual click tracking.

All notable changes to this project are documented by date, newest first.
Each `YYYY-MM-DD` heading groups all changes for that day by type, without
release versions or an Unreleased section. Historical dated entries retain
their recorded dates; previously undated entries use their Git history dates.

## 2026-10-18

### Fixed

- Corrected the pre-commit guide's Poetry 2 requirements export workflow with pinned plugin hooks, lock validation, runtime-only exports, and tested install/retry guidance.

## 2026-10-17

### Changed

- Added a one-click, non-sensitive Django example to the HTML formatter. Loading preserves existing input and waits for an explicit format action; success events distinguish example and custom input without collecting source code.

## 2026-10-16

### Fixed
- Replace the retired Poetry installer and obsolete setup commands in the basic Django tutorial with a versioned, reproducible Poetry 2/Django 5.2 walkthrough and a homepage test. Preserve the custom-user-before-migrations path.

## 2026-10-15

### Improved
- Add a tested Nginx routing example and proxy-path troubleshooting to the hosted Django/FastMCP guide, with explicit local-test and production boundaries.

## 2026-10-13

### Fixed
- Correct the hosted FastMCP tutorial’s async ORM handling and inactive-user API-key checks; add a reproducible version baseline and real-client verification steps.

## 2026-10-12

### Added

- Dedicated Listmonk newsletter signup with email confirmation, shared rate limiting, and recoverable delivery errors. Existing Buttondown subscribers and archive remain untouched.


### Improved
- Branded the Listmonk newsletter with the website’s cream-and-green editorial styling, Django logo, responsive email layout, and accessible unsubscribe links; versioned its template and maintenance guidance.
- Added contextual homepage links to the secret-key generator and Django template formatter, with clear use cases and a local option for private code. Projects, blog, and existing navigation retain their priority.

## 2026-10-11

### Improved
- Added tested Django-template examples, local djLint commands, server-processing guidance, and tutorial discovery to the HTML formatter.

### Fixed
- Restored the missing production djLint dependency so formatting changes templates instead of returning unchanged input as success.
- Suppressed formatter source diffs in server output and added bounded, neutral handling for failed or timed-out formatting.

## 2026-10-09

### Changed
- Added practical setup, local generation, and key-rotation guidance to the Django secret-key tool, and linked it from the environment variables tutorial.

## 2026-10-08

### Added
- Enabled IndexNow ownership verification and automatic public URL notifications after deployment and hourly, with retryable change/removal checkpoints and full sitemap timestamps.

### Changed
- Made open-source projects and practical guides easier to discover from the project directory, clarified source-code filter options, and added a short workflow for learning from a real project's code.

## 2026-10-07

### Fixed
- Corrected the authentication tutorial’s custom-user explanation, account URL wiring, allauth settings, migration guidance, and development command; replaced the weak-password walkthrough with validator-respecting instructions.

## 2026-10-06

### Changed
- Applied the selected Rubik headings and Nunito Sans body/UI typography across the app, using locally hosted variable fonts with bundled open-font licenses.
- Restored the original navbar logo, removed decorative eyebrow labels and repetitive homepage slogans/arrows, and made featured projects more visible with a green panel and clear badge.
- Redesigned the app with a cream-and-green editorial system, framed project screenshots, readable blog layouts, consistent forms, and responsive navigation focused on Projects and Blog.
- Simplified the homepage to projects, recent posts, and newsletter signup; moved jobs, tools, and the podcast archive to footer navigation while retaining existing URLs.
- Replaced floating advertisements with an in-flow labeled sponsor strip and the scripted webring panel with a simple directory link.
- Added server-rendered project and blog search, post-type filtering, clear reset controls, and result counts.
- Unified all published post categories under `/blog/`; redirected the legacy articles index to it and removed duplicate navigation and sitemap links.
- Unpublished the 12 owner-selected articles from public pages, RSS, and the sitemap while preserving their Markdown sources as drafts. Kept all 13 requested tutorials and the three unlisted monthly updates unchanged.

### Fixed
- Improved keyboard focus for code blocks and native like dialogs, corrected code contrast, and styled password-recovery screens consistently.
- Applied the public non-spam project boundary to homepage listings, removed the tablet navigation gap, and corrected project form label associations.
- Displayed the corrected article’s comparisons as readable lists in the existing Markdown renderer.
- Corrected the ContentTypes, signals, and query-expression article: document primary-key and integrity limits, use a swappable-user signal receiver, and distinguish F updates from Q predicates and transaction guarantees.

## 2026-10-05

### Changed
- Clarified the Django secret-key generator's search title and description, aligned its structured metadata, and recorded its content revision date in the sitemap. Tool behavior is unchanged.

## 2026-10-04

### Fixed
- Corrected the cursor guide’s unsupported named-cursor example, ORM window-function claim, and unverified import-speed benchmark; clarified backend and transaction limits with current Django references.

## 2026-10-03

### Fixed
- Maker profiles now link only to published, active, non-spam projects, preventing cards that lead visitors to unavailable listings.

## 2026-10-01

### Fixed
- Made the existing Django articles index discoverable from the Guides hub and shared Explore footer.

## 2026-09-30

### Fixed
- Corrected the frontend comparison's Built with Django stack, Next.js authentication, and Cookiecutter Django integration claims, with primary-source links.

## Types of changes

**Added** for new features.
**Changed** for changes in existing functionality.
**Deprecated** for soon-to-be removed features.
**Removed** for now removed features.
**Fixed** for any bug fixes.
**Security** in case of vulnerabilities.

## 2026-09-29

### Fixed

- Kept the power-features article's generic-relation explanation within narrow mobile screens.

- Corrected unsupported survey and benchmark claims in the Django power-features article, with documented trade-offs and runnable examples.

## 2026-09-28

### Fixed

- Applied analytics URL redaction recursively to SDK attribution and middleware paths, including account recovery URLs.
- Restored PostHog browser ingestion by preserving its public ingestion token; joined browser/server identities, reset identity after logout, and deduplicated retried Stripe analytics events.

### Added

- Added Web Vitals, form engagement and validation, scroll milestones, and project publication/screenshot failure analytics with masked replay, secret-safe URLs, and no exception-local capture.

### Changed

- Added numbered project pagination with nearby and end-page links, preserving active filters and page-specific canonicals while shortening discovery paths.

## 2026-09-27

### Fixed

- Repaired three article links to the existing GitHub authentication guide instead of nonexistent social-auth URLs.

## 2026-09-25

### Fixed

- Replaced the performance guide’s unsupported CDN benchmark and nonexistent study citation with official Django static-file deployment guidance.

## 2026-09-24

### Added

- Dry-run-first `cleanup_duplicate_project_domains` command with domain/keeper selection and non-deleting deactivation of legacy duplicates.

### Changed

- Reverted PR #120's domain-level project restrictions and cleanup command: shared hosts such as GitHub can contain distinct projects. Exact-URL uniqueness remains unchanged; no project records were cleaned up.
- Retired the domain-lock model while preserving applied migration history and its unused table for rolling-deployment compatibility.
- Moved all 28 blog posts into version-controlled Markdown with preserved URLs, dates, tags, and icons; blog pages, homepage guides, RSS, sitemap, and authenticated reads now use repository content.
- Retired database blog publishing: API writes return 405 and legacy admin records are read-only, with original data retained for rollback.
- Grouped the changelog by date instead of release version and updated contributor guidance to keep future entries date-based.

### Fixed

- Prevent duplicate project domains across submissions and URL edits, including URL variants and concurrent submissions, before notifications or scraping are queued.

## 2026-09-23

### Fixed

- Restored broken article links to the guides, project showcase, secret-key generator, and HTML formatter with permanent redirects to their existing pages.
- Excluded the sign-in-only project submission form from the public sitemap while preserving its login and submission flow.

## 2026-07-28

### Added

- Let signed-in project submitters update their linked listing metadata and screenshot.

## 2026-06-13

### Fixed

- Returned a signup form error instead of a server error when duplicate username submissions race validation.

## 2026-06-12

### Changed

- Rebuilt project likes to render counts from annotated project queries and use a single toggle request instead of per-card like API reads.

## 2026-06-11

### Fixed

- Reduced noisy Sentry errors when direct project HTML fetches are blocked but the Jina Reader fallback succeeds.

## 2026-05-26

### Added

- Restored production PostHog activation from the Built with Django public project key and added explicit checkout return/cancel analytics events for job, sponsored job, and Django Developers checkout flows.

### Changed

- Stopped capturing noisy project-like API requests in PostHog request analytics and session recording network logs while keeping explicit like/unlike events.

## 2026-05-25

### Changed

- Simplified the landing page by removing the hero showcase, proof strip, and quick-link card band.
- Expanded the home page project and guide sections to show six items and gave guides and jobs full-width sections.

### Fixed

- Made the bottom-right desktop ad use a solid surface instead of an opacity fade.

## 2025-12-08

### Added

- API endpoint to publish posts.
- Page to show all articles
- Proper DRF Auth
- RSS

## 2025-02-13

### Added

- Support for getting ip address of user and passing it to buttondown
- Support for logfire
- Version usage for buttondown
- Added admin command to unpublish projects
- Added Jina Reader API and Pydantic AI to programmatically analyze newly submitted project

### Changed

- better Logfire and Sentry support
- updated a bunch of libraries which cause a few failures. so fixed all of these.
- buttondown api version we are using

### Removed

- Usage of opentelemetry directly
- Kolo and Posthog Sentry middleware

## 2025-02-08

### Added

- Project search functionality with autocomplete
- Pagination for projects list page

### Fixed

- Visit Website button is correct vertically aligned.

## 2025-01-15

### Added

- Testimonials on Ad pagee

### Fixed

- Image width for Testimonial

## 2024-06-12

### Added

- Added a task to check if project is active.

## 2022-07-10

### Added

- Complete Redesign.
- Ability to comment on guides.

## 2022-04-07

### Added

- Ability to sort projects based on # of likes and comments.

## 2022-02-11

### Added

- Added a bunch of fields to users model.
- Added support for Django_q
- As a consequence added a feature where screenshot is added automatically
- Moved email notifications to background tasks

### Changed

- Only registered users can now submit projects.
- We will now slowly move away from the "Maker" model towards users being the makers.

### Removed

- Removed Support Button for now.

### Fixed

- Fixed the email that gets sent to me when someone submits a project.

## 2022-02-07

### Added

- Exit Intent Email Form

### Fixed

- Paid job posts show up first now
- Job posts more than 2 months old are now removed

## 2022-02-04

### Added

- Filter Field with "Is Open Search".
- Remote boolean and Timezone fields to Job Posts.
