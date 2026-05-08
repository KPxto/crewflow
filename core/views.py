from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import render, get_object_or_404, redirect
from .models import Client, CrewMember, Flight, Movement, OperationRequest, Terminal, Vessel
from .forms import (
    ClientForm,
    FlightForm,
    MovementForm,
    CrewMemberForm,
    OperationRequestForm,
    OperationStatusForm,
    TerminalForm,
    VesselForm,
)


NEXT_URL_NAMES = {
    "create_operation",
    "client_list",
    "vessel_list",
    "crew_list",
    "flight_list",
    "terminal_list",
}


def get_next_url_name(request):
    return request.POST.get("next") or request.GET.get("next")


def get_allowed_next_url_name(request):
    next_url_name = get_next_url_name(request)

    if next_url_name in NEXT_URL_NAMES:
        return next_url_name

    return None


def redirect_after_save(request, default_url_name):
    next_url_name = get_allowed_next_url_name(request)

    if next_url_name:
        return redirect(next_url_name)

    return redirect(default_url_name)


def is_operation_locked(operation):
    return operation.status in {
        OperationRequest.Status.COMPLETED,
        OperationRequest.Status.CANCELLED,
    }


@login_required
def operation_list(request):
    selected_status = request.GET.get("status", "").strip()
    operations = OperationRequest.objects.select_related(
        "client",
        "vessel",
        "terminal"
    ).annotate(
        crew_count=Count("movements")
    ).order_by("-created_at")

    valid_statuses = {
        status_value
        for status_value, status_label in OperationRequest.Status.choices
    }

    if selected_status in valid_statuses:
        operations = operations.filter(status=selected_status)

    return render(
        request,
        "core/operation_list.html",
        {
            "operations": operations,
            "selected_status": selected_status,
            "status_choices": OperationRequest.Status.choices,
        }
    )


@login_required
def operation_detail(request, lote_id):
    operation = get_object_or_404(
        OperationRequest.objects.select_related("client", "vessel", "terminal"),
        lote_id=lote_id
    )

    movements = operation.movements.select_related(
        "crew_member",
        "flight"
    )

    return render(
        request,
        "core/operation_detail.html",
        {
            "operation": operation,
            "movements": movements,
            "operation_locked": is_operation_locked(operation),
        }
    )


@login_required
def add_movement(request, lote_id):
    operation = get_object_or_404(
        OperationRequest,
        lote_id=lote_id
    )

    if is_operation_locked(operation):
        return redirect("operation_detail", lote_id=operation.lote_id)

    if request.method == "POST":
        form = MovementForm(request.POST)

        if form.is_valid():
            movement = form.save(commit=False)
            movement.operation = operation
            movement.save()

            return redirect("operation_detail", lote_id=operation.lote_id)

    else:
        form = MovementForm()

    return render(
        request,
        "core/add_movement.html",
        {
            "form": form,
            "operation": operation,
        }
    )


@login_required
def edit_movement(request, lote_id, movement_id):
    # Garante que a movimentação editada pertence ao lote aberto na tela.
    operation = get_object_or_404(
        OperationRequest,
        lote_id=lote_id
    )
    movement = get_object_or_404(
        Movement,
        id=movement_id,
        operation=operation
    )

    if is_operation_locked(operation):
        return redirect("operation_detail", lote_id=operation.lote_id)

    if request.method == "POST":
        form = MovementForm(request.POST, instance=movement)

        if form.is_valid():
            form.save()
            return redirect("operation_detail", lote_id=operation.lote_id)

    else:
        form = MovementForm(instance=movement)

    return render(
        request,
        "core/edit_movement.html",
        {
            "form": form,
            "operation": operation,
            "movement": movement,
        }
    )


@login_required
def delete_movement(request, lote_id, movement_id):
    operation = get_object_or_404(
        OperationRequest,
        lote_id=lote_id
    )
    movement = get_object_or_404(
        Movement,
        id=movement_id,
        operation=operation
    )

    if is_operation_locked(operation):
        return redirect("operation_detail", lote_id=operation.lote_id)

    if request.method == "POST":
        movement.delete()
        return redirect("operation_detail", lote_id=operation.lote_id)

    return render(
        request,
        "core/confirm_delete_movement.html",
        {
            "operation": operation,
            "movement": movement,
        }
    )



@login_required
def create_crew_member(request, lote_id):
    operation = get_object_or_404(
        OperationRequest,
        lote_id=lote_id
    )

    if is_operation_locked(operation):
        return redirect("operation_detail", lote_id=operation.lote_id)

    if request.method == "POST":
        form = CrewMemberForm(request.POST)

        if form.is_valid():
            form.save()

            return redirect(
                "add_movement",
                lote_id=operation.lote_id
            )

    else:
        form = CrewMemberForm()

    return render(
        request,
        "core/create_crew.html",
        {
            "form": form,
            "operation": operation,
        }
    )


