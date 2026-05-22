from datetime import date, timedelta

from django.test import TestCase

from catalog.models import (
    StudyArea,
    SatelliteProduct,
    FireDataset,
    FireDetection,
)


class FireDatasetModelTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.product = SatelliteProduct.objects.create(
            product_name='VIIRS 375 m Active Fire Product',
            satellite='NOAA-20',
            instrument='VIIRS',
            spatial_resolution='375 m',
        )

        cls.area = StudyArea.objects.create(
            name='Ukraine'
        )

        cls.dataset = FireDataset.objects.create(
            title='Active fires and thermal anomalies in Ukraine',
            product=cls.product,
            summary='Dataset created for testing purposes.',
            dataset_code='TEST-UA-FIRMS-001',
        )

        cls.dataset.study_area.add(cls.area)

    def test_title_label(self):
        field_label = self.dataset._meta.get_field('title').verbose_name
        self.assertEqual(field_label, 'title')

    def test_dataset_code_max_length(self):
        max_length = self.dataset._meta.get_field('dataset_code').max_length
        self.assertEqual(max_length, 100)

    def test_object_name_is_dataset_title(self):
        expected_object_name = 'Active fires and thermal anomalies in Ukraine'
        self.assertEqual(str(self.dataset), expected_object_name)

    def test_get_absolute_url(self):
        self.assertEqual(
            self.dataset.get_absolute_url(),
            '/catalog/dataset/1'
        )

    def test_display_study_areas(self):
        self.assertEqual(
            self.dataset.display_study_areas(),
            'Ukraine'
        )


class FireDetectionModelTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        product = SatelliteProduct.objects.create(
            product_name='VIIRS 375 m Active Fire Product',
            satellite='NOAA-20',
            instrument='VIIRS',
            spatial_resolution='375 m',
        )

        area = StudyArea.objects.create(
            name='Ukraine'
        )

        dataset = FireDataset.objects.create(
            title='Dataset for detection tests',
            product=product,
            summary='Dataset used for model tests.',
            dataset_code='TEST-DETECTION-001',
        )

        dataset.study_area.add(area)

        cls.overdue_detection = FireDetection.objects.create(
            dataset=dataset,
            latitude='49.123456',
            longitude='28.654321',
            review_deadline=date.today() - timedelta(days=1),
            review_status='r',
        )

        cls.future_detection = FireDetection.objects.create(
            dataset=dataset,
            latitude='49.223456',
            longitude='28.754321',
            review_deadline=date.today() + timedelta(days=5),
            review_status='r',
        )

        cls.verified_detection = FireDetection.objects.create(
            dataset=dataset,
            latitude='49.323456',
            longitude='28.854321',
            review_deadline=date.today() - timedelta(days=1),
            review_status='v',
        )

    def test_review_is_overdue_for_past_unverified_detection(self):
        self.assertTrue(self.overdue_detection.is_review_overdue)

    def test_review_is_not_overdue_for_future_deadline(self):
        self.assertFalse(self.future_detection.is_review_overdue)

    def test_review_is_not_overdue_for_verified_detection(self):
        self.assertFalse(self.verified_detection.is_review_overdue)