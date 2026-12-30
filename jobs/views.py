from html import unescape
from urllib.parse import urlencode, urlsplit, urlunsplit

import stripe
from django.contrib.auth.mixins import LoginRequiredMixin
from django.conf import settings
from django.db.models import Case, Q, When
from django.db.models.functions import Coalesce, Lower
from django.http import HttpResponse, HttpResponseRedirect
from django.template.defaultfilters import pluralize
from django.templatetags.static import static
from django.urls import reverse, reverse_lazy
from django.utils.html import strip_tags
from django.utils.text import Truncator
from django.views.generic import CreateView, DetailView, ListView, TemplateView
from django_q.tasks import async_task

from builtwithdjango.analytics import capture, capture_checkout_return
from builtwithdjango.stripe_client import get_stripe_price_id
from newsletter.views import NewsletterSignupForm

from .abuse import SubmissionProtectionUnavailable, submission_rate_exceeded
from .forms import PostJob
from .models import Job
from .structured_data import job_posting
from .tasks import notify_of_new_job
from .templatetags.markdown_extras import markdown


class AllJobListView(ListView):
    model = Job
    template_name = "jobs/all_jobs.html"
    paginate_by = 30

    def get_queryset(self):
        return Job.objects.filter(approved=True).order_by("-paid", "-created_datetime")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["newsletter_form"] = NewsletterSignupForm
        context["canonical_path"] = reverse("all_jobs")
        if context.get("page_obj") and context["page_obj"].number > 1:
            context["canonical_path"] = f"{reverse('all_jobs')}?page={context['page_obj'].number}"
        context["robots"] = "noindex,follow"

        return context


class JobListView(ListView):
    model = Job
    template_name = "jobs/all_jobs.html"

    sorts = {
        "grouped": ("By workplace", "-paid", "-created_datetime"),
        "newest": ("Newest first", "-created_datetime"),
        "oldest": ("Oldest first", "created_datetime"),
        "company": ("Company A–Z", Lower(Coalesce("company__name", "company_name"))),
        "title": ("Job title A–Z", Lower("title")),
    }

    def get_queryset(self):
        params = self.request.GET
        jobs = Job.objects.filter(approved=True, created_datetime__gte=Job.current_cutoff()).select_related("company")
        jobs = jobs.annotate(country=Case(When(remote=True, then="applicant_country"), default="office_country"))
        self.countries = list(jobs.exclude(country="").order_by("country").values_list("country", flat=True).distinct())
        self.query = params.get("q", "").strip()[:100]
        if self.query:
            jobs = jobs.filter(
                Q(title__icontains=self.query)
                | Q(company__name__icontains=self.query)
                | Q(company_name__icontains=self.query)
                | Q(location__icontains=self.query)
                | Q(country__icontains=self.query)
                | Q(office_city__icontains=self.query)
            )
        if params.get("work") in ("remote", "office"):
            jobs = jobs.filter(remote=params["work"] == "remote")
        if params.get("country") in self.countries:
            jobs = jobs.filter(country=params["country"])
        if params.get("type") in Job.EmploymentType.values:
            jobs = jobs.filter(employment_type=params["type"])
        self.sort = params.get("sort", "grouped")
        if self.sort not in self.sorts:
            self.sort = "grouped"
        return jobs.order_by(*self.sorts[self.sort][1:], "-pk")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["newsletter_form"] = NewsletterSignupForm

        jobs = list(context["object_list"])
        context["object_list"] = jobs
        # Featured jobs stay above the rest whichever group they belong to.
        unpaid = [job for job in jobs if not job.paid]
        remote = [job for job in unpaid if job.remote]
        office = [job for job in unpaid if not job.remote]
        groups = [
            ("featured", "Featured Django jobs", "", [job for job in jobs if job.paid]),
            (
                "remote",
                "Remote Django jobs",
                "Most remote roles still ask you to live in a certain country or time zone, so check the location.",
                remote,
            ),
            ("office", "Office and hybrid Django jobs", "", office),
        ]
        context["job_groups"] = [group for group in groups if group[3]]

        if self.sort != "grouped":
            context["job_groups"] = []
        context.update(
            board=True,
            countries=self.countries,
            types=Job.EmploymentType.choices,
            query=self.query,
            sorts={key: value[0] for key, value in self.sorts.items()},
            sort=self.sort,
            filtered=any(self.request.GET.get(k) for k in ("q", "work", "country", "type")),
        )
        if self.request.GET:
            context["robots"] = "noindex,follow"

        remote_count = sum(job.remote for job in jobs)
        if remote_count and remote_count < len(jobs):
            context["page_title"] = "Django Jobs: Remote, Hybrid and Office Roles"
        if jobs:
            context["page_description"] = (
                f"{len(jobs)} open job{pluralize(len(jobs))} for Django developers"
                f"{f', {remote_count} of them remote' if remote_count else ''}. "
                "See the company, location and requirements, then apply on the employer's site."
            )

        return context


