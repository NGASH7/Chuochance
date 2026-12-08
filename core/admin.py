from django.contrib import admin

from .models import (
    Application,
    ApplicationDocument,
    ApplicationPeriod,
    AuditEvent,
    ExternalSchoolDetails,
    NakuruCountySchool,
    PrincipalSchoolAssignment,
    ResidencyVerification,
)


@admin.register(NakuruCountySchool)
class NakuruCountySchoolAdmin(admin.ModelAdmin):
    list_display = ("name", "school_code", "location", "is_active", "created_at")
    list_filter = ("is_active",)
    search_fields = ("name", "school_code", "location")
    ordering = ("name",)


@admin.register(PrincipalSchoolAssignment)
class PrincipalSchoolAssignmentAdmin(admin.ModelAdmin):
    list_display = ("user", "school", "is_active", "assigned_at", "revoked_at")
    list_filter = ("is_active", "school")
    search_fields = ("user__username", "user__email", "school__name")
    autocomplete_fields = ("user", "school")


@admin.register(ApplicationPeriod)
class ApplicationPeriodAdmin(admin.ModelAdmin):
    list_display = ("name", "status", "opens_at", "closes_at", "budget_total", "created_by", "reviewed_by")
    list_filter = ("status",)
    search_fields = ("name",)
    readonly_fields = ("created_at", "updated_at")
    fieldsets = (
        (None, {"fields": ("name", "status", "opens_at", "closes_at", "budget_total", "notes")}),
        ("Governance", {"fields": ("created_by", "reviewed_by")}),
        ("Timestamps", {"fields": ("created_at", "updated_at")}),
    )


@admin.register(ExternalSchoolDetails)
class ExternalSchoolDetailsAdmin(admin.ModelAdmin):
    list_display = ("institution_name", "county", "is_staff_verified", "verified_by", "verified_at")
    list_filter = ("is_staff_verified", "county")
    search_fields = ("institution_name", "county", "admission_number")


@admin.register(ResidencyVerification)
class ResidencyVerificationAdmin(admin.ModelAdmin):
    list_display = ("applicant", "evidence_type", "outcome", "reviewer", "reviewed_at")
    list_filter = ("outcome",)
    search_fields = ("applicant__username", "applicant__email", "evidence_reference")
    autocomplete_fields = ("applicant", "reviewer")


class ApplicationDocumentInline(admin.TabularInline):
    model = ApplicationDocument
    extra = 0
    readonly_fields = ("original_name", "content_type", "size_bytes", "scan_status", "uploaded_by", "uploaded_at")
    can_delete = False


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = (
        "reference",
        "applicant",
        "period",
        "school_path",
        "workflow_state",
        "outcome",
        "submitted_at",
    )
    list_filter = ("period", "school_path", "workflow_state", "outcome")
    search_fields = ("reference", "applicant__username", "applicant__email", "admission_number")
    autocomplete_fields = ("applicant", "period", "nakuru_school", "external_school", "residency_verification")
    readonly_fields = ("reference", "submitted_at", "created_at", "updated_at")
    inlines = [ApplicationDocumentInline]
    fieldsets = (
        ("Identity", {"fields": ("applicant", "period", "reference")}),
        ("School", {"fields": ("school_path", "nakuru_school", "external_school", "admission_number", "education_level")}),
        ("Residency", {"fields": ("residency_verification",)}),
        ("Workflow", {"fields": ("workflow_state", "outcome", "submitted_at")}),
        ("Timestamps", {"fields": ("created_at", "updated_at")}),
    )


@admin.register(ApplicationDocument)
class ApplicationDocumentAdmin(admin.ModelAdmin):
    list_display = ("application", "document_type", "original_name", "scan_status", "uploaded_by", "uploaded_at")
    list_filter = ("document_type", "scan_status")
    search_fields = ("application__reference", "original_name")


@admin.register(AuditEvent)
class AuditEventAdmin(admin.ModelAdmin):
    list_display = ("created_at", "action", "actor", "target_model", "target_id")
    list_filter = ("action", "target_model")
    search_fields = ("action", "target_model", "target_id", "actor__username")
    readonly_fields = (
        "actor", "action", "target_model", "target_id", "detail",
        "ip_address", "user_agent", "created_at",
    )
    # Append-only: no add, no change, no delete from the admin.
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False