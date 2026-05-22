from django.contrib import admin

from .models import StudyArea, SatelliteProduct, FireDataset, FireDetection


admin.site.register(StudyArea)


class SatelliteProductAdmin(admin.ModelAdmin):
    list_display = ('product_name', 'satellite', 'instrument', 'spatial_resolution')

    fields = [
        'product_name',
        'satellite',
        ('instrument', 'spatial_resolution'),
    ]


admin.site.register(SatelliteProduct, SatelliteProductAdmin)

class FireDetectionInline(admin.TabularInline):
    model = FireDetection
    extra = 0


@admin.register(FireDataset)
class FireDatasetAdmin(admin.ModelAdmin):
    list_display = ('title', 'product', 'dataset_code', 'display_study_areas')

    inlines = [FireDetectionInline]


@admin.register(FireDetection)
class FireDetectionAdmin(admin.ModelAdmin):
    list_display = (
        'dataset',
        'latitude',
        'longitude',
        'acquisition_date',
        'frp',
        'confidence',
        'daynight',
        'assigned_analyst',
        'review_status',
        'review_deadline',
    )

    list_filter = (
        'confidence',
        'daynight',
        'acquisition_date',
        'dataset',
        'review_status',
        'assigned_analyst',
    )

    fieldsets = (
        ('Dataset and identifier', {
            'fields': ('dataset', 'id')
        }),
        ('Geographic location', {
            'fields': ('latitude', 'longitude')
        }),
        ('Acquisition data', {
            'fields': ('acquisition_date', 'acquisition_time')
        }),
        ('Fire characteristics', {
            'fields': ('brightness_temperature', 'frp', 'confidence', 'daynight')
        }),
        ('Review workflow', {
            'fields': ('assigned_analyst', 'review_status', 'review_deadline')
        }),
    )
