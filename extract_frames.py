#!/usr/bin/env python3
"""
Video Frame Extractor and Zipper

This script extracts all frames from an MP4 video using ffmpeg and then
creates a zip file containing all the extracted PNG frames.

Requirements:
- Python 3.6+
- ffmpeg installed and available in PATH
- zipfile (built-in)
- os (built-in)
- subprocess (built-in)
- argparse (built-in)
"""

import os
import subprocess
import zipfile
import argparse
import tempfile
import shutil
from pathlib import Path


def check_ffmpeg():
    """Check if ffmpeg is available in the system PATH."""
    try:
        subprocess.run(['ffmpeg', '-version'], 
                      capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def extract_frames(video_path, output_dir, frame_rate=None):
    """
    Extract all frames from the video using ffmpeg.
    
    Args:
        video_path (str): Path to the input MP4 video
        output_dir (str): Directory to save extracted frames
        frame_rate (float, optional): Frame rate for extraction (e.g., 1 for 1 fps)
    
    Returns:
        int: Number of frames extracted
    """
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # Build ffmpeg command
    cmd = [
        'ffmpeg',
        '-i', video_path,
        '-y',  # Overwrite output files
        '-vf', 'select=eq(pict_type\,I)',  # Extract only I-frames (keyframes)
    ]
    
    if frame_rate:
        cmd.extend(['-r', str(frame_rate)])
    
    # Output pattern for frames
    frame_pattern = os.path.join(output_dir, 'frame_%06d.png')
    cmd.append(frame_pattern)
    
    print(f"Extracting frames from: {video_path}")
    print(f"Output directory: {output_dir}")
    print(f"FFmpeg command: {' '.join(cmd)}")
    
    try:
        # Run ffmpeg
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        print("Frame extraction completed successfully!")
        
        # Count extracted frames
        frame_count = len([f for f in os.listdir(output_dir) if f.endswith('.png')])
        print(f"Extracted {frame_count} frames")
        return frame_count
        
    except subprocess.CalledProcessError as e:
        print(f"Error during frame extraction: {e}")
        print(f"FFmpeg stderr: {e.stderr}")
        return 0


def create_zip(frames_dir, output_zip):
    """
    Create a zip file containing all extracted frames.
    
    Args:
        frames_dir (str): Directory containing the PNG frames
        output_zip (str): Path for the output zip file
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        with zipfile.ZipFile(output_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
            # Get all PNG files in the frames directory
            png_files = [f for f in os.listdir(frames_dir) if f.endswith('.png')]
            
            if not png_files:
                print("No PNG files found to zip!")
                return False
            
            print(f"Adding {len(png_files)} frames to zip file...")
            
            for png_file in png_files:
                file_path = os.path.join(frames_dir, png_file)
                zipf.write(file_path, png_file)
            
            print(f"Zip file created successfully: {output_zip}")
            return True
            
    except Exception as e:
        print(f"Error creating zip file: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description='Extract all frames from an MP4 video and create a zip file'
    )
    parser.add_argument('-o', '--output', help='Output zip file path (default: frames.zip)')
    parser.add_argument('-d', '--temp-dir', help='Temporary directory for frames (default: auto-generated)')
    parser.add_argument('-r', '--frame-rate', type=float, help='Frame rate for extraction (e.g., 1 for 1 fps)')
    parser.add_argument('--keep-frames', action='store_true', help='Keep temporary frame files after zipping')
    
    args = parser.parse_args()
    
    # Interactive prompt for video path
    print("=== Video Frame Extractor and Zipper ===")
    print()
    
    while True:
        video_path = input("Enter the path to your MP4 video file: ").strip()
        
        # Remove quotes if user included them
        if (video_path.startswith('"') and video_path.endswith('"')) or \
           (video_path.startswith("'") and video_path.endswith("'")):
            video_path = video_path[1:-1]
        
        if not video_path:
            print("Please enter a valid file path.")
            continue
            
        if not os.path.exists(video_path):
            print(f"Error: Video file '{video_path}' not found!")
            print("Please check the path and try again.")
            continue
            
        if not video_path.lower().endswith(('.mp4', '.MP4')):
            print("Warning: File doesn't have .mp4 extension. Continue anyway? (y/n): ", end="")
            if input().lower() not in ['y', 'yes']:
                continue
        
        break
    
    print(f"Using video file: {video_path}")
    print()
    
    # Check if ffmpeg is available
    if not check_ffmpeg():
        print("Error: ffmpeg is not installed or not available in PATH!")
        print("Please install ffmpeg and try again.")
        return 1
    
    # Set output paths
    output_zip = args.output or 'frames.zip'
    temp_dir = args.temp_dir or tempfile.mkdtemp(prefix='frames_')
    
    try:
        # Extract frames
        frame_count = extract_frames(video_path, temp_dir, args.frame_rate)
        
        if frame_count == 0:
            print("No frames were extracted. Exiting.")
            return 1
        
        # Create zip file
        if create_zip(temp_dir, output_zip):
            print(f"\nSuccess! Created zip file '{output_zip}' with {frame_count} frames")
            
            # Clean up temporary files if requested
            if not args.keep_frames:
                shutil.rmtree(temp_dir)
                print(f"Cleaned up temporary directory: {temp_dir}")
            else:
                print(f"Temporary frames kept in: {temp_dir}")
        else:
            print("Failed to create zip file!")
            return 1
            
    except KeyboardInterrupt:
        print("\nOperation cancelled by user")
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}")
        return 1
    
    return 0


if __name__ == '__main__':
    exit(main())
