import uuid

from django.db import models
from django.urls import reverse
from django.db.models import UniqueConstraint
from django.db.models.functions import Lower
from django.conf import settings
from datetime import date

class StudyArea(models.Model):

    name = models.CharField(
        max_length=200,
        unique=True,
        help_text="Enter the name of the study area, e.g. Ukraine, Kyiv Region"
    )

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('studyarea-detail', args=[str(self.id)])

    class Meta:
        constraints = [
            UniqueConstraint(
                Lower('name'),
                name='study_area_name_case_insensitive_unique',
                violation_error_message="Study area already exists"
            ),
        ]

class SatelliteProduct(models.Model):

    product_name = models.CharField(max_length=200)
    satellite = models.CharField(
        max_length=100,
        help_text="Enter satellite name, e.g. Suomi NPP, NOAA-20, NOAA-21"
    )
    instrument = models.CharField(
        max_length=100,
        help_text="Enter instrument name, e.g. VIIRS"
    )
    spatial_resolution = models.CharField(
        max_length=50,
        help_text="Enter spatial resolution, e.g. 375 m"
    )

    class Meta:
        ordering = ['product_name']

    def get_absolute_url(self):
        return reverse('satelliteproduct-detail', args=[str(self.id)])

    def __str__(self):
        return f'{self.product_name} ({self.satellite})'


class FireDataset(models.Model):

    title = models.CharField(max_length=200)

    product = models.ForeignKey(
        'SatelliteProduct',
        on_delete=models.RESTRICT,
        null=True
    )

    summary = models.TextField(
        max_length=1000,
        help_text="Enter a short description of the fire dataset"
    )

    dataset_code = models.CharField(
        max_length=100,
        unique=True,
        help_text="Enter a unique dataset code"
    )

    study_area = models.ManyToManyField(
        StudyArea,
        help_text="Select one or more study areas covered by this dataset"
    )

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('firedataset-detail', args=[str(self.id)])

    def display_study_areas(self):
        return ', '.join(area.name for area in self.study_area.all()[:3])

    display_study_areas.short_description = 'Study areas'

class FireDetection(models.Model):

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        help_text="Unique ID for this fire detection"
    )

    dataset = models.ForeignKey(
        'FireDataset',
        on_delete=models.RESTRICT,
        null=True
    )

    assigned_analyst = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="User responsible for reviewing this fire detection"
    )

    review_deadline = models.DateField(
        null=True,
        blank=True,
        help_text="Deadline for completing the review"
    )

    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        help_text="Latitude of the detected thermal anomaly"
    )

    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        help_text="Longitude of the detected thermal anomaly"
    )

    acquisition_date = models.DateField(
        null=True,
        blank=True,
        help_text="Date of satellite acquisition"
    )

    acquisition_time = models.TimeField(
        null=True,
        blank=True,
        help_text="Time of satellite acquisition in UTC"
    )

    brightness_temperature = models.FloatField(
        null=True,
        blank=True,
        help_text="Brightness temperature of the fire pixel in Kelvin"
    )

    frp = models.FloatField(
        null=True,
        blank=True,
        help_text="Fire Radiative Power in MW"
    )

    CONFIDENCE_LEVEL = (
        ('l', 'Low'),
        ('n', 'Nominal'),
        ('h', 'High'),
    )

    confidence = models.CharField(
        max_length=1,
        choices=CONFIDENCE_LEVEL,
        blank=True,
        default='n',
        help_text="Confidence level of the fire detection"
    )

    DAY_NIGHT_STATUS = (
        ('D', 'Daytime'),
        ('N', 'Nighttime'),
    )

    REVIEW_STATUS = (
        ('n', 'New'),
        ('r', 'Under review'),
        ('v', 'Verified'),
        ('x', 'Rejected'),
    )

    review_status = models.CharField(
        max_length=1,
        choices=REVIEW_STATUS,
        blank=True,
        default='n',
        help_text="Current review status of this fire detection"
    )

    daynight = models.CharField(
        max_length=1,
        choices=DAY_NIGHT_STATUS,
        blank=True,
        default='D',
        help_text="Indicates whether the fire was detected during day or night"
    )

    def get_absolute_url(self):
        return reverse('firedetection-detail', args=[str(self.id)])

    @property
    def is_review_overdue(self):
        return bool(
            self.review_deadline
            and date.today() > self.review_deadline
            and self.review_status != 'v'
        )

    class Meta:
        ordering = ['-acquisition_date', '-acquisition_time']
        permissions = (
            ('can_review_fire_detection', 'Can review fire detections'),
        )

    def __str__(self):
        return f'{self.latitude}, {self.longitude} — {self.acquisition_date}'