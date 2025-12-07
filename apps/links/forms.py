from django import forms
from .models import Link, Note

class LinkForm(forms.ModelForm):
    title = forms.CharField(required=False, widget=forms.TextInput(attrs={'placeholder': 'Enter link title (e.g. My Portfolio)'}))
    url = forms.URLField(required=False, widget=forms.URLInput(attrs={'placeholder': 'https://example.com'}))

    class Meta:
        model = Link
        fields = ['title', 'url', 'notes']
        widgets = {
            'notes': forms.Textarea(attrs={'placeholder': 'Paste your text here...', 'rows': 3}),
        }

    def clean(self):
        cleaned_data = super().clean()
        title = cleaned_data.get('title')
        url = cleaned_data.get('url')
        notes = cleaned_data.get('notes')

        if not title and not url and not notes:
            raise forms.ValidationError("Please provide either a URL, a Title/Topic, or Notes.")
        return cleaned_data

class NoteForm(forms.ModelForm):
    class Meta:
        model = Note
        fields = ['title', 'content']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Note Title', 'class': 'form-control'}),
            'content': forms.Textarea(attrs={'placeholder': 'Start writing...', 'class': 'form-control', 'style': 'height: 70vh;'}),
        }
