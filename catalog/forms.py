import datetime

from django import forms
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


class ExtendReviewDeadlineForm(forms.Form):
    new_review_deadline = forms.DateField(
        help_text="Enter a date between today and 4 weeks ahead (default 3 weeks)."
    )

    def clean_new_review_deadline(self):
        data = self.cleaned_data['new_review_deadline']

        if data < datetime.date.today():
            raise ValidationError(_('Invalid date - deadline cannot be in the past'))

        if data > datetime.date.today() + datetime.timedelta(weeks=4):
            raise ValidationError(_('Invalid date - deadline cannot be more than 4 weeks ahead'))

        return data