#!/usr/bin/env python3
"""ASCII Video Player - Display videos as ASCII art in the terminal."""

import argparse
import os
import sys
import time
from typing import Optional

import cv2
import numpy as np

# ASCII characters from darkest to lightest
ASCII_CHARS_DETAILED = "@%#*+=-:. "
ASCII_CHARS_SIMPLE = "@#$%&*o+=-:. "
ASCII_CHARS_BLOCKS = "\u2588\u2593\u2592\u2591 "  # Full block characters

# Default: balanced character set for visibility
ASCII_CHARS = " .:-=+*#%@"


def get_terminal_size() -> tuple[int, int]:
    """Get terminal dimensions (columns, rows)."""
    try:
        size = os.get_terminal_size()
        return size.columns, size.lines
    except OSError:
        return 80, 24


def frame_to_ascii(
    frame: np.ndarray,
    width: int,
    height: int,
    ascii_chars: str = ASCII_CHARS,
) -> str:
    """Convert a video frame to ASCII art string.

    Args:
        frame: BGR image from OpenCV
        width: Target ASCII width (characters)
        height: Target ASCII height (lines)
        ascii_chars: Character set from dark to light

    Returns:
        ASCII art string representation of the frame
    """
    # Convert to grayscale
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Resize to target dimensions
    # Note: Terminal characters are typically ~2x taller than wide
    # So we adjust the height calculation
    resized = cv2.resize(gray, (width, height), interpolation=cv2.INTER_AREA)

    # Map pixel values to ASCII characters
    # Normalize to range [0, len(ascii_chars) - 1]
    normalized = (resized / 255.0 * (len(ascii_chars) - 1)).astype(int)

    # Build ASCII string
    lines = []
    for row in normalized:
        line = "".join(ascii_chars[pixel] for pixel in row)
        lines.append(line)

    return "\n".join(lines)


def clear_screen():
    """Clear terminal screen."""
    # Use ANSI escape sequence for efficiency
    print("\033[2J\033[H", end="", flush=True)


def move_cursor_home():
    """Move cursor to top-left without clearing."""
    print("\033[H", end="", flush=True)


def hide_cursor():
    """Hide terminal cursor."""
    print("\033[?25l", end="", flush=True)


def show_cursor():
    """Show terminal cursor."""
    print("\033[?25h", end="", flush=True)


def play_video(
    video_path: str,
    width: Optional[int] = None,
    height: Optional[int] = None,
    fps: Optional[float] = None,
    ascii_chars: str = ASCII_CHARS,
    loop: bool = False,
    invert: bool = False,
) -> None:
    """Play video as ASCII art in terminal.

    Args:
        video_path: Path to video file
        width: ASCII width (auto-detect from terminal if None)
        height: ASCII height (auto-detect from terminal if None)
        fps: Playback FPS (use video's FPS if None)
        ascii_chars: Character set from dark to light
        loop: Loop video playback
        invert: Invert brightness (for light terminals)
    """
    # Open video
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Error: Cannot open video '{video_path}'")
        sys.exit(1)

    # Get video properties
    video_fps = cap.get(cv2.CAP_PROP_FPS) or 30
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    video_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    video_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    aspect_ratio = video_width / video_height if video_height > 0 else 16/9

    # Use specified FPS or video's FPS
    playback_fps = fps if fps else video_fps
    frame_delay = 1.0 / playback_fps

    # Determine output dimensions
    term_width, term_height = get_terminal_size()

    if width is None and height is None:
        # Auto-fit to terminal with some margin
        # Leave room for status line
        max_width = term_width - 2
        max_height = term_height - 3

        # Calculate dimensions maintaining aspect ratio
        # Terminal chars are ~2x taller than wide, so we compensate
        char_aspect_ratio = 0.5  # Character height/width ratio

        # Try fitting by width first
        width = min(max_width, 120)  # Cap at 120 for readability
        height = int(width / aspect_ratio * char_aspect_ratio)

        # If height exceeds terminal, scale down
        if height > max_height:
            height = max_height
            width = int(height * aspect_ratio / char_aspect_ratio)
    elif width is None:
        width = int(height * aspect_ratio / 0.5)
    elif height is None:
        height = int(width / aspect_ratio * 0.5)

    # Invert characters if requested
    chars = ascii_chars[::-1] if invert else ascii_chars

    print(f"Video: {video_path}")
    print(f"Original: {video_width}x{video_height} @ {video_fps:.1f} FPS")
    print(f"ASCII: {width}x{height} @ {playback_fps:.1f} FPS")
    print(f"Total frames: {total_frames}")
    print("\nPress Ctrl+C to stop\n")
    time.sleep(2)

    clear_screen()
    hide_cursor()

    try:
        frame_count = 0
        start_time = time.time()

        while True:
            ret, frame = cap.read()

            if not ret:
                if loop:
                    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    continue
                else:
                    break

            frame_start = time.time()

            # Convert frame to ASCII
            ascii_frame = frame_to_ascii(frame, width, height, chars)

            # Display
            move_cursor_home()
            print(ascii_frame)

            # Status line
            elapsed = time.time() - start_time
            actual_fps = frame_count / elapsed if elapsed > 0 else 0
            progress = (frame_count / total_frames * 100) if total_frames > 0 else 0
            print(f"\nFrame: {frame_count:5d}/{total_frames} | FPS: {actual_fps:.1f} | Progress: {progress:.1f}%", end="")

            frame_count += 1

            # Frame rate control
            frame_time = time.time() - frame_start
            sleep_time = frame_delay - frame_time
            if sleep_time > 0:
                time.sleep(sleep_time)

    except KeyboardInterrupt:
        pass
    finally:
        show_cursor()
        cap.release()
        print("\n\nPlayback stopped.")


