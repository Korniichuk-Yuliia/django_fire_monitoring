import datetime
import uuid

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.test import TestCase
from django.urls import reverse

from catalog.models import (
    StudyArea,
    SatelliteProduct,
    FireDataset,
    FireDetection,
)

User = get_user_model()

class FireDatasetListViewTest(TestCase):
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

        number_of_datasets = 13

        for dataset_id in range(number_of_datasets):
            dataset = FireDataset.objects.create(
                title=f'Fire Dataset {dataset_id}',
                product=product,
                summary='Dataset created for pagination testing.',
                dataset_code=f'TEST-DATASET-{dataset_id}',
            )
            dataset.study_area.add(area)

    def test_view_url_exists_at_desired_location(self):
        response = self.client.get('/catalog/datasets/')
        self.assertEqual(response.status_code, 200)

    def test_view_url_accessible_by_name(self):
        response = self.client.get(reverse('fire-datasets'))
        self.assertEqual(response.status_code, 200)

    def test_view_uses_correct_template(self):
        response = self.client.get(reverse('fire-datasets'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            'catalog/firedataset_list.html'
        )

    def test_pagination_is_ten(self):
        response = self.client.get(reverse('fire-datasets'))
        self.assertEqual(response.status_code, 200)
        self.assertTrue('is_paginated' in response.context)
        self.assertTrue(response.context['is_paginated'])
        self.assertEqual(len(response.context['dataset_list']), 10)

    def test_lists_all_datasets_on_second_page(self):
        response = self.client.get(reverse('fire-datasets') + '?page=2')
        self.assertEqual(response.status_code, 200)
        self.assertTrue('is_paginated' in response.context)
        self.assertTrue(response.context['is_paginated'])
        self.assertEqual(len(response.context['dataset_list']), 3)

class AssignedDetectionsByUserListViewTest(TestCase):
    def setUp(self):
        self.test_user1 = User.objects.create_user(
            username='testuser1',
            password='1X<ISRUkw+tuK'
        )

        self.test_user2 = User.objects.create_user(
            username='testuser2',
            password='2HJ1vRV0Z&3iD'
        )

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
            title='Dataset for assigned detections',
            product=product,
            summary='Dataset used in view tests.',
            dataset_code='ASSIGNED-TEST-001',
        )
        dataset.study_area.add(area)

        number_of_detections = 30

        for detection_id in range(number_of_detections):
            analyst = self.test_user1 if detection_id % 2 else self.test_user2
            review_deadline = datetime.date.today() + datetime.timedelta(days=detection_id % 5)

            FireDetection.objects.create(
                dataset=dataset,
                latitude=f'49.10000{detection_id % 10}',
                longitude=f'28.10000{detection_id % 10}',
                assigned_analyst=analyst,
                review_deadline=review_deadline,
                review_status='n',
            )

    def test_redirect_if_not_logged_in(self):
        response = self.client.get(reverse('my-assigned-detections'))
        self.assertRedirects(
            response,
            '/accounts/login/?next=/catalog/mydetections/'
        )

    def test_logged_in_uses_correct_template(self):
        self.client.login(
            username='testuser1',
            password='1X<ISRUkw+tuK'
        )

        response = self.client.get(reverse('my-assigned-detections'))

        self.assertEqual(str(response.context['user']), 'testuser1')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            'catalog/firedetection_list_assigned_user.html'
        )

    def test_only_assigned_under_review_detections_in_list(self):
        self.client.login(
            username='testuser1',
            password='1X<ISRUkw+tuK'
        )

        response = self.client.get(reverse('my-assigned-detections'))
        self.assertEqual(response.status_code, 200)

        self.assertTrue('firedetection_list' in response.context)
        self.assertEqual(len(response.context['firedetection_list']), 0)

        detections = FireDetection.objects.filter(
            assigned_analyst=self.test_user1
        )[:10]

        for detection in detections:
            detection.review_status = 'r'
            detection.save()

        response = self.client.get(reverse('my-assigned-detections'))
        self.assertEqual(response.status_code, 200)

        self.assertTrue('firedetection_list' in response.context)

        for detection in response.context['firedetection_list']:
            self.assertEqual(
                response.context['user'],
                detection.assigned_analyst
            )
            self.assertEqual(detection.review_status, 'r')

    def test_pages_ordered_by_review_deadline(self):
        FireDetection.objects.all().update(review_status='r')

        self.client.login(
            username='testuser1',
            password='1X<ISRUkw+tuK'
        )

        response = self.client.get(reverse('my-assigned-detections'))
        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            len(response.context['firedetection_list']),
            10
        )

        last_deadline = None

        for detection in response.context['firedetection_list']:
            if last_deadline is None:
                last_deadline = detection.review_deadline
            else:
                self.assertTrue(
                    last_deadline <= detection.review_deadline
                )
                last_deadline = detection.review_deadline

