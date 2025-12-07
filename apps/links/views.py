from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth import get_user_model
from django.urls import reverse_lazy
from .models import Link, Note
from .forms import LinkForm, NoteForm

User = get_user_model()

from .utils import fetch_url_metadata, get_url_for_topic

from django.utils.text import slugify
import random
import string

class DashboardView(LoginRequiredMixin, CreateView):
    model = Link
    form_class = LinkForm
    template_name = 'links/dashboard.html'
    success_url = reverse_lazy('dashboard')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['links'] = Link.objects.filter(user=self.request.user)
        return context

    def form_valid(self, form):
        form.instance.user = self.request.user
        
        # 1. User entered URL -> Fetch Title/Notes (if missing)
        if form.cleaned_data.get('url'):
            if not form.cleaned_data.get('title') or not form.cleaned_data.get('notes'):
                metadata = fetch_url_metadata(form.cleaned_data['url'])
                if metadata:
                    if not form.cleaned_data.get('title'):
                        form.instance.title = metadata['title'] or form.cleaned_data['url']
                    if not form.cleaned_data.get('notes'):
                        form.instance.notes = metadata['description'] or ""
                        
        # 2. User entered Title/Notes but NO URL -> Fetch URL
        elif form.cleaned_data.get('title') or form.cleaned_data.get('notes'):
            query = form.cleaned_data.get('title') or form.cleaned_data.get('notes')
            # Extract first sentence if using notes
            if not form.cleaned_data.get('title'):
                query = query.split('.')[0].split('\n')[0]
                
            generated_url = get_url_for_topic(query)
            if generated_url:
                form.instance.url = generated_url
                # If we generated the URL, we might want to backfill the title if it was missing (using query)
                if not form.cleaned_data.get('title'):
                    form.instance.title = query
        
        # Generate Slug if missing
        if not form.instance.slug:
            base_slug = slugify(form.instance.title)
            if not base_slug:
                base_slug = ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))
            
            slug = base_slug
            counter = 1
            while Link.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            form.instance.slug = slug
            
        return super().form_valid(form)

class LinkUpdateView(LoginRequiredMixin, UpdateView):
    model = Link
    form_class = LinkForm
    template_name = 'links/link_form.html'
    success_url = reverse_lazy('dashboard')

    def get_queryset(self):
        return super().get_queryset().filter(user=self.request.user)

class LinkDeleteView(LoginRequiredMixin, DeleteView):
    model = Link
    success_url = reverse_lazy('dashboard')
    template_name = 'links/link_confirm_delete.html'

    def get_queryset(self):
        return super().get_queryset().filter(user=self.request.user)

class NoteListView(LoginRequiredMixin, ListView):
    model = Note
    template_name = 'links/note_list.html'
    context_object_name = 'notes'
    
    def get_queryset(self):
        return Note.objects.filter(user=self.request.user)

class NoteCreateView(LoginRequiredMixin, CreateView):
    model = Note
    form_class = NoteForm
    template_name = 'links/note_form.html'
    success_url = reverse_lazy('note-list')

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)

class NoteUpdateView(LoginRequiredMixin, UpdateView):
    model = Note
    form_class = NoteForm
    template_name = 'links/note_form.html'
    success_url = reverse_lazy('note-list')

    def get_queryset(self):
        return super().get_queryset().filter(user=self.request.user)

class NoteDeleteView(LoginRequiredMixin, DeleteView):
    model = Note
    success_url = reverse_lazy('note-list')
    template_name = 'links/note_confirm_delete.html'

    def get_queryset(self):
        return super().get_queryset().filter(user=self.request.user)

