import os
import shutil
from celery import shared_task
from django.core.files import File
import subprocess


@shared_task
def optimize_video_task(theme_id):
    try:
        from .models import Theme
        theme = Theme.objects.get(pk=theme_id)
        if not theme.video:
            return

        local_input_path = f"/tmp/input_{theme_id}.mp4"
        local_output_path = f"/tmp/output_{theme_id}.mp4"

        with theme.video.open('rb') as remote_file:
            with open(local_input_path, 'wb') as local_file:
                shutil.copyfileobj(remote_file, local_file)

        command = [
            "ffmpeg",
            "-i", local_input_path,
            "-c", "copy",
            "-movflags", "+faststart",
            "-y",
            local_output_path
        ]
        subprocess.run(command, check=True)

        with open(local_output_path, 'rb') as optimized_file:
            theme.video.save(theme.video.name, File(optimized_file), save=True)

        if os.path.exists(local_input_path): os.remove(local_input_path)
        if os.path.exists(local_output_path): os.remove(local_output_path)

        print(f"Successfully optimized video for Theme {theme_id}")

    except Theme.DoesNotExist:
        print(f"Theme {theme_id} not found.")
    except Exception as e:
        print(f"Error processing video: {e}")
        if os.path.exists(local_input_path): os.remove(local_input_path)