class JobDetailView(DetailView):
    model = Job
    template_name = "jobs/job_detail.html"

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.is_staff:
            return queryset
        return queryset.filter(approved=True)

    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        capture_checkout_return(request, "sponsored_job")
        capture(
            request,
            "job viewed",
            properties={
                "job_id": self.object.id,
                "job_title": self.object.title,
                "job_slug": self.object.slug,
                "job_company_name": self.object.company.name if self.object.company else self.object.company_name,
                "job_paid": self.object.paid,
                "job_approved": self.object.approved,
                "job_source": self.object.source,
                "job_remote": self.object.remote,
                "job_has_salary": bool(self.object.min_yearly_salary or self.object.max_yearly_salary),
            },
            groups={"job": str(self.object.id)},
        )
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["newsletter_form"] = NewsletterSignupForm

        job = self.object
        parts = urlsplit(job.listing_url)
        tracking = urlencode({"utm_source": self.request.get_host(), "ref": self.request.get_host()})
        context["apply_url"] = urlunsplit(parts._replace(query="&".join(filter(None, (parts.query, tracking)))))
        if not job.is_active_listing:
            context["job_robots"] = "noindex,follow"
        title = f"{job.company.name if job.company else job.company_name}"
        description = job.title

        # Ensure the company_logo URL is absolute
        company_logo_url = ""

        try:
            if job.company_logo:
                company_logo_url = job.company_logo.url
                image_url = self.request.build_absolute_uri(company_logo_url)
            else:
                # Fallback to a default image if no company logo is available
                image_url = self.request.build_absolute_uri(static("vendors/images/logo.png"))
        except ValueError:
            image_url = self.request.build_absolute_uri(static("vendors/images/logo.png"))

        og_image_params = {
            "site": "x",
            "title": title,
            "subtitle": description,
            "image_url": image_url,
            "font": "helvetica",
            "style": "logo",
            "key": "dQrmHqDSY5",
        }
        og_image_url = f"https://osig.app/g?{urlencode(og_image_params)}"
        context["og_image"] = og_image_url
        context["company_logo_url"] = company_logo_url
        context["job_posting"] = job_posting(job, company_logo_url)
        place = f" {job.location}." if job.location else ""
        context["page_description"] = Truncator(
            f"{job.title} at {title}.{place} {unescape(strip_tags(markdown(job.description or '')))}".strip()
        ).chars(200)

        return context


class JobCreateView(LoginRequiredMixin, CreateView):
    login_url = "account_login"
    model = Job
    form_class = PostJob
    template_name = "jobs/post-job.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["job_turnstile_site_key"] = settings.JOB_TURNSTILE_SITE_KEY if settings.JOB_TURNSTILE_ENABLED else ""
        return context

    def post(self, request, *args, **kwargs):
        try:
            limited = submission_rate_exceeded(request)
        except SubmissionProtectionUnavailable:
            return HttpResponse("Job submissions are temporarily unavailable. Please try again shortly.", status=503)
        if limited:
            response = HttpResponse("Too many submission attempts. Please try again in 10 minutes.", status=429)
            response["Retry-After"] = str(settings.JOB_SUBMISSION_WINDOW)
            return response
        return super().post(request, *args, **kwargs)

    def get_success_url(self):
        return reverse("job_thank_you")

    def form_valid(self, form):
        form.instance.title = "Pending job listing"
        self.object = form.save()
        async_task(notify_of_new_job, self.object.pk)
        capture(
            self.request,
            "job posted",
            properties={"job_id": self.object.id},
            groups={"job": str(self.object.id)},
        )
        return HttpResponseRedirect(self.get_success_url())


class ThankYouView(TemplateView):
    template_name = "jobs/post-job-thank-you.html"

    def get(self, request, *args, **kwargs):
        capture_checkout_return(request, "job")
        return super().get(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["newsletter_form"] = NewsletterSignupForm

        return context


def sponsor_job_checkout_session(request, pk):
    """
    Create a Stripe checkout session for sponsoring an existing job posting.
    This is used when someone wants to sponsor a job that was already posted.
    """
    price_id = get_stripe_price_id("job")

    # Get the job to include in metadata
    job = Job.objects.get(pk=pk)

    checkout_session = stripe.checkout.Session.create(
        success_url=request.build_absolute_uri(reverse_lazy("job_thank_you")) + "?session_id={CHECKOUT_SESSION_ID}",
        cancel_url=request.build_absolute_uri(reverse("job_details", kwargs={"pk": job.pk, "slug": job.slug}))
        + "?status=failed",
        mode="payment",
        line_items=[
            {
                "quantity": 1,
                "price": price_id,
            }
        ],
        allow_promotion_codes=True,
        automatic_tax={"enabled": True},
        metadata={"pk": str(pk), "price_id": price_id},
    )

    capture(
        request,
        "job sponsor checkout started",
        properties={
            "job_id": job.id,
            "job_title": job.title,
            "job_company_name": job.company.name if job.company else job.company_name,
            "price_id": price_id,
            "stripe_checkout_session_id": checkout_session.id,
            "checkout_mode": "payment",
        },
        groups={"job": str(job.id)},
    )

    return HttpResponseRedirect(checkout_session.url, status=303)
