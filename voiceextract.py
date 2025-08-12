#!/usr/bin/env python3
"""
Voice Extractor - A CLI tool for extracting vocals and accompaniment from audio/video files.

This module provides a command-line interface for processing audio and video files
using Spleeter for AI-powered audio separation. It supports chunked processing
for large files and can merge extracted audio back with video files.
"""

import argparse
import logging
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import List, Optional, Tuple

from batch_spleeter import split_audio, spleeter_process_cli, combine_chunks, chunk_sort_key

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main() -> None:
    """
    Main entry point for the Voice Extractor CLI tool.
    
    Parses command line arguments and orchestrates the audio/video processing workflow.
    Handles input validation, audio extraction, chunking, AI separation, and output generation.
    """
    try:
        args = parse_arguments()
        setup_logging(args)
        
        logger.info("Starting Voice Extractor processing")
        logger.info(f"Input file: {args.input_file}")
        logger.info(f"Output directory: {args.output_dir}")
        logger.info(f"Model: {args.model}")
        logger.info(f"Chunk length (minutes): {args.chunk_length}")
        logger.info(f"Input type: {args.input_type}")
        logger.info(f"Merge option: {args.merge}")
        logger.info(f"Video output: {args.video_output}")
        logger.info(f"Keep chunks: {args.keep_chunks}")

        # Validate input file
        if not os.path.exists(args.input_file):
            logger.error(f"Input file not found: {args.input_file}")
            exit(1)

        # Handle input type and extract audio if needed
        working_audio, video_no_audio = handle_input_type(args)
        
        # Check FFmpeg availability if video processing is needed
        if args.input_type == 'video':
            check_ffmpeg_availability()

        # Process the audio/video
        process_audio_video(args, working_audio, video_no_audio)

        # Cleanup unless --keep-chunks is set
        if not args.keep_chunks:
            cleanup_intermediate_files(args.output_dir)
        else:
            logger.info("Intermediate folders kept (--keep-chunks set).")

        logger.info("Voice Extractor processing completed successfully")

    except KeyboardInterrupt:
        logger.warning("Process interrupted by user. Cleaning up...")
        cleanup_on_interrupt(args)
        exit(130)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        exit(1)


