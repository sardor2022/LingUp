import requests
from django import forms
from django.contrib import admin
from django.conf import settings
from django.utils.html import format_html
from django.contrib import messages
from src.apps.theme.models import Theme

class ThemeAdminForm(forms.ModelForm):
    video_upload = forms.FileField(
        required=False,
        help_text="Upload a video file. It will be sent directly to Bunny.net."
    )

    class Meta:
        model = Theme
        fields = '__all__'


@admin.register(Theme)
class ThemeAdmin(admin.ModelAdmin):
    form = ThemeAdminForm
    list_display = ('name', 'lesson', 'bunny_status_preview')
    readonly_fields = ('bunny_player_preview',)

    def save_model(self, request, obj, form, change):
        video_file = form.cleaned_data.get('video_upload')

        if video_file:
            try:

                create_url = f"{settings.BUNNY_STREAM_URL}/library/{settings.BUNNY_STREAM_LIBRARY_ID}/videos"
                headers = {
                    "AccessKey": settings.BUNNY_STREAM_API_KEY,
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                }
                payload = {"title": obj.name}

                response = requests.post(create_url, json=payload, headers=headers)
                response.raise_for_status()
                video_id = response.json()['guid']

                upload_url = f"{create_url}/{video_id}"

                upload_headers = headers.copy()
                upload_headers["Content-Type"] = "application/octet-stream"

                requests.put(
                    upload_url,
                    data=video_file.open(),
                    headers=upload_headers
                )

                obj.bunny_video_id = video_id
                messages.success(request, f"Video uploaded successfully to Bunny.net (ID: {video_id})")

            except Exception as e:
                messages.error(request, f"Upload to Bunny.net failed: {str(e)}")
                return

        super().save_model(request, obj, form, change)


    def bunny_status_preview(self, obj):
        if obj.bunny_video_id:
            return "Uploaded"
        return "No Video"

    bunny_status_preview.short_description = "Video Status"

    def bunny_player_preview(self, obj):
        if obj.bunny_video_id:
            embed_url = f"https://iframe.mediadelivery.net/embed/{settings.BUNNY_STREAM_LIBRARY_ID}/{obj.bunny_video_id}"
            return format_html(
                '''
                <div style="position:relative;padding-top:56.25%;width:100%;max-width:600px;">
                  <iframe src="{0}?autoplay=false" 
                  style="border:0;position:absolute;top:0;height:100%;width:100%;" 
                  allow="accelerometer;gyroscope;autoplay;encrypted-media;picture-in-picture;" 
                  allowfullscreen="true"></iframe>
                </div>
                <p><strong>Video ID:</strong> {1}</p>
                ''',
                embed_url,
                obj.bunny_video_id
            )
        return "No video uploaded yet."

    bunny_player_preview.short_description = "Video Player"