#!/usr/bin/env python3
"""Create a sample video for testing ASCII video player."""

import cv2
import numpy as np


def create_sample_video(output_path: str = "sample.mp4", duration: int = 5, fps: int = 30):
    """Create a sample video with moving shapes for testing.

    Args:
        output_path: Output video file path
        duration: Video duration in seconds
        fps: Frames per second
    """
    width, height = 640, 480
    total_frames = duration * fps

    # Video writer
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

    print(f"Creating sample video: {output_path}")
    print(f"Resolution: {width}x{height}, Duration: {duration}s, FPS: {fps}")

    for frame_num in range(total_frames):
        # Create black background
        frame = np.zeros((height, width, 3), dtype=np.uint8)

        # Progress through animation
        t = frame_num / total_frames

        # Moving circle
        cx = int(width * (0.2 + 0.6 * np.sin(t * 4 * np.pi)))
        cy = int(height * (0.3 + 0.2 * np.cos(t * 6 * np.pi)))
        radius = int(40 + 20 * np.sin(t * 8 * np.pi))
        cv2.circle(frame, (cx, cy), radius, (255, 255, 255), -1)

        # Second moving circle (different path)
        cx2 = int(width * (0.8 - 0.5 * np.cos(t * 3 * np.pi)))
        cy2 = int(height * (0.7 - 0.3 * np.sin(t * 5 * np.pi)))
        radius2 = int(30 + 15 * np.cos(t * 7 * np.pi))
        cv2.circle(frame, (cx2, cy2), radius2, (200, 200, 200), -1)

        # Rotating rectangle
        rect_cx, rect_cy = width // 2, height // 2
        angle = t * 360 * 2
        rect_size = 80
        box = cv2.boxPoints(((rect_cx, rect_cy), (rect_size, rect_size * 0.6), angle))
        box = np.intp(box)
        cv2.drawContours(frame, [box], 0, (150, 150, 150), -1)

        # Pulsing star pattern
        star_cx, star_cy = int(width * 0.2), int(height * 0.7)
        star_size = int(20 + 15 * np.sin(t * 10 * np.pi))
        for i in range(5):
            angle_rad = (i * 72 + t * 360) * np.pi / 180
            x = int(star_cx + star_size * np.cos(angle_rad))
            y = int(star_cy + star_size * np.sin(angle_rad))
            cv2.line(frame, (star_cx, star_cy), (x, y), (255, 255, 255), 2)

        # Frame counter text
        text = f"Frame {frame_num + 1}/{total_frames}"
        cv2.putText(frame, text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (100, 100, 100), 2)

        out.write(frame)

        if (frame_num + 1) % fps == 0:
            print(f"  Progress: {(frame_num + 1) // fps}/{duration}s")

    out.release()
    print(f"Sample video created: {output_path}")


if __name__ == "__main__":
    create_sample_video()
