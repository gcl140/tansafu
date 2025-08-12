from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.generic import ListView, DetailView
from .models import AlumniProfile, AlumniGalleryImage, InspireStory
from .forms import AlumniProfileForm, AlumniGalleryImageForm, InspireStoryForm
from django.core.paginator import Paginator

@login_required
def profile_create(request):
    if hasattr(request.user, 'alumni_profile'):
        return redirect('profile_update')
    
    if request.method == 'POST':
        form = AlumniProfileForm(request.POST, request.FILES)
        if form.is_valid():
            profile = form.save(commit=False)
            profile.user = request.user
            profile.save()
            messages.success(request, 'Profile created successfully!')
            return redirect('profile_detail', pk=profile.pk)
    else:
        form = AlumniProfileForm()
    
    return render(request, 'alumni/profile_form.html', {'form': form, 'action': 'Create'})

@login_required
def profile_update(request):
    profile = get_object_or_404(AlumniProfile, user=request.user)
    
    if request.method == 'POST':
        form = AlumniProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile_detail', pk=profile.pk)
    else:
        form = AlumniProfileForm(instance=profile)
    
    return render(request, 'alumni/profile_form.html', {'form': form, 'action': 'Update'})

class ProfileDetailView(DetailView):
    model = AlumniProfile
    template_name = 'alumni/profile_detail.html'
    context_object_name = 'profile'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['gallery_images'] = self.object.gallery_images.all()
        if self.request.user == self.object.user:
            context['inspire_stories'] = self.object.inspire_stories.all()
        else:
            context['inspire_stories'] = self.object.inspire_stories.filter(is_featured=True)
        return context

# class ProfileListView(ListView):
#     model = AlumniProfile
#     template_name = 'alumni/profile_list.html'
#     context_object_name = 'profiles'
#     paginate_by = 12

class ProfileListView(ListView):
    model = AlumniProfile
    template_name = 'alumni/profile_list.html'
    context_object_name = 'profiles'
    paginate_by = 12

    def get_queryset(self):
        queryset = super().get_queryset()
        for profile in queryset:
            # Add a custom attribute to each profile for display
            # profile.display_year = str(profile.year_accepted + 4)[2:]
            profile.display_year = str(profile.graduating_year + 0)[2:]
        return queryset

@login_required
def gallery_image_create(request):
    if request.method == 'POST':
        form = AlumniGalleryImageForm(request.POST, request.FILES)
        if form.is_valid():
            image = form.save(commit=False)
            image.alumni = request.user.alumni_profile
            image.save()
            messages.success(request, 'Image added successfully!')
            return redirect('profile_detail', pk=request.user.alumni_profile.pk)
    else:
        form = AlumniGalleryImageForm()
    
    return render(request, 'alumni/gallery_form.html', {'form': form})

@login_required
def inspire_story_create(request):
    if request.method == 'POST':
        form = InspireStoryForm(request.POST, request.FILES)
        if form.is_valid():
            story = form.save(commit=False)
            story.alumni = request.user.alumni_profile
            story.save()
            messages.success(request, 'Story added successfully!')
            return redirect('profile_detail', pk=request.user.alumni_profile.pk)
    else:
        form = InspireStoryForm()
    
    return render(request, 'alumni/inspire_story_form.html', {'form': form})

@login_required
def inspire_story_update(request, pk):
    story = get_object_or_404(InspireStory, pk=pk, alumni=request.user.alumni_profile)

    if request.method == 'POST':
        form = InspireStoryForm(request.POST, request.FILES, instance=story)
        if form.is_valid():
            form.save()
            messages.success(request, 'Story updated successfully!')
            return redirect('profile_detail', pk=request.user.alumni_profile.pk)
    else:
        form = InspireStoryForm(instance=story)

    return render(request, 'alumni/inspire_story_form.html', {'form': form})

@login_required
def delete_gallery_image(request, image_id):
    image = get_object_or_404(AlumniGalleryImage, id=image_id)
    if image.alumni == request.user.alumni_profile:
        image.delete()
        messages.success(request, 'Gallery image deleted successfully!')
    else:
        messages.error(request, 'You are not authorized to delete this image.')
    return redirect('profile_detail', pk=request.user.alumni_profile.pk)

class InspireStoryListView(ListView):
    model = InspireStory
    template_name = 'alumni/inspire_story_list.html'
    context_object_name = 'stories'
    paginate_by = 10

    def get_queryset(self):
        return InspireStory.objects.filter(is_featured=True)


# def inspire_story_list(request):
#     stories_qs = InspireStory.objects.filter(is_featured=True).select_related('alumni__user')
#     paginator = Paginator(stories_qs, 10)  # 10 stories per page

#     page_number = request.GET.get('page')
#     page_obj = paginator.get_page(page_number)

#     context = {
#         'stories': page_obj.object_list,
#         'page_obj': page_obj,
#         'is_paginated': page_obj.has_other_pages(),
#     }
#     return render(request, 'alumni/inspire_story_list.html', context)

@login_required
def delete_story(request, story_id):
    story = get_object_or_404(InspireStory, id=story_id)
    if story.alumni == request.user.alumni_profile:
        story.delete()
    messages.success(request, "Story deleted successfully!")
    return redirect('profile_detail', pk=request.user.alumni_profile.pk)