class UserProfileView(ListView):
    model = Link
    template_name = 'links/public_profile.html'
    context_object_name = 'links'

    def get_queryset(self):
        self.profile_user = get_object_or_404(User, username=self.kwargs['username'])
        return Link.objects.filter(user=self.profile_user, is_active=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['profile_user'] = self.profile_user
        return context

from django.views import View

class GenerateLinksView(LoginRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        # Library of potential links with categories
        link_library = {
            'python': [
                ("Python Daily", "https://pycoders.com", "Weekly newsletter about Python development"),
                ("Real Python", "https://realpython.com", "Excellent tutorials and articles on Python"),
                ("FastAPI", "https://fastapi.tiangolo.com", "Modern, fast (high-performance) web framework for building APIs"),
                ("Flask", "https://flask.palletsprojects.com", "A lightweight WSGI web application framework"),
            ],
            'django': [
                ("Django Packages", "https://djangopackages.org", "Directory of reusable apps, sites, tools, and more for your Django projects"),
                ("Simple is Better Than Complex", "https://simpleisbetterthancomplex.com", "Great Django tutorials"),
                ("Django Rest Framework", "https://www.django-rest-framework.org", "A powerful and flexible toolkit for building Web APIs"),
                ("Cookiecutter Django", "https://github.com/cookiecutter/cookiecutter-django", "A framework for jumping into production-ready Django projects quickly"),
            ],
            'frontend': [
                ("CSS Tricks", "https://css-tricks.com", "Daily articles about CSS, HTML, JavaScript, and all things web design"),
                ("Frontend Masters", "https://frontendmasters.com", "In-depth, modern frontend engineering courses"),
                ("Vue.js", "https://vuejs.org", "The Progressive JavaScript Framework"),
                ("Next.js", "https://nextjs.org", "The React Framework for the Web"),
            ],
            'general': [
                ("Lobsters", "https://lobste.rs", "Computing-focused community centered around link aggregation and discussion"),
                ("Dev.to", "https://dev.to", "A constructive and inclusive social network for software developers"),
                ("ArXiv", "https://arxiv.org", "Open access to 2M+ scholarly articles"),
            ]
        }
        
        # Simple heuristic: Check users content to guide generation
        user_links = Link.objects.filter(user=request.user)
        user_content = " ".join([l.title + " " + l.notes for l in user_links]).lower()
        
        candidates = []
        
        # Add 'general' by default
        candidates.extend(link_library['general'])
        
        # Add category specific if context matches
        if 'python' in user_content or 'django' in user_content:
            candidates.extend(link_library['python'])
        if 'django' in user_content:
            candidates.extend(link_library['django'])
        if 'css' in user_content or 'html' in user_content or 'react' in user_content or 'design' in user_content:
            candidates.extend(link_library['frontend'])
            
        # Create non-duplicate links
        created_count = 0
        for title, url, note in candidates:
            if not Link.objects.filter(user=request.user, url=url).exists():
                Link.objects.create(
                    user=request.user,
                    title=title,
                    url=url,
                    notes=f"{note} (Auto-generated suggestion)"
                )
                created_count += 1
                
        return redirect('dashboard')

# Redirect root to dashboard (if logged in) or keep as landing?
# For now, we will handle root in urls.py to redirect to dashboard or show a landing page.
# But since the user wants a "Donpad" type thing, maybe the root is just a simple "claim your url" or login.

class LinkRedirectView(View):
    def get(self, request, slug):
        link = get_object_or_404(Link, slug=slug, is_active=True)
        link.clicks += 1
        link.save()
        
        # Always show the landing page (Pad view) with notes and a button to proceed
        # This effectively makes the Notes act as a landing page content.
        return render(request, 'links/pad_view.html', {'link': link})
    
    def post(self, request, slug):
        link = get_object_or_404(Link, slug=slug, is_active=True, user=request.user)
        link.notes = request.POST.get('notes', '')
        link.save()
        return redirect('link-redirect', slug=slug)

class DeleteAllLinksView(LoginRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        Link.objects.filter(user=request.user).delete()
        return redirect('dashboard')

class DeleteSelectedLinksView(LoginRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        link_ids = request.POST.getlist('link_ids')
        if link_ids:
            Link.objects.filter(id__in=link_ids, user=request.user).delete()
        return redirect('dashboard')
