import datetime

from django.test import TestCase

from catalog.forms import ExtendReviewDeadlineForm


class ExtendReviewDeadlineFormTest(TestCase):
    def test_deadline_field_label(self):
        form = ExtendReviewDeadlineForm()
        self.assertTrue(
            form.fields['new_review_deadline'].label is None
            or form.fields['new_review_deadline'].label == 'new review deadline'
        )

    def test_deadline_field_help_text(self):
        form = ExtendReviewDeadlineForm()
        self.assertEqual(
            form.fields['new_review_deadline'].help_text,
            'Enter a date between today and 4 weeks ahead (default 3 weeks).'
        )

    def test_deadline_in_past_is_invalid(self):
        deadline = datetime.date.today() - datetime.timedelta(days=1)
        form = ExtendReviewDeadlineForm(
            data={'new_review_deadline': deadline}
        )
        self.assertFalse(form.is_valid())

    def test_deadline_too_far_in_future_is_invalid(self):
        deadline = datetime.date.today() + datetime.timedelta(weeks=4) + datetime.timedelta(days=1)
        form = ExtendReviewDeadlineForm(
            data={'new_review_deadline': deadline}
        )
        self.assertFalse(form.is_valid())

    def test_deadline_today_is_valid(self):
        deadline = datetime.date.today()
        form = ExtendReviewDeadlineForm(
            data={'new_review_deadline': deadline}
        )
        self.assertTrue(form.is_valid())

    def test_deadline_four_weeks_ahead_is_valid(self):
        deadline = datetime.date.today() + datetime.timedelta(weeks=4)
        form = ExtendReviewDeadlineForm(
            data={'new_review_deadline': deadline}
        )
        self.assertTrue(form.is_valid())