def parse_arguments() -> argparse.Namespace:
    """
    Parse command line arguments for the Voice Extractor tool.
    
    Returns:
        argparse.Namespace: Parsed command line arguments
        
    Raises:
        SystemExit: If required arguments are missing or invalid
    """
    parser = argparse.ArgumentParser(
        description='Extract vocals and accompaniment from audio/video files.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s input.wav --input-type audio
  %(prog)s video.mp4 --input-type video --merge vocal
  %(prog)s song.mp3 --input-type audio --chunk-length 15 --keep-chunks
        """
    )
    
    parser.add_argument(
        'input_file',
        help='Input audio or video file (e.g., input.mp4)'
    )
    parser.add_argument(
        '-o', '--output-dir',
        default='.',
        help='Output directory (default: current directory)'
    )
    parser.add_argument(
        '-m', '--model',
        default='spleeter:2stems',
        help='Spleeter model to use (default: spleeter:2stems)'
    )
    parser.add_argument(
        '--chunk-length',
        type=int,
        default=10,
        help='Chunk length in minutes (default: 10)'
    )
    parser.add_argument(
        '--keep-chunks',
        action='store_true',
        help='Keep intermediate chunk and spleeter_chunk folders (default: delete after processing)'
    )
    parser.add_argument(
        '--input-type',
        choices=['audio', 'video'],
        required=True,
        help='Specify if the input file is audio or video.'
    )
    parser.add_argument(
        '--merge',
        choices=['vocal', 'accompaniment', 'none'],
        default='none',
        help='If input is video, merge the selected output audio (vocal/accompaniment) back with the video (default: none).'
    )
    parser.add_argument(
        '--video-output',
        default=None,
        help='Output video file name if merging audio back with video.'
    )
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )
    
    return parser.parse_args()


def setup_logging(args: argparse.Namespace) -> None:
    """
    Configure logging based on command line arguments.
    
    Args:
        args: Parsed command line arguments
    """
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
        logger.setLevel(logging.DEBUG)


def handle_input_type(args: argparse.Namespace) -> Tuple[str, Optional[str]]:
    """
    Handle different input types and extract audio from video if needed.
    
    Args:
        args: Parsed command line arguments
        
    Returns:
        Tuple containing the working audio file path and optional video without audio path
        
    Raises:
        subprocess.CalledProcessError: If FFmpeg operations fail
    """
    working_audio = args.input_file
    video_no_audio = None
    
    if args.input_type == 'video':
        logger.info('Processing video input - extracting audio...')
        base_name = os.path.splitext(os.path.basename(args.input_file))[0]
        extracted_audio = os.path.join(args.output_dir, f'{base_name}_extracted_audio.wav')
        video_no_audio = os.path.join(args.output_dir, f'{base_name}_noaudio.mp4')
        
        # Extract audio from video
        logger.info('Extracting audio from video using ffmpeg...')
        subprocess.run([
            'ffmpeg', '-y', '-i', args.input_file, '-vn', '-acodec', 'pcm_s16le', extracted_audio
        ], check=True)
        
        # Create video without audio
        logger.info('Creating video without audio using ffmpeg...')
        subprocess.run([
            'ffmpeg', '-y', '-i', args.input_file, '-an', video_no_audio
        ], check=True)
        
        working_audio = extracted_audio
        logger.info(f'Audio extracted to {extracted_audio}')
        logger.info(f'Video without audio saved as {video_no_audio}')
    else:
        logger.info('Input is audio, proceeding with audio processing.')
    
    return working_audio, video_no_audio


def check_ffmpeg_availability() -> None:
    """
    Check if FFmpeg is available in the system PATH.
    
    Raises:
        SystemExit: If FFmpeg is not found
    """
    logger.info('Checking for ffmpeg in PATH...')
    if shutil.which('ffmpeg') is None:
        logger.error('FFmpeg is required for video input but was not found in your PATH.')
        logger.error('Please install ffmpeg and ensure it is available in your system PATH.')
        exit(1)
    logger.info('FFmpeg found.')


def process_audio_video(args: argparse.Namespace, working_audio: str, video_no_audio: Optional[str]) -> None:
    """
    Process audio/video files through the complete workflow.
    
    Args:
        args: Parsed command line arguments
        working_audio: Path to the audio file to process
        video_no_audio: Path to video without audio (if processing video)
        
    Raises:
        subprocess.CalledProcessError: If any processing step fails
    """
    chunks_dir = os.path.join(args.output_dir, 'chunks')
    spleeter_out_dir = os.path.join(args.output_dir, 'spleeter_chunks')
    os.makedirs(spleeter_out_dir, exist_ok=True)

    # Step 1: Split audio into chunks
    chunk_files = handle_audio_chunking(working_audio, chunks_dir, args.chunk_length)
    
    # Step 2: Process chunks with Spleeter
    chunk_output_dirs = handle_spleeter_processing(chunk_files, spleeter_out_dir, args.model)
    
    # Step 3: Combine processed chunks
    handle_chunk_combination(chunk_output_dirs, args.output_dir)
    
    # Step 4: Handle video merging if requested
    if args.input_type == 'video' and args.merge in ['vocal', 'accompaniment']:
        handle_video_merging(args, video_no_audio)


def handle_audio_chunking(working_audio: str, chunks_dir: str, chunk_length_minutes: int) -> List[str]:
    """
    Handle audio chunking with progress tracking.
    
    Args:
        working_audio: Path to the audio file to chunk
        chunks_dir: Directory to store audio chunks
        chunk_length_minutes: Length of each chunk in minutes
        
    Returns:
        List of chunk file paths
    """
    done_file = os.path.join(chunks_dir, 'done.txt')
    
    if os.path.exists(done_file):
        logger.info('Chunks already created, skipping splitting.')
        chunk_files = [
            os.path.join(chunks_dir, f) for f in os.listdir(chunks_dir)
            if f.endswith('.wav')
        ]
        chunk_files.sort(key=chunk_sort_key)
        logger.info(f"Found {len(chunk_files)} chunk files.")
    else:
        logger.info(f"Splitting audio into chunks of {chunk_length_minutes} minutes...")
        chunk_files = split_audio(
            working_audio,
            chunk_length_ms=chunk_length_minutes*60*1000,
            output_dir=chunks_dir
        )
        logger.info(f'Chunks created and done.txt written. {len(chunk_files)} chunks generated.')
    
    return chunk_files


def handle_spleeter_processing(chunk_files: List[str], spleeter_out_dir: str, model: str) -> List[str]:
    """
    Handle Spleeter processing with progress tracking.
    
    Args:
        chunk_files: List of chunk file paths to process
        spleeter_out_dir: Output directory for Spleeter results
        model: Spleeter model to use
        
    Returns:
        List of output directory paths for each chunk
        
    Raises:
        subprocess.CalledProcessError: If Spleeter processing fails
    """
    spleeter_done_file = os.path.join(spleeter_out_dir, 'done.txt')
    chunk_output_dirs = []
    
    if os.path.exists(spleeter_done_file):
        logger.info('Spleeter processing already done, skipping.')
        for chunk_file in chunk_files:
            chunk_name = os.path.splitext(os.path.basename(chunk_file))[0]
            chunk_out_dir = os.path.join(spleeter_out_dir, chunk_name)
            chunk_output_dirs.append(chunk_out_dir)
        logger.info(f"Found {len(chunk_output_dirs)} spleeter chunk output directories.")
    else:
        logger.info('Running Spleeter on each chunk...')
        for chunk_file in chunk_files:
            chunk_name = os.path.splitext(os.path.basename(chunk_file))[0]
            chunk_out_dir = os.path.join(spleeter_out_dir, chunk_name)
            os.makedirs(chunk_out_dir, exist_ok=True)
            logger.info(f"Processing chunk: {chunk_file} -> {chunk_out_dir}")
            spleeter_process_cli_with_model(chunk_file, chunk_out_dir, model)
            chunk_output_dirs.append(chunk_out_dir)
        
        with open(spleeter_done_file, 'w') as f:
            f.write('done\n')
        logger.info('Spleeter processing done and done.txt written.')
    
    return chunk_output_dirs


def handle_chunk_combination(chunk_output_dirs: List[str], output_dir: str) -> None:
    """
    Handle combining processed chunks into final output files.
    
    Args:
        chunk_output_dirs: List of directories containing processed chunks
        output_dir: Output directory for final files
    """
    combine_done_file = os.path.join(output_dir, 'done.txt')
    
    if os.path.exists(combine_done_file):
        logger.info('Chunk merging already completed previously. Skipping combining step.')
    else:
        logger.info('Combining all vocals and accompaniments...')
        vocal_wav = os.path.join(output_dir, 'vocal.wav')
        accompaniment_wav = os.path.join(output_dir, 'accompaniment.wav')
        
        combine_chunks(chunk_output_dirs, 'vocals', vocal_wav)
        combine_chunks(chunk_output_dirs, 'accompaniment', accompaniment_wav)
        
        with open(combine_done_file, 'w') as f:
            f.write('done\n')
        logger.info('Chunk merging complete.')


def handle_video_merging(args: argparse.Namespace, video_no_audio: Optional[str]) -> None:
    """
    Handle merging extracted audio back with video files.
    
    Args:
        args: Parsed command line arguments
        video_no_audio: Path to video without audio
        
    Raises:
        subprocess.CalledProcessError: If video merging fails
    """
    if not video_no_audio:
        logger.error("Video without audio not found for merging")
        return
        
    logger.info(f"Preparing to merge {args.merge} audio with video...")
    
    # Determine which audio to merge
    if args.merge == 'vocal':
        audio_to_merge = os.path.join(args.output_dir, 'vocal.wav')
    else:
        audio_to_merge = os.path.join(args.output_dir, 'accompaniment.wav')
    
    video_output = args.video_output or os.path.join(
        args.output_dir,
        f'{os.path.splitext(os.path.basename(args.input_file))[0]}_{args.merge}.mp4'
    )
    
    merge_done_file = os.path.join(args.output_dir, 'merge_done.txt')
    
    # Check if merge is already done
    if os.path.exists(audio_to_merge) and os.path.exists(merge_done_file):
        logger.info(f"Merge already completed previously. Skipping merging step. Output: {video_output}")
        return
    
    # Select audio and video codec based on output extension
    ext = os.path.splitext(video_output)[1].lower()
    ffmpeg_cmd = build_ffmpeg_merge_command(video_no_audio, audio_to_merge, video_output, ext)
    
    logger.info(f"Merging {args.merge} audio with video using ffmpeg...")
    try:
        subprocess.run(ffmpeg_cmd, check=True)
        logger.info(f"Merged {args.merge} audio with video. Output saved as {video_output}")
        with open(merge_done_file, 'w') as f:
            f.write('done\n')
    except subprocess.CalledProcessError as e:
        logger.error(f"Merging failed: {e}")
        raise


def build_ffmpeg_merge_command(video_input: str, audio_input: str, video_output: str, extension: str) -> List[str]:
    """
    Build FFmpeg command for merging video and audio.
    
    Args:
        video_input: Path to video file without audio
        audio_input: Path to audio file to merge
        video_output: Output video file path
        extension: Output file extension
        
    Returns:
        List of command arguments for subprocess.run
    """
    if extension == '.webm':
        audio_codec = 'libopus'
        video_codec = 'libvpx-vp9'
        video_bitrate = '2M'
        return [
            'ffmpeg', '-y', '-i', video_input, '-i', audio_input,
            '-c:v', video_codec, '-b:v', video_bitrate, '-c:a', audio_codec,
            '-map', '0:v:0', '-map', '1:a:0', video_output
        ]
    elif extension == '.mp4':
        audio_codec = 'aac'
        return [
            'ffmpeg', '-y', '-i', video_input, '-i', audio_input,
            '-c:v', 'copy', '-c:a', audio_codec, '-strict', 'experimental',
            '-map', '0:v:0', '-map', '1:a:0', video_output
        ]
    else:
        audio_codec = 'aac'  # Default to AAC for other formats
        return [
            'ffmpeg', '-y', '-i', video_input, '-i', audio_input,
            '-c:v', 'copy', '-c:a', audio_codec, '-strict', 'experimental',
            '-map', '0:v:0', '-map', '1:a:0', video_output
        ]


def cleanup_intermediate_files(output_dir: str) -> None:
    """
    Clean up intermediate processing files and directories.
    
    Args:
        output_dir: Output directory containing intermediate files
    """
    import shutil
    for folder in ['chunks', 'spleeter_chunks']:
        folder_path = os.path.join(output_dir, folder)
        if os.path.exists(folder_path):
            shutil.rmtree(folder_path)
            logger.info(f'Deleted intermediate folder: {folder_path}')


def cleanup_on_interrupt(args: argparse.Namespace) -> None:
    """
    Clean up intermediate files when processing is interrupted.
    
    Args:
        args: Parsed command line arguments
    """
    try:
        if not args.keep_chunks:
            cleanup_intermediate_files(args.output_dir)
            logger.info('Intermediate folders deleted due to interruption.')
    except Exception as e:
        logger.error(f'Cleanup failed: {e}')


def spleeter_process_cli_with_model(chunk_file: str, output_dir: str, model: str) -> None:
    """
    Process audio chunk with Spleeter using specified model.
    
    Args:
        chunk_file: Path to audio chunk file
        output_dir: Output directory for separated audio
        model: Spleeter model to use
        
    Raises:
        subprocess.CalledProcessError: If Spleeter processing fails
    """
    subprocess.run([
        'spleeter', 'separate',
        '-p', model,
        '-o', output_dir,
        chunk_file
    ], check=True)


if __name__ == '__main__':
    main() 