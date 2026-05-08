from django.urls import path
from django.contrib.auth.views import LoginView
from . import views
from .forms import LoginForm

urlpatterns = [
    path(
        "login/",
        LoginView.as_view(
            template_name="core/login.html",
            authentication_form=LoginForm,
        ),
        name="login",
    ),
    path("logout/", views.logout_view, name="logout"),
    path("operations/", views.operation_list, name="operation_list"),
    path("operations/create/", views.create_operation, name="create_operation"),
    path("operations/<str:lote_id>/", views.operation_detail, name="operation_detail"),
    path("operations/<str:lote_id>/status/edit/", views.edit_operation_status, name="edit_operation_status"),
    path("operations/<str:lote_id>/add-movement/", views.add_movement, name="add_movement"),
    path("operations/<str:lote_id>/movements/<int:movement_id>/edit/", views.edit_movement, name="edit_movement"),
    path("operations/<str:lote_id>/movements/<int:movement_id>/delete/", views.delete_movement, name="delete_movement"),
    path("operations/<str:lote_id>/crew/create/", views.create_crew_member, name="create_crew_member"),
    path("clients/", views.client_list, name="client_list"),
    path("clients/create/", views.create_client, name="create_client"),
    path("clients/<int:client_id>/edit/", views.edit_client, name="edit_client"),
    path("clients/<int:client_id>/delete/", views.delete_client, name="delete_client"),
    path("vessels/", views.vessel_list, name="vessel_list"),
    path("vessels/create/", views.create_vessel, name="create_vessel"),
    path("vessels/<int:vessel_id>/edit/", views.edit_vessel, name="edit_vessel"),
    path("vessels/<int:vessel_id>/delete/", views.delete_vessel, name="delete_vessel"),
    path("terminals/", views.terminal_list, name="terminal_list"),
    path("terminals/create/", views.create_terminal, name="create_terminal"),
    path("terminals/<int:terminal_id>/edit/", views.edit_terminal, name="edit_terminal"),
    path("terminals/<int:terminal_id>/delete/", views.delete_terminal, name="delete_terminal"),
    path("crew/", views.crew_list, name="crew_list"),
    path("crew/create/", views.create_crew, name="create_crew"),
    path("crew/<int:crew_id>/edit/", views.edit_crew, name="edit_crew"),
    path("crew/<int:crew_id>/delete/", views.delete_crew, name="delete_crew"),
    path("flights/", views.flight_list, name="flight_list"),
    path("flights/create/", views.create_flight, name="create_flight"),
    path("flights/<int:flight_id>/edit/", views.edit_flight, name="edit_flight"),
    path("flights/<int:flight_id>/delete/", views.delete_flight, name="delete_flight"),

]
