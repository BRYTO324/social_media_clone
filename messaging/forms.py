from django import forms
from .models import Message

class MessageForm(forms.ModelForm):
    content = forms.CharField(
        widget=forms.Textarea(attrs={
            'rows': 3, 
            'placeholder': 'Type your message...',
            'class': 'message-input'
        }),
        max_length=1000
    )
    
    class Meta:
        model = Message
        fields = ['content']