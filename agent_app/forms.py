from django import forms



class PortfolioUploadForm(forms.Form):
    file = forms.FileField(
        label="Upload your portfolio",
        required=True,
        widget=forms.ClearableFileInput(attrs={'class': 'file-input'})
    )