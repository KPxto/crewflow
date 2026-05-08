from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import Client, Flight, Movement, CrewMember, OperationRequest, Terminal, Vessel


class BootstrapModelForm(forms.ModelForm):
    select_fields = set()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Centraliza o padrão Bootstrap para todos os formulários do app.
        for name, field in self.fields.items():
            css_class = "form-select" if name in self.select_fields else "form-control"
            field.widget.attrs["class"] = css_class


class MovementForm(BootstrapModelForm):
    select_fields = {"crew_member", "flight", "type", "status"}

    class Meta:
        model = Movement
        fields = [
            "crew_member",
            "flight",
            "type",
            "status",
            "notes",
        ]
        labels = {
            "crew_member": "Tripulante",
            "flight": "Voo",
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


class FlightForm(BootstrapModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["departure"].input_formats = ["%Y-%m-%dT%H:%M"]
        self.fields["arrival"].input_formats = ["%Y-%m-%dT%H:%M"]

    class Meta:
        model = Flight
        fields = [
            "airline",
            "flight_number",
            "origin",
            "destination",
            "departure",
            "arrival",
        ]
        labels = {
            "airline": "Companhia aérea",
            "flight_number": "Número do voo",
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


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label="Usuário",
        widget=forms.TextInput(attrs={"class": "form-control", "autofocus": True}),
    )
    password = forms.CharField(
        label="Senha",
        widget=forms.PasswordInput(attrs={"class": "form-control"}),
    )