@login_required
def create_operation(request):
    if request.method == "POST":
        form = OperationRequestForm(request.POST)

        if form.is_valid():
            operation = form.save()
            return redirect("operation_detail", lote_id=operation.lote_id)

    else:
        form = OperationRequestForm()

    return render(
        request,
        "core/create_operation.html",
        {"form": form}
    )


@login_required
def edit_operation_status(request, lote_id):
    operation = get_object_or_404(
        OperationRequest,
        lote_id=lote_id
    )

    if is_operation_locked(operation):
        return redirect("operation_detail", lote_id=operation.lote_id)

    if request.method == "POST":
        form = OperationStatusForm(request.POST, instance=operation)

        if form.is_valid():
            form.save()
            return redirect("operation_detail", lote_id=operation.lote_id)

    else:
        form = OperationStatusForm(instance=operation)

    return render(
        request,
        "core/edit_operation_status.html",
        {
            "form": form,
            "operation": operation,
        }
    )


@login_required
def create_client(request):
    next_url_name = get_allowed_next_url_name(request)

    if request.method == "POST":
        form = ClientForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect_after_save(request, "client_list")

    else:
        form = ClientForm()

    return render(
        request,
        "core/registry_form.html",
        {
            "form": form,
            "page_kicker": "Clientes",
            "page_title": "Novo cliente",
            "page_subtitle": "Cadastre o cliente para usar nos atendimentos.",
            "cancel_url_name": next_url_name or "client_list",
            "next_url_name": next_url_name,
        }
    )


@login_required
def create_vessel(request):
    next_url_name = get_allowed_next_url_name(request)

    if request.method == "POST":
        form = VesselForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect_after_save(request, "vessel_list")

    else:
        form = VesselForm()

    return render(
        request,
        "core/registry_form.html",
        {
            "form": form,
            "page_kicker": "Navios",
            "page_title": "Novo navio",
            "page_subtitle": "Cadastre o navio para usar nos atendimentos.",
            "cancel_url_name": next_url_name or "vessel_list",
            "next_url_name": next_url_name,
        }
    )


@login_required
def client_list(request):
    clients = Client.objects.order_by("name")

    return render(
        request,
        "core/client_list.html",
        {"clients": clients}
    )


@login_required
def edit_client(request, client_id):
    client = get_object_or_404(Client, id=client_id)

    if request.method == "POST":
        form = ClientForm(request.POST, instance=client)

        if form.is_valid():
            form.save()
            return redirect("client_list")

    else:
        form = ClientForm(instance=client)

    return render(
        request,
        "core/registry_form.html",
        {
            "form": form,
            "page_kicker": "Clientes",
            "page_title": "Editar cliente",
            "page_subtitle": client.name,
            "cancel_url_name": "client_list",
        }
    )


@login_required
def delete_client(request, client_id):
    client = get_object_or_404(Client, id=client_id)

    if request.method == "POST":
        client.delete()
        return redirect("client_list")

    return render(
        request,
        "core/confirm_delete.html",
        {
            "object_type": "cliente",
            "object_name": client.name,
            "cancel_url_name": "client_list",
            "warning": "Excluir um cliente também remove os atendimentos vinculados a ele.",
        }
    )


@login_required
def vessel_list(request):
    query = request.GET.get("q", "").strip()
    vessels = Vessel.objects.order_by("name")

    if query:
        vessels = vessels.filter(
            Q(name__icontains=query) |
            Q(imo__icontains=query)
        )

    return render(
        request,
        "core/vessel_list.html",
        {
            "vessels": vessels,
            "query": query,
        }
    )


@login_required
def edit_vessel(request, vessel_id):
    vessel = get_object_or_404(Vessel, id=vessel_id)

    if request.method == "POST":
        form = VesselForm(request.POST, instance=vessel)

        if form.is_valid():
            form.save()
            return redirect("vessel_list")

    else:
        form = VesselForm(instance=vessel)

    return render(
        request,
        "core/registry_form.html",
        {
            "form": form,
            "page_kicker": "Navios",
            "page_title": "Editar navio",
            "page_subtitle": vessel.name,
            "cancel_url_name": "vessel_list",
        }
    )


@login_required
def delete_vessel(request, vessel_id):
    vessel = get_object_or_404(Vessel, id=vessel_id)

    if request.method == "POST":
        vessel.delete()
        return redirect("vessel_list")

    return render(
        request,
        "core/confirm_delete.html",
        {
            "object_type": "navio",
            "object_name": vessel.name,
            "cancel_url_name": "vessel_list",
            "warning": "Excluir um navio também remove os atendimentos vinculados a ele.",
        }
    )


@login_required
def terminal_list(request):
    terminals = Terminal.objects.order_by("state", "name")

    return render(
        request,
        "core/terminal_list.html",
        {"terminals": terminals}
    )


