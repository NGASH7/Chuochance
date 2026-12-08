import uuid

from django.conf import settings
from django.db import models


class NakuruCountySchool(models.Model):
    """
    Managed directory of Nakuru County schools (plan §4.6, §4.7, §7).
    Duplicate check before activation is enforced in the admin/service layer.
    """

    name = models.CharField(max_length=255, unique=True)
    school_code = models.CharField(max_length=64, blank=True, db_index=True)
    location = models.CharField(max_length=255, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Nakuru County school"
        verbose_name_plural = "Nakuru County schools"

    def __str__(self) -> str:
        return self.name


class PrincipalSchoolAssignment(models.Model):
    """
    Explicit principal-to-school assignment (plan §4.6 item 15, §7).
    A principal sees only students for schools they are actively assigned to.
    Revocation is recorded, not deleted.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="principal_assignments",
        limit_choices_to={"role": "school_principal"},
    )
    school = models.ForeignKey(
        NakuruCountySchool,
        on_delete=models.PROTECT,
        related_name="principal_assignments",
    )
    is_active = models.BooleanField(default=True)
    assigned_at = models.DateTimeField(auto_now_add=True)
    revoked_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "school"],
                condition=models.Q(is_active=True),
                name="unique_active_principal_school",
            ),
        ]
        ordering = ["school__name", "user__username"]

    def __str__(self) -> str:
        return f"{self.user} -> {self.school} (active={self.is_active})"


class ApplicationPeriod(models.Model):
    """
    A funding period (plan §4.1, §7). Configuration is versioned and auditable.
    Workflow states are intentionally NOT stored here; period lifecycle is
    draft -> reviewed -> open -> closed -> archived, enforced by service layer.
    """

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        REVIEWED = "reviewed", "Reviewed"
        OPEN = "open", "Open"
        CLOSED = "closed", "Closed"
        ARCHIVED = "archived", "Archived"

    name = models.CharField(max_length=255, unique=True)
    opens_at = models.DateTimeField()
    closes_at = models.DateTimeField()
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.DRAFT,
        db_index=True,
    )
    budget_total = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    notes = models.TextField(blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="periods_created",
        limit_choices_to={"role__in": ["period_manager", "system_admin"]},
    )
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="periods_reviewed",
        limit_choices_to={"role__in": ["period_manager", "system_admin"]},
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-opens_at"]
        constraints = [
            models.CheckConstraint(
                check=models.Q(closes_at__gt=models.F("opens_at")),
                name="period_closes_after_opens",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.name} [{self.status}]"

class ExternalSchoolDetails(models.Model):
    """
    Applicant-provided details for a school outside Nakuru County (plan §4.7).
    Never treated as a trusted directory record (plan §7). Staff verify it.
    """

    institution_name = models.CharField(max_length=255)
    county = models.CharField(max_length=128)
    location = models.CharField(max_length=255, blank=True)
    education_level = models.CharField(max_length=64, blank=True)
    admission_number = models.CharField(max_length=64, blank=True)
    is_staff_verified = models.BooleanField(default=False)
    verified_at = models.DateTimeField(null=True, blank=True)
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="external_schools_verified",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.institution_name} ({self.county})"


class ResidencyVerification(models.Model):
    """
    Staff-recorded Nakuru County residency check (plan §4.7, §7).
    Exact accepted evidence is a discovery decision; evidence_type is free text
    for now and will be tightened once policy approves the document list.
    """

    class Outcome(models.TextChoices):
        PENDING = "pending", "Pending"
        VERIFIED = "verified", "Verified"
        REJECTED = "rejected", "Rejected"

    applicant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="residency_verifications",
        limit_choices_to={"role": "applicant"},
    )
    evidence_type = models.CharField(max_length=128)
    evidence_reference = models.CharField(max_length=255, blank=True)
    outcome = models.CharField(
        max_length=16,
        choices=Outcome.choices,
        default=Outcome.PENDING,
        db_index=True,
    )
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="residency_checks_done",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"Residency[{self.applicant}] {self.outcome}"


class Application(models.Model):
    """
    A single bursary application for one period by one registered applicant
    (plan §4.2, §7). Every applicant must have a User account; guest/token-only
    submissions are not supported (approved deviation).

    Residency rule (approved): every applicant must be a Nakuru County
    resident. Study location is independent and is captured by school_path.
    """

    class SchoolPath(models.TextChoices):
        NAKURU_COUNTY = "nakuru_county", "Nakuru County school"
        OUT_OF_COUNTY = "out_of_county", "School outside Nakuru County"

    class WorkflowState(models.TextChoices):
        DRAFT = "draft", "Draft"
        SUBMITTED = "submitted", "Submitted"
        COMPLETENESS_REVIEW = "completeness_review", "Completeness review"
        UNDER_REVIEW = "under_review", "Under review"
        DECISION_PENDING = "decision_pending", "Decision pending"
        DECIDED = "decided", "Decided"
        ARCHIVED = "archived", "Archived"

    class Outcome(models.TextChoices):
        PENDING = "pending", "Pending"
        AWARDED = "awarded", "Awarded"
        NOT_AWARDED = "not_awarded", "Not awarded"
        WAITLISTED = "waitlisted", "Waitlisted"
        WITHDRAWN = "withdrawn", "Withdrawn"

    applicant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="applications",
        limit_choices_to={"role": "applicant"},
    )
    period = models.ForeignKey(
        ApplicationPeriod,
        on_delete=models.PROTECT,
        related_name="applications",
    )
    school_path = models.CharField(
        max_length=32,
        choices=SchoolPath.choices,
        db_index=True,
    )
    nakuru_school = models.ForeignKey(
        NakuruCountySchool,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="applications",
    )
    external_school = models.ForeignKey(
        ExternalSchoolDetails,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="applications",
    )
    residency_verification = models.ForeignKey(
        ResidencyVerification,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="applications",
    )
    education_level = models.CharField(max_length=64, blank=True)
    admission_number = models.CharField(max_length=64, blank=True)

    workflow_state = models.CharField(
        max_length=32,
        choices=WorkflowState.choices,
        default=WorkflowState.DRAFT,
        db_index=True,
    )
    outcome = models.CharField(
        max_length=16,
        choices=Outcome.choices,
        default=Outcome.PENDING,
        db_index=True,
    )

    submitted_at = models.DateTimeField(null=True, blank=True)
    reference = models.CharField(max_length=64, unique=True, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            # One application per applicant per period (approved residency rule
            # + registration-only rule; revisit if multiple submissions per
            # period are later approved).
            models.UniqueConstraint(
                fields=["applicant", "period"],
                name="unique_application_per_applicant_period",
            ),
            # school_path='nakuru_county' <=> nakuru_school IS NOT NULL AND
            # external_school IS NULL.
            models.CheckConstraint(
                check=(
                    models.Q(school_path="nakuru_county",
                             nakuru_school__isnull=False,
                             external_school__isnull=True)
                    | models.Q(school_path="out_of_county",
                               nakuru_school__isnull=True,
                               external_school__isnull=False)
                ),
                name="application_school_path_consistent",
            ),
        ]

    def __str__(self) -> str:
        return f"App[{self.pk}] {self.applicant} {self.period}"

class ApplicationDocument(models.Model):
    """
    Private applicant upload (plan §4.2 step 6, §6, §7, §8).
    Stored under PRIVATE_MEDIA_ROOT; filename generated (uuid), never trusted
    from the client; original name kept for display only.
    """

    class DocumentType(models.TextChoices):
        NATIONAL_ID = "national_id", "National ID"
        RESIDENCY_EVIDENCE = "residency_evidence", "Residency evidence"
        SCHOOL_ADMISSION_LETTER = "school_admission_letter", "School admission letter"
        FEE_STATEMENT = "fee_statement", "Fee statement"
        GUARDIAN_ID = "guardian_id", "Guardian ID"
        OTHER = "other", "Other"

    def upload_to(instance, filename: str) -> str:
        ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else "bin"
        return f"applications/{instance.application_id}/{uuid.uuid4().hex}.{ext}"

    application = models.ForeignKey(
        Application,
        on_delete=models.CASCADE,
        related_name="documents",
    )
    document_type = models.CharField(
        max_length=32,
        choices=DocumentType.choices,
        db_index=True,
    )
    file = models.FileField(upload_to=upload_to, storage=settings.PRIVATE_STORAGE)
    original_name = models.CharField(max_length=255)
    content_type = models.CharField(max_length=128, blank=True)
    size_bytes = models.PositiveBigIntegerField(default=0)

    scan_status = models.CharField(
        max_length=16,
        choices=[("pending", "Pending"), ("clean", "Clean"), ("infected", "Infected")],
        default="pending",
        db_index=True,
    )
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="documents_uploaded",
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]

    def __str__(self) -> str:
        return f"{self.get_document_type_display()} for App[{self.application_id}]"


class AuditEvent(models.Model):
    """
    Append-only audit record (plan §7 "AuditEvent", §8 audit trails).
    Only inserted, never updated or deleted by application code.
    """

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="audit_events",
    )
    action = models.CharField(max_length=64, db_index=True)
    target_model = models.CharField(max_length=64, blank=True)
    target_id = models.CharField(max_length=64, blank=True)
    detail = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=512, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["target_model", "target_id"])]

    def __str__(self) -> str:
        return f"{self.created_at:%Y-%m-%d %H:%M} {self.action}"        