from django import forms

from nutrition.repositories import FoodRepository

from .models import FoodLog


class FoodLogForm(forms.ModelForm):
    class Meta:
        model = FoodLog
        fields = ("food", "quantity", "date")
        labels = {"food": "Food", "quantity": "Quantity eaten", "date": "Date"}
        widgets = {
            "quantity": forms.NumberInput(attrs={
                "step": "0.01", "min": "0.01", "inputmode": "decimal",
                "placeholder": "e.g. 150"}),
            "date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        }
        error_messages = {
            "quantity": {"invalid": "Enter a number, for example 150 or 1.5."},
            "date": {"invalid": "Enter a valid date."},
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        food_field = self.fields["food"]
        food_field.queryset = FoodRepository().all()
        food_field.empty_label = "Choose a food"
        food_field.label_from_instance = self._food_label

    @staticmethod
    def _food_label(food):
        # Quantity is typed in the food's own unit, so show that unit here.
        return (f"{food.name} - {food.calories:g} kcal per "
                f"{food.serving_size:g} {food.serving_unit} (enter quantity in {food.serving_unit})")