def play_webcam(
    width: Optional[int] = None,
    height: Optional[int] = None,
    fps: float = 15.0,
    ascii_chars: str = ASCII_CHARS,
    invert: bool = False,
    camera_id: int = 0,
) -> None:
    """Play webcam feed as ASCII art.

    Args:
        width: ASCII width (auto-detect if None)
        height: ASCII height (auto-detect if None)
        fps: Target FPS
        ascii_chars: Character set
        invert: Invert brightness
        camera_id: Camera device ID
    """
    cap = cv2.VideoCapture(camera_id)
    if not cap.isOpened():
        print(f"Error: Cannot open camera {camera_id}")
        sys.exit(1)

    frame_delay = 1.0 / fps

    # Get terminal size
    term_width, term_height = get_terminal_size()

    if width is None:
        width = min(term_width - 2, 100)
    if height is None:
        height = min(term_height - 3, int(width * 0.5 * 9/16))

    chars = ascii_chars[::-1] if invert else ascii_chars

    print(f"Webcam ASCII mode: {width}x{height} @ {fps:.1f} FPS")
    print("Press Ctrl+C to stop\n")
    time.sleep(1)

    clear_screen()
    hide_cursor()

    try:
        frame_count = 0
        start_time = time.time()

        while True:
            frame_start = time.time()

            ret, frame = cap.read()
            if not ret:
                continue

            # Flip horizontally for mirror effect
            frame = cv2.flip(frame, 1)

            ascii_frame = frame_to_ascii(frame, width, height, chars)

            move_cursor_home()
            print(ascii_frame)

            frame_count += 1
            elapsed = time.time() - start_time
            actual_fps = frame_count / elapsed if elapsed > 0 else 0
            print(f"\nFPS: {actual_fps:.1f} | Press Ctrl+C to stop", end="")

            frame_time = time.time() - frame_start
            sleep_time = frame_delay - frame_time
            if sleep_time > 0:
                time.sleep(sleep_time)

    except KeyboardInterrupt:
        pass
    finally:
        show_cursor()
        cap.release()
        print("\n\nWebcam stopped.")


def main():
    parser = argparse.ArgumentParser(
        description="ASCII Video Player - Display videos as ASCII art in terminal",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s video.mp4                    # Play video with auto settings
  %(prog)s video.mp4 -w 80 -h 40        # Custom size
  %(prog)s video.mp4 --fps 15           # Custom framerate
  %(prog)s video.mp4 --invert           # Invert for light terminals
  %(prog)s video.mp4 --loop             # Loop playback
  %(prog)s --webcam                     # Use webcam
  %(prog)s video.mp4 --chars " .oO@"    # Custom characters
        """
    )

    parser.add_argument(
        "video",
        nargs="?",
        help="Path to video file"
    )
    parser.add_argument(
        "-w", "--width",
        type=int,
        default=None,
        help="ASCII width in characters (auto-detect if not specified)"
    )
    parser.add_argument(
        "-H", "--height",
        type=int,
        default=None,
        help="ASCII height in lines (auto-detect if not specified)"
    )
    parser.add_argument(
        "--fps",
        type=float,
        default=None,
        help="Playback FPS (use video's FPS if not specified)"
    )
    parser.add_argument(
        "--chars",
        type=str,
        default=ASCII_CHARS,
        help="ASCII characters from dark to light (default: ' .:-=+*#%%@')"
    )
    parser.add_argument(
        "--invert",
        action="store_true",
        help="Invert brightness (for light terminal backgrounds)"
    )
    parser.add_argument(
        "--loop",
        action="store_true",
        help="Loop video playback"
    )
    parser.add_argument(
        "--webcam",
        action="store_true",
        help="Use webcam instead of video file"
    )
    parser.add_argument(
        "--camera-id",
        type=int,
        default=0,
        help="Camera device ID for webcam mode (default: 0)"
    )

    args = parser.parse_args()

    if args.webcam:
        play_webcam(
            width=args.width,
            height=args.height,
            fps=args.fps or 15.0,
            ascii_chars=args.chars,
            invert=args.invert,
            camera_id=args.camera_id,
        )
    elif args.video:
        if not os.path.exists(args.video):
            print(f"Error: Video file '{args.video}' not found")
            sys.exit(1)

        play_video(
            video_path=args.video,
            width=args.width,
            height=args.height,
            fps=args.fps,
            ascii_chars=args.chars,
            loop=args.loop,
            invert=args.invert,
        )
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
