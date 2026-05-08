# core/admin.py

from django.contrib import admin
from .models import Client, Vessel, CrewMember, ItineraryLeg, OperationRequest, Movement


@admin.register(OperationRequest)
class OperationRequestAdmin(admin.ModelAdmin):
    readonly_fields = ("lote_id", "created_at")
    list_display = ("lote_id", "client", "vessel", "status", "created_at")
    list_filter = ("status", "client", "vessel")
    search_fields = ("lote_id", "client__name", "vessel__name")


admin.site.register(Client)
admin.site.register(Vessel)
admin.site.register(CrewMember)
admin.site.register(ItineraryLeg)
admin.site.register(Movement)
