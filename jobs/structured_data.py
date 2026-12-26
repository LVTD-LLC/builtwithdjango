from pages.templatetags.seo import absolute_url, canonical_url

from .templatetags.markdown_extras import markdown


def job_posting(job, company_logo_url=""):
    """JobPosting data for Google's job search, or None when it would be invalid.

    Google needs the office country, or for remote roles the country applicants
    must live in. Without either, publish nothing. Expired jobs keep their data,
    because a past validThrough date is how Google learns they have closed.
    https://developers.google.com/search/docs/appearance/structured-data/job-posting
    """
    if not job.description:
        return None
    if not job.office_country and not (job.remote and job.applicant_country):
        return None

    organization = {
        "@type": "Organization",
        "name": job.company.name if job.company else job.company_name,
    }
    if job.company:
        organization["sameAs"] = job.company.url
    if company_logo_url:
        organization["logo"] = absolute_url({}, company_logo_url)

    data = {
        "@context": "https://schema.org",
        "@type": "JobPosting",
        "title": job.title,
        "description": str(markdown(job.description)),
        "datePosted": job.created_datetime.isoformat(),
        "validThrough": job.expires_at.isoformat(),
        "url": canonical_url({}, job.get_absolute_url()),
        "hiringOrganization": organization,
    }
    if job.employment_type:
        data["employmentType"] = job.employment_type
    if job.office_country:
        address = {
            "@type": "PostalAddress",
            "addressLocality": job.office_city,
            "addressRegion": job.office_region,
            "addressCountry": job.office_country,
        }
        data["jobLocation"] = {"@type": "Place", "address": {key: value for key, value in address.items() if value}}
    if job.remote:
        data["jobLocationType"] = "TELECOMMUTE"
        if job.applicant_country:
            data["applicantLocationRequirements"] = {"@type": "Country", "name": job.applicant_country}
    return data
