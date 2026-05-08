# core/models.py

from django.db import models
from django.utils import timezone


class Client(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Vessel(models.Model):
    name = models.CharField(max_length=100)
    imo = models.CharField(max_length=20)
    # Dado opcional usado para identificar a bandeira do navio no atendimento.
    flag = models.CharField(max_length=50, blank=True)

    def __str__(self):
        return self.name


class Terminal(models.Model):
    class State(models.TextChoices):
        AC = "AC", "AC"
        AL = "AL", "AL"
        AP = "AP", "AP"
        AM = "AM", "AM"
        BA = "BA", "BA"
        CE = "CE", "CE"
        DF = "DF", "DF"
        ES = "ES", "ES"
        GO = "GO", "GO"
        MA = "MA", "MA"
        MT = "MT", "MT"
        MS = "MS", "MS"
        MG = "MG", "MG"
        PA = "PA", "PA"
        PB = "PB", "PB"
        PR = "PR", "PR"
        PE = "PE", "PE"
        PI = "PI", "PI"
        RJ = "RJ", "RJ"
        RN = "RN", "RN"
        RS = "RS", "RS"
        RO = "RO", "RO"
        RR = "RR", "RR"
        SC = "SC", "SC"
        SP = "SP", "SP"
        SE = "SE", "SE"
        TO = "TO", "TO"

    name = models.CharField(max_length=100)
    state = models.CharField(max_length=2, choices=State.choices)

    def save(self, *args, **kwargs):
        self.name = self.name.strip().upper()
        self.state = self.state.strip().upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} - {self.state}"


class CrewMember(models.Model):
    name = models.CharField(max_length=100)
    nationality = models.CharField(max_length=50, blank=True)
    # Dados pessoais usados para conferência documental e atendimento migratório.
    date_of_birth = models.DateField(null=True, blank=True)
    place_of_birth = models.CharField(max_length=100, blank=True)
    role = models.CharField(max_length=50, blank=True)
    passport_number = models.CharField(max_length=50)
    passport_expiration = models.DateField(null=True, blank=True)
    # Documentos marítimos complementares comuns em operações de crew change.
    sid_number = models.CharField(max_length=50, blank=True)
    seamans_book = models.CharField(max_length=50, blank=True)
    seamans_book_expiration = models.DateField(null=True, blank=True)

    def __str__(self):
        return self.name


class OperationRequest(models.Model):
    class Status(models.TextChoices):
        RECEIVED = "received", "Recebido"
        IN_PROGRESS = "in_progress", "Em andamento"
        PARTIALLY_COMPLETED = "partially_completed", "Parcialmente concluído"
        COMPLETED = "completed", "Concluído"
        CANCELLED = "cancelled", "Cancelado"

    lote_id = models.CharField(max_length=50, unique=True, blank=True)
    client = models.ForeignKey("Client", on_delete=models.CASCADE)
    vessel = models.ForeignKey("Vessel", on_delete=models.CASCADE)
    # Terminal atendido neste lote; opcional para preservar atendimentos antigos.
    terminal = models.ForeignKey(
        "Terminal",
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=30,
        choices=Status.choices,
        default=Status.RECEIVED,
    )
    # Campo livre para registrar orientações recebidas por e-mail e observações do lote.
    notes = models.TextField(blank=True)

    def save(self, *args, **kwargs):
        if not self.lote_id:
            year = timezone.now().year

            last_operation = (
                OperationRequest.objects
                .filter(lote_id__startswith=f"LOT-{year}-")
                .order_by("-id")
                .first()
            )

            if last_operation:
                last_number = int(last_operation.lote_id.split("-")[-1])
                new_number = last_number + 1
            else:
                new_number = 1

            self.lote_id = f"LOT-{year}-{new_number:04d}"

        super().save(*args, **kwargs)

    def __str__(self):
        return self.lote_id


class ItineraryLeg(models.Model):
    operation = models.ForeignKey(
        "OperationRequest",
        on_delete=models.CASCADE,
        related_name="itinerary_legs"
    )
    order = models.PositiveIntegerField()
    airline = models.CharField(max_length=100)
    flight_number = models.CharField(max_length=20)
    origin = models.CharField(max_length=100)
    destination = models.CharField(max_length=100)
    departure = models.DateTimeField()
    arrival = models.DateTimeField()

    class Meta:
        ordering = ["order", "departure"]
        constraints = [
            models.UniqueConstraint(
                fields=["operation", "order"],
                name="unique_itinerary_leg_order_per_operation",
            ),
        ]

    def save(self, *args, **kwargs):
        self.airline = self.airline.strip()
        self.flight_number = self.flight_number.strip().upper()
        self.origin = self.origin.strip().upper()
        self.destination = self.destination.strip().upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.order}. {self.airline} {self.flight_number}"


class Movement(models.Model):
    class MovementType(models.TextChoices):
        EMBARKATION = "embarkation", "Embarque"
        DISEMBARKATION = "disembarkation", "Desembarque"

    class Status(models.TextChoices):
        WAITING_DOCUMENTS = "waiting_documents", "Aguardando documentos"
        WAITING_HOTEL = "waiting_hotel", "Aguardando hotel"
        TRANSFER_SCHEDULED = "transfer_scheduled", "Transfer agendado"
        IN_TRANSIT = "in_transit", "Em deslocamento"
        EMBARKED = "embarked", "Embarcado"
        DISEMBARKED = "disembarked", "Desembarcado"
        COMPLETED = "completed", "Concluído"
        CANCELLED = "cancelled", "Cancelado"
        ISSUE = "issue", "Pendência"

    operation = models.ForeignKey(
        "OperationRequest",
        on_delete=models.CASCADE,
        related_name="movements"
    )
    crew_member = models.ForeignKey("CrewMember", on_delete=models.CASCADE)
    type = models.CharField(
        max_length=20,
        choices=MovementType.choices,
    )
    status = models.CharField(
        max_length=30,
        choices=Status.choices,
        default=Status.WAITING_DOCUMENTS,
    )
    # Observações específicas da movimentação de um tripulante dentro do lote.
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.crew_member} - {self.get_type_display()}"
