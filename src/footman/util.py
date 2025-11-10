import subprocess


def generate_video_thumbnail(video_path: str, thumbnail_path: str, time: str = "00:00:01") -> None:
    """
    Generate a thumbnail image for a video file using ffmpeg.

    :param video_path: Path to the input video file.
    :param thumbnail_path: Path to save the output thumbnail image.
    :param time: Timestamp in the video to capture the thumbnail (format HH:MM:SS).
    """
    command = [
        "ffmpeg",
        "-ss", time,
        "-i", video_path,
        "-vframes", "1",
        "-q:v", "2",
        thumbnail_path
    ]
    subprocess.run(command, check=True)