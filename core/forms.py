from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError
from django.forms import BaseInlineFormSet, inlineformset_factory
from .models import Client, ItineraryLeg, Movement, CrewMember, OperationRequest, Terminal, Vessel


class BootstrapModelForm(forms.ModelForm):
    select_fields = set()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Centraliza o padrão Bootstrap para todos os formulários do app.
        for name, field in self.fields.items():
            css_class = "form-select" if name in self.select_fields else "form-control"
            field.widget.attrs["class"] = css_class


class MovementForm(BootstrapModelForm):
    select_fields = {"crew_member", "type", "status"}

    class Meta:
        model = Movement
        fields = [
            "crew_member",
            "type",
            "status",
            "notes",
        ]
        labels = {
            "crew_member": "Tripulante",
            "type": "Tipo de movimentação",
            "status": "Status",
            "notes": "Anotações da movimentação",
        }
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 4}),
        }


class CrewMemberForm(BootstrapModelForm):
    class Meta:
        model = CrewMember
        fields = [
            "name",
            "nationality",
            "date_of_birth",
            "place_of_birth",
            "role",
            "passport_number",
            "passport_expiration",
            "sid_number",
            "seamans_book",
            "seamans_book_expiration",
        ]
        labels = {
            "name": "Nome completo",
            "nationality": "Nacionalidade",
            "date_of_birth": "Data de nascimento",
            "place_of_birth": "Local de nascimento",
            "role": "Função",
            "passport_number": "Passaporte",
            "passport_expiration": "Validade do passaporte",
            "sid_number": "SID Number",
            "seamans_book": "Carteira marítima (Seaman's Book)",
            "seamans_book_expiration": "Validade da carteira marítima",
        }
        widgets = {
            "date_of_birth": forms.DateInput(attrs={"type": "date"}),
            "passport_expiration": forms.DateInput(attrs={"type": "date"}),
            "seamans_book_expiration": forms.DateInput(attrs={"type": "date"}),
        }


class OperationRequestForm(BootstrapModelForm):
    select_fields = {"client", "vessel", "terminal", "status"}

    class Meta:
        model = OperationRequest
        fields = [
            "client",
            "vessel",
            "terminal",
            "status",
            "notes",
        ]
        labels = {
            "client": "Cliente",
            "vessel": "Navio",
            "terminal": "Terminal",
            "status": "Status inicial",
            "notes": "Anotações",
        }
        widgets = {
            # Anotações do lote podem vir de e-mails longos, por isso usam textarea.
            "notes": forms.Textarea(attrs={"rows": 4}),
        }


class OperationStatusForm(BootstrapModelForm):
    select_fields = {"status"}

    class Meta:
        model = OperationRequest
        fields = [
            "status",
        ]
        labels = {
            "status": "Status do lote",
        }


class ItineraryLegForm(BootstrapModelForm):
    class Meta:
        model = ItineraryLeg
        fields = [
            "order",
            "airline",
            "flight_number",
            "origin",
            "destination",
            "departure",
            "arrival",
        ]
        labels = {
            "order": "Ordem",
            "airline": "Companhia aerea",
            "flight_number": "Codigo do voo",
            "origin": "Origem",
            "destination": "Destino",
            "departure": "Partida",
            "arrival": "Chegada",
        }
        widgets = {
            "departure": forms.DateTimeInput(
                format="%Y-%m-%dT%H:%M",
                attrs={"type": "datetime-local"},
            ),
            "arrival": forms.DateTimeInput(
                format="%Y-%m-%dT%H:%M",
                attrs={"type": "datetime-local"},
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["departure"].input_formats = ["%Y-%m-%dT%H:%M"]
        self.fields["arrival"].input_formats = ["%Y-%m-%dT%H:%M"]


def clean_airport(value):
    return " ".join(value.upper().split())


class BaseItineraryLegFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()

        if any(self.errors):
            return

        legs = []

        for form in self.forms:
            if not form.cleaned_data or form.cleaned_data.get("DELETE"):
                continue

            legs.append(form.cleaned_data)

        if not legs:
            return

        orders = [leg["order"] for leg in legs]
        if len(orders) != len(set(orders)):
            raise ValidationError("Nao repita numeros de ordem no itinerario.")

        ordered_legs = sorted(legs, key=lambda leg: leg["order"])

        for index, leg in enumerate(ordered_legs):
            if leg["order"] < 1:
                raise ValidationError("A ordem dos voos precisa comecar em 1.")

            if leg["arrival"] <= leg["departure"]:
                raise ValidationError("Cada chegada precisa ser posterior a partida do mesmo voo.")

            if index == 0:
                continue

            previous_leg = ordered_legs[index - 1]

            if leg["departure"] < previous_leg["arrival"]:
                raise ValidationError("A partida de cada voo precisa ser depois da chegada do voo anterior.")

            if clean_airport(leg["origin"]) != clean_airport(previous_leg["destination"]):
                raise ValidationError("A origem de cada voo precisa bater com o destino do voo anterior.")


ItineraryLegFormSet = inlineformset_factory(
    OperationRequest,
    ItineraryLeg,
    form=ItineraryLegForm,
    formset=BaseItineraryLegFormSet,
    extra=1,
    can_delete=True,
)


class ClientForm(BootstrapModelForm):
    class Meta:
        model = Client
        fields = [
            "name",
        ]
        labels = {
            "name": "Nome do cliente",
        }


class VesselForm(BootstrapModelForm):
    class Meta:
        model = Vessel
        fields = [
            "name",
            "imo",
            # Bandeira é opcional, mas ajuda a contextualizar o atendimento.
            "flag",
        ]
        labels = {
            "name": "Nome do navio",
            "imo": "IMO",
            "flag": "Bandeira",
        }


class TerminalForm(BootstrapModelForm):
    select_fields = {"state"}

    class Meta:
        model = Terminal
        fields = [
            "name",
            "state",
        ]
        labels = {
            "name": "Nome do terminal",
            "state": "Estado",
        }

    def clean_name(self):
        return self.cleaned_data["name"].strip().upper()

    def clean_state(self):
        return self.cleaned_data["state"].strip().upper()


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label="Usuário",
        widget=forms.TextInput(attrs={"class": "form-control", "autofocus": True}),
    )
    password = forms.CharField(
        label="Senha",
        widget=forms.PasswordInput(attrs={"class": "form-control"}),
    )
