from django import forms
from django.core import validators
from django.contrib.auth.models import User
 
def validate_chess_location(value):
    """Validate chess board location like a1, b2, etc."""
    if len(value) != 2:
        raise forms.ValidationError("Use chess notation format, e.g. a1, e4.")
    if value[0] not in 'abcdefgh':
        raise forms.ValidationError("Column must be a letter from a to h.")
    if value[1] not in '12345678':
        raise forms.ValidationError("Row must be a number from 1 to 8.")
 
class ChessMoveForm(forms.Form):
    from_square = forms.CharField(min_length=2, max_length=2, strip=True,
        widget=forms.TextInput(attrs={'placeholder':'e2','style':'font-size:small'}),
        validators=[validators.MinLengthValidator(2),
        validators.MaxLengthValidator(2),
        validate_chess_location],
        label="From")
    to_square = forms.CharField(min_length=2, max_length=2, strip=True,
        widget=forms.TextInput(attrs={'placeholder':'e4','style':'font-size:small'}),
        validators=[validators.MinLengthValidator(2),
        validators.MaxLengthValidator(2),
        validate_chess_location],
        label="To")
    
class JoinForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}))
    email = forms.CharField(widget=forms.TextInput(attrs={'size': '30'}))
    class Meta():
        model = User
        fields = ('first_name', 'last_name', 'username', 'email', 'password')
        help_texts = {
            'username': None
        }

class LoginForm(forms.Form):
    username = forms.CharField()
    password = forms.CharField(widget=forms.PasswordInput())
