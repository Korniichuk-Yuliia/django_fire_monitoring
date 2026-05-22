from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),

    path('datasets/', views.FireDatasetListView.as_view(), name='fire-datasets'),
    path('dataset/<int:pk>', views.FireDatasetDetailView.as_view(), name='firedataset-detail'),

    path('detections/', views.FireDetectionListView.as_view(), name='fire-detections'),
    path('detection/<uuid:pk>', views.FireDetectionDetailView.as_view(), name='firedetection-detail'),

    path('mydetections/', views.AssignedDetectionsByUserListView.as_view(), name='my-assigned-detections'),
    path(
            'assigned-detections/',
            views.AllAssignedDetectionsListView.as_view(),
            name='all-assigned-detections'
        ),
    path(
        'detection/<uuid:pk>/extend-deadline/',
        views.extend_fire_detection_deadline,
        name='extend-detection-deadline'
    ),
    path(
        'dataset/create/',
        views.FireDatasetCreate.as_view(),
        name='firedataset-create'
    ),
    path(
        'dataset/<int:pk>/update/',
        views.FireDatasetUpdate.as_view(),
        name='firedataset-update'
    ),
    path(
        'dataset/<int:pk>/delete/',
        views.FireDatasetDelete.as_view(),
        name='firedataset-delete'
    ),
]