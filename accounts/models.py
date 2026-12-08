from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Custom user model per Chuochance Build Plan §5.

    Approved deviations:
      - Guest applications are not supported. Every applicant must register
        an account. Guest-token design from plan §4.7 / §7 is dropped.
      - Out-of-county is an Application attribute, not a user role.
      - Finance maker and finance approver are two roles, per plan §4.4 / §13
        (separation of duties).
    """

    class Role(models.TextChoices):
        APPLICANT = "applicant", "Applicant"
        INTAKE_REVIEWER = "intake_reviewer", "Intake reviewer"
        DECISION_MAKER = "decision_maker", "Decision maker / committee"
        PERIOD_MANAGER = "period_manager", "Period manager"
        AUDITOR = "auditor", "Auditor / read-only analyst"
        SYSTEM_ADMIN = "system_admin", "System administrator"
        SCHOOL_PRINCIPAL = "school_principal", "School principal"
        FINANCE_MAKER = "finance_maker", "Finance maker"
        FINANCE_APPROVER = "finance_approver", "Finance approver"

    role = models.CharField(
        max_length=32,
        choices=Role.choices,
        default=Role.APPLICANT,
        db_index=True,
        help_text="Role per Chuochance Build Plan §5.",
    )

    mfa_enabled = models.BooleanField(
        default=False,
        help_text="Whether MFA is required for this account (plan §4.6, §5).",
    )

    def __str__(self) -> str:
        return f"{self.username} ({self.get_role_display()})"