@login_required
def create_terminal(request):
    if request.method == "POST":
        form = TerminalForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("terminal_list")

    else:
        form = TerminalForm()

    return render(
        request,
        "core/registry_form.html",
        {
            "form": form,
            "page_kicker": "Terminais",
            "page_title": "Novo terminal",
            "page_subtitle": "Cadastre terminais atendidos pela operação.",
            "cancel_url_name": "terminal_list",
        }
    )


@login_required
def edit_terminal(request, terminal_id):
    terminal = get_object_or_404(Terminal, id=terminal_id)

    if request.method == "POST":
        form = TerminalForm(request.POST, instance=terminal)

        if form.is_valid():
            form.save()
            return redirect("terminal_list")

    else:
        form = TerminalForm(instance=terminal)

    return render(
        request,
        "core/registry_form.html",
        {
            "form": form,
            "page_kicker": "Terminais",
            "page_title": "Editar terminal",
            "page_subtitle": str(terminal),
            "cancel_url_name": "terminal_list",
        }
    )


@login_required
def delete_terminal(request, terminal_id):
    terminal = get_object_or_404(Terminal, id=terminal_id)

    if request.method == "POST":
        terminal.delete()
        return redirect("terminal_list")

    return render(
        request,
        "core/confirm_delete.html",
        {
            "object_type": "terminal",
            "object_name": str(terminal),
            "cancel_url_name": "terminal_list",
            "warning": "Excluir um terminal remove este registro da lista de terminais atendidos.",
        }
    )


@login_required
def crew_list(request):
    query = request.GET.get("q", "").strip()
    crew_members = CrewMember.objects.order_by("name")

    if query:
        crew_members = crew_members.filter(
            Q(name__icontains=query) |
            Q(passport_number__icontains=query)
        )

    return render(
        request,
        "core/crew_list.html",
        {
            "crew_members": crew_members,
            "query": query,
        }
    )


@login_required
def create_crew(request):
    if request.method == "POST":
        form = CrewMemberForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("crew_list")

    else:
        form = CrewMemberForm()

    return render(
        request,
        "core/registry_form.html",
        {
            "form": form,
            "page_kicker": "Tripulantes",
            "page_title": "Novo tripulante",
            "page_subtitle": "Cadastre um tripulante para usar nas movimentações.",
            "cancel_url_name": "crew_list",
        }
    )


@login_required
def edit_crew(request, crew_id):
    crew_member = get_object_or_404(CrewMember, id=crew_id)

    if request.method == "POST":
        form = CrewMemberForm(request.POST, instance=crew_member)

        if form.is_valid():
            form.save()
            return redirect("crew_list")

    else:
        form = CrewMemberForm(instance=crew_member)

    return render(
        request,
        "core/registry_form.html",
        {
            "form": form,
            "page_kicker": "Tripulantes",
            "page_title": "Editar tripulante",
            "page_subtitle": crew_member.name,
            "cancel_url_name": "crew_list",
        }
    )


@login_required
def delete_crew(request, crew_id):
    crew_member = get_object_or_404(CrewMember, id=crew_id)

    if request.method == "POST":
        crew_member.delete()
        return redirect("crew_list")

    return render(
        request,
        "core/confirm_delete.html",
        {
            "object_type": "tripulante",
            "object_name": crew_member.name,
            "cancel_url_name": "crew_list",
            "warning": "Excluir um tripulante também remove as movimentações vinculadas a ele.",
        }
    )


@login_required
def flight_list(request):
    flights = Flight.objects.order_by("-departure")

    return render(
        request,
        "core/flight_list.html",
        {"flights": flights}
    )


@login_required
def create_flight(request):
    if request.method == "POST":
        form = FlightForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("flight_list")

    else:
        form = FlightForm()

    return render(
        request,
        "core/registry_form.html",
        {
            "form": form,
            "page_kicker": "Voos",
            "page_title": "Novo voo",
            "page_subtitle": "Cadastre o voo para vinculá-lo às movimentações.",
            "cancel_url_name": "flight_list",
        }
    )


@login_required
def edit_flight(request, flight_id):
    flight = get_object_or_404(Flight, id=flight_id)

    if request.method == "POST":
        form = FlightForm(request.POST, instance=flight)

        if form.is_valid():
            form.save()
            return redirect("flight_list")

    else:
        form = FlightForm(instance=flight)

    return render(
        request,
        "core/registry_form.html",
        {
            "form": form,
            "page_kicker": "Voos",
            "page_title": "Editar voo",
            "page_subtitle": str(flight),
            "cancel_url_name": "flight_list",
        }
    )


@login_required
def delete_flight(request, flight_id):
    flight = get_object_or_404(Flight, id=flight_id)

    if request.method == "POST":
        flight.delete()
        return redirect("flight_list")

    return render(
        request,
        "core/confirm_delete.html",
        {
            "object_type": "voo",
            "object_name": str(flight),
            "cancel_url_name": "flight_list",
            "warning": "Excluir um voo remove a referência dele das movimentações vinculadas.",
        }
    )


def logout_view(request):
    logout(request)
    return redirect("login")
