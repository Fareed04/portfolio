"""One fictional morning, in minutes since midnight. No booking data is stored."""

from django import forms


RESERVATIONS = {"Car A": (540, 660), "Car B": (600, 720)}


def available_cars(start, end):
    return [
        car for car, (reserved_start, reserved_end) in RESERVATIONS.items()
        if end <= reserved_start or start >= reserved_end
    ]


def slots(first, last):
    return [(minute, f"{minute // 60:02}:{minute % 60:02}")
            for minute in range(first, last + 1, 30)]


class AvailabilityForm(forms.Form):
    start = forms.TypedChoiceField(choices=slots(540, 690), coerce=int, initial=630)
    end = forms.TypedChoiceField(choices=slots(570, 720), coerce=int, initial=660)

    def clean(self):
        data = super().clean()
        if "start" in data and "end" in data and data["end"] <= data["start"]:
            raise forms.ValidationError("Choose an end time after the start.")
        return data
