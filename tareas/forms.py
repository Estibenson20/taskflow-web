"""Formularios web de TaskFlow (ModelForm: Django arma el formulario a partir del modelo)."""

from django import forms

from .models import Proyecto, Sprint


class ProyectoForm(forms.ModelForm):
    class Meta:
        model = Proyecto
        fields = ["nombre", "descripcion"]
        widgets = {"descripcion": forms.Textarea(attrs={"rows": 3})}

    def clean_nombre(self) -> str:
        nombre = self.cleaned_data["nombre"].strip()
        if len(nombre) < 3:
            raise forms.ValidationError("El nombre debe tener al menos 3 caracteres.")
        return nombre


class SprintForm(forms.ModelForm):
    """Al validar, el ModelForm también ejecuta Sprint.clean(): la fecha de fin no puede ir antes del inicio."""

    class Meta:
        model = Sprint
        fields = ["nombre", "proyecto", "fecha_inicio", "fecha_fin"]
        widgets = {
            # type="date" hace que el navegador muestre un calendario.
            "fecha_inicio": forms.DateInput(attrs={"type": "date"}),
            "fecha_fin": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.fields["proyecto"].empty_label = "Sin proyecto"

    def clean_nombre(self) -> str:
        nombre = self.cleaned_data["nombre"].strip()
        if len(nombre) < 3:
            raise forms.ValidationError("El nombre debe tener al menos 3 caracteres.")
        return nombre
