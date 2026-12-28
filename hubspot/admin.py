from django.contrib import admin
from django_scopes import scopes_disabled
from eventyay.base.models import Event

from .models import (
    AuditLog,
    HubSpotEventSettings,
    HubSpotFieldMapping,
    HubSpotOAuthToken,
    HubSpotObjectMapping,
    ObjectTypeMapping,
    OrganizerDefaultFieldMapping,
    OrganizerDefaultObjectTypeMapping,
    SyncLog,
)
from .services import check_and_clear_mapping_conflict


@admin.register(HubSpotEventSettings)
class HubSpotEventSettingsAdmin(admin.ModelAdmin):
    list_display = (
        "event",
        "sync_enabled",
        "sync_contacts",
        "sync_deals",
        "created_at",
        "updated_at",
    )
    list_filter = ("event__organizer", "sync_enabled", "sync_contacts", "sync_deals")
    search_fields = ("event__name", "deal_pipeline", "deal_stage")
    readonly_fields = ("created_at", "updated_at")


@admin.register(HubSpotObjectMapping)
class HubSpotObjectMappingAdmin(admin.ModelAdmin):
    list_display = (
        "event",
        "content_type",
        "object_id",
        "hubspot_object_type",
        "hubspot_object_id",
        "last_synced_at",
        "created_at",
    )
    list_filter = ("event__organizer", "content_type", "hubspot_object_type")
    search_fields = ("event__name", "object_id", "hubspot_object_id")
    readonly_fields = ("created_at",)


@admin.register(HubSpotFieldMapping)
class HubSpotFieldMappingAdmin(admin.ModelAdmin):
    list_display = (
        "event",
        "content_type",
        "eventyay_field",
        "hubspot_object_type",
        "hubspot_property",
        "is_active",
        "created_at",
        "updated_at",
    )
    list_filter = (
        "event__organizer",
        "content_type",
        "hubspot_object_type",
        "is_active",
    )
    search_fields = ("event__name", "eventyay_field", "hubspot_property")
    readonly_fields = ("created_at", "updated_at")

    def save_model(self, request, obj, form, change):
        previous_event_id = None
        if change and obj.pk:
            with scopes_disabled():
                previous_event_id = (
                    HubSpotFieldMapping.objects.filter(pk=obj.pk).values_list("event_id", flat=True).first()
                )
        super().save_model(request, obj, form, change)
        # Admin edits bypass the mapping form, so refresh the conflict flag here.
        check_and_clear_mapping_conflict(obj.event)
        if previous_event_id and previous_event_id != obj.event_id:
            with scopes_disabled():
                previous_event = Event.objects.filter(pk=previous_event_id).first()
            if previous_event is not None:
                check_and_clear_mapping_conflict(previous_event)

    def delete_model(self, request, obj):
        event = obj.event
        super().delete_model(request, obj)
        check_and_clear_mapping_conflict(event)

    def delete_queryset(self, request, queryset):
        events = {mapping.event for mapping in queryset.select_related("event")}
        super().delete_queryset(request, queryset)
        for event in events:
            check_and_clear_mapping_conflict(event)


@admin.register(SyncLog)
class SyncLogAdmin(admin.ModelAdmin):
    list_display = (
        "event",
        "action",
        "direction",
        "status",
        "created_at",
    )
    list_filter = ("event__organizer", "action", "direction", "status")
    search_fields = ("event__name",)
    readonly_fields = (
        "event",
        "object_mapping",
        "action",
        "direction",
        "status",
        "detail",
        "created_at",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(HubSpotOAuthToken)
class HubSpotOAuthTokenAdmin(admin.ModelAdmin):
    list_display = (
        "event",
        "hub_id",
        "token_type",
        "expires_at",
        "created_at",
        "updated_at",
    )
    list_filter = ("event__organizer", "token_type")
    search_fields = ("event__name", "hub_id")
    readonly_fields = ("created_at", "updated_at")
    exclude = ("_access_token", "_refresh_token")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("organizer", "event", "action", "ip_address", "created_at")
    list_filter = ("action", "organizer")
    search_fields = ("organizer__name", "event__name")
    readonly_fields = (
        "organizer",
        "event",
        "action",
        "ip_address",
        "created_at",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(ObjectTypeMapping)
class ObjectTypeMappingAdmin(admin.ModelAdmin):
    list_display = (
        "event",
        "eventyay_object_type",
        "hubspot_object_type",
        "created_at",
    )
    list_filter = ("event__organizer", "eventyay_object_type", "hubspot_object_type")
    search_fields = ("event__name",)
    readonly_fields = ("created_at", "updated_at")


@admin.register(OrganizerDefaultObjectTypeMapping)
class OrganizerDefaultObjectTypeMappingAdmin(admin.ModelAdmin):
    list_display = (
        "organizer",
        "eventyay_object_type",
        "hubspot_object_type",
        "created_at",
    )
    list_filter = ("organizer", "eventyay_object_type", "hubspot_object_type")
    search_fields = ("organizer__name",)
    readonly_fields = ("created_at", "updated_at")


@admin.register(OrganizerDefaultFieldMapping)
class OrganizerDefaultFieldMappingAdmin(admin.ModelAdmin):
    list_display = (
        "object_type_mapping",
        "eventyay_field",
        "hubspot_property",
        "sync_mode",
        "is_active",
        "created_at",
    )
    list_filter = (
        "object_type_mapping__organizer",
        "object_type_mapping__hubspot_object_type",
        "is_active",
        "sync_mode",
    )
    search_fields = ("eventyay_field", "hubspot_property")
    readonly_fields = ("created_at", "updated_at")
