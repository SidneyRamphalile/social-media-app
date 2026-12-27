from .models import Post, Comment
from django import forms


class PostCreateForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ('title', 'image', 'caption')
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Give your photo a title'}),
            # data-preview shows the chosen image before uploading (see base.html).
            'image': forms.FileInput(attrs={'data-preview': 'post-preview'}),
            'caption': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Write a caption…'}),
        }


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        # posted_by is set in the view from the logged-in user, so it can't be faked
        # by editing the hidden input in the browser.
        fields = ('body',)
