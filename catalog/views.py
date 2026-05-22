import datetime

from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.http import HttpResponseRedirect
from django.shortcuts import render, get_object_or_404
from django.urls import reverse, reverse_lazy
from django.views import generic
from django.views.generic.edit import CreateView, UpdateView, DeleteView

from catalog.forms import ExtendReviewDeadlineForm
from .models import StudyArea, SatelliteProduct, FireDataset, FireDetection

def index(request):

    num_study_areas = StudyArea.objects.count()
    num_satellite_products = SatelliteProduct.objects.count()
    num_fire_datasets = FireDataset.objects.count()
    num_fire_detections = FireDetection.objects.count()

    num_high_confidence_detections = FireDetection.objects.filter(
        confidence__exact='h'
    ).count()

    num_visits = request.session.get('num_visits', 0)
    num_visits += 1
    request.session['num_visits'] = num_visits

    context = {
        'num_study_areas': num_study_areas,
        'num_satellite_products': num_satellite_products,
        'num_fire_datasets': num_fire_datasets,
        'num_fire_detections': num_fire_detections,
        'num_high_confidence_detections': num_high_confidence_detections,
        'num_visits': num_visits,
    }

    return render(request, 'index.html', context=context)

class FireDatasetListView(generic.ListView):

    model = FireDataset
    context_object_name = 'dataset_list'
    ordering = ['title']
    paginate_by = 10


class FireDatasetDetailView(generic.DetailView):

    model = FireDataset


class FireDetectionListView(generic.ListView):

    model = FireDetection
    context_object_name = 'detection_list'
    paginate_by = 10


class FireDetectionDetailView(generic.DetailView):

    model = FireDetection

class AssignedDetectionsByUserListView(LoginRequiredMixin, generic.ListView):

    model = FireDetection
    template_name = 'catalog/firedetection_list_assigned_user.html'
    paginate_by = 10

    def get_queryset(self):
        return (
            FireDetection.objects.filter(assigned_analyst=self.request.user)
            .filter(review_status__exact='r')
            .order_by('review_deadline')
        )

class AllAssignedDetectionsListView(PermissionRequiredMixin, generic.ListView):

    permission_required = 'catalog.can_review_fire_detection'
    model = FireDetection
    template_name = 'catalog/firedetection_list_assigned_all.html'
    paginate_by = 10

    def get_queryset(self):
        return (
            FireDetection.objects.filter(review_status__exact='r')
            .exclude(assigned_analyst__isnull=True)
            .order_by('review_deadline')
        )

@login_required
@permission_required('catalog.can_review_fire_detection', raise_exception=True)
def extend_fire_detection_deadline(request, pk):

    detection = get_object_or_404(FireDetection, pk=pk)

    if request.method == 'POST':
        form = ExtendReviewDeadlineForm(request.POST)

        if form.is_valid():
            detection.review_deadline = form.cleaned_data['new_review_deadline']
            detection.save()

            return HttpResponseRedirect(reverse('all-assigned-detections'))

    else:
        proposed_deadline = datetime.date.today() + datetime.timedelta(weeks=3)
        form = ExtendReviewDeadlineForm(
            initial={'new_review_deadline': proposed_deadline}
        )

    context = {
        'form': form,
        'detection': detection,
    }

    return render(
        request,
        'catalog/firedetection_extend_deadline.html',
        context
    )
class FireDatasetCreate(PermissionRequiredMixin, CreateView):
    model = FireDataset
    fields = ['title', 'product', 'summary', 'dataset_code', 'study_area']
    permission_required = 'catalog.add_firedataset'


class FireDatasetUpdate(PermissionRequiredMixin, UpdateView):
    model = FireDataset
    fields = ['title', 'product', 'summary', 'dataset_code', 'study_area']
    permission_required = 'catalog.change_firedataset'


class FireDatasetDelete(PermissionRequiredMixin, DeleteView):
    model = FireDataset
    success_url = reverse_lazy('fire-datasets')
    permission_required = 'catalog.delete_firedataset'

    def form_valid(self, form):
        try:
            self.object.delete()
            return HttpResponseRedirect(self.success_url)
        except Exception:
            return HttpResponseRedirect(
                reverse('firedataset-delete', kwargs={'pk': self.object.pk})
            )