class ExtendFireDetectionDeadlineViewTest(TestCase):
    def setUp(self):
        self.test_user1 = User.objects.create_user(
            username='testuser1',
            password='1X<ISRUkw+tuK'
        )

        self.test_user2 = User.objects.create_user(
            username='testuser2',
            password='2HJ1vRV0Z&3iD'
        )

        content_type = ContentType.objects.get_for_model(FireDetection)
        permission = Permission.objects.get(
            codename='can_review_fire_detection',
            content_type=content_type,
        )

        self.test_user2.user_permissions.add(permission)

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
            title='Dataset for form view tests',
            product=product,
            summary='Dataset used for testing deadline extension.',
            dataset_code='FORM-VIEW-001',
        )
        dataset.study_area.add(area)

        self.test_detection1 = FireDetection.objects.create(
            dataset=dataset,
            latitude='49.714370',
            longitude='28.845500',
            assigned_analyst=self.test_user1,
            review_deadline=datetime.date.today() + datetime.timedelta(days=5),
            review_status='r',
        )

        self.test_detection2 = FireDetection.objects.create(
            dataset=dataset,
            latitude='49.814370',
            longitude='28.945500',
            assigned_analyst=self.test_user2,
            review_deadline=datetime.date.today() + datetime.timedelta(days=5),
            review_status='r',
        )

    def test_redirect_if_not_logged_in(self):
        response = self.client.get(
            reverse(
                'extend-detection-deadline',
                kwargs={'pk': self.test_detection1.pk}
            )
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith('/accounts/login/'))

    def test_forbidden_if_logged_in_but_without_permission(self):
        self.client.login(
            username='testuser1',
            password='1X<ISRUkw+tuK'
        )

        response = self.client.get(
            reverse(
                'extend-detection-deadline',
                kwargs={'pk': self.test_detection1.pk}
            )
        )

        self.assertEqual(response.status_code, 403)

    def test_logged_in_with_permission_can_open_form(self):
        self.client.login(
            username='testuser2',
            password='2HJ1vRV0Z&3iD'
        )

        response = self.client.get(
            reverse(
                'extend-detection-deadline',
                kwargs={'pk': self.test_detection2.pk}
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_http404_for_invalid_detection_if_logged_in(self):
        invalid_uuid = uuid.uuid4()

        self.client.login(
            username='testuser2',
            password='2HJ1vRV0Z&3iD'
        )

        response = self.client.get(
            reverse(
                'extend-detection-deadline',
                kwargs={'pk': invalid_uuid}
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_uses_correct_template(self):
        self.client.login(
            username='testuser2',
            password='2HJ1vRV0Z&3iD'
        )

        response = self.client.get(
            reverse(
                'extend-detection-deadline',
                kwargs={'pk': self.test_detection1.pk}
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            'catalog/firedetection_extend_deadline.html'
        )

    def test_form_deadline_initially_three_weeks_in_future(self):
        self.client.login(
            username='testuser2',
            password='2HJ1vRV0Z&3iD'
        )

        response = self.client.get(
            reverse(
                'extend-detection-deadline',
                kwargs={'pk': self.test_detection1.pk}
            )
        )

        self.assertEqual(response.status_code, 200)

        date_three_weeks_in_future = (
            datetime.date.today() + datetime.timedelta(weeks=3)
        )

        self.assertEqual(
            response.context['form'].initial['new_review_deadline'],
            date_three_weeks_in_future
        )

    def test_redirects_to_all_assigned_detections_on_success(self):
        self.client.login(
            username='testuser2',
            password='2HJ1vRV0Z&3iD'
        )

        valid_deadline = datetime.date.today() + datetime.timedelta(weeks=2)

        response = self.client.post(
            reverse(
                'extend-detection-deadline',
                kwargs={'pk': self.test_detection1.pk}
            ),
            {'new_review_deadline': valid_deadline}
        )

        self.assertRedirects(
            response,
            reverse('all-assigned-detections')
        )

    def test_form_invalid_deadline_in_past(self):
        self.client.login(
            username='testuser2',
            password='2HJ1vRV0Z&3iD'
        )

        past_deadline = datetime.date.today() - datetime.timedelta(weeks=1)

        response = self.client.post(
            reverse(
                'extend-detection-deadline',
                kwargs={'pk': self.test_detection1.pk}
            ),
            {'new_review_deadline': past_deadline}
        )

        self.assertEqual(response.status_code, 200)
        self.assertFormError(
            response.context['form'],
            'new_review_deadline',
            'Invalid date - deadline cannot be in the past'
        )

    def test_form_invalid_deadline_too_far_in_future(self):
        self.client.login(
            username='testuser2',
            password='2HJ1vRV0Z&3iD'
        )

        too_far_deadline = datetime.date.today() + datetime.timedelta(weeks=5)

        response = self.client.post(
            reverse(
                'extend-detection-deadline',
                kwargs={'pk': self.test_detection1.pk}
            ),
            {'new_review_deadline': too_far_deadline}
        )

        self.assertEqual(response.status_code, 200)
        self.assertFormError(
            response.context['form'],
            'new_review_deadline',
            'Invalid date - deadline cannot be more than 4 weeks ahead'
        )