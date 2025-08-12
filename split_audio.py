"""
Audio Splitting Utilities - Functions for chunking large audio files.

This module provides utilities for splitting large audio files into manageable chunks
to facilitate processing with memory constraints and enable parallel processing.
"""

import math
import os
from typing import List

from pydub import AudioSegment


def split_audio(
    input_file: str, 
    chunk_length_ms: int = 10*60*1000, 
    output_dir: str = "chunks"
) -> List[str]:
    """
    Split the input audio file into chunks of specified length.
    
    This function takes a large audio file and splits it into smaller, manageable
    chunks. Each chunk is saved as a separate WAV file in the output directory.
    This is useful for processing very long audio files that might exceed memory
    constraints or for enabling parallel processing of different sections.
    
    Args:
        input_file: Path to the input audio file (supports various formats)
        chunk_length_ms: Length of each chunk in milliseconds (default: 10 minutes)
        output_dir: Directory to store the audio chunks (will be created if it doesn't exist)
        
    Returns:
        List of chunk file paths that were created
        
    Raises:
        FileNotFoundError: If the input file doesn't exist
        OSError: If there are issues with file I/O or directory creation
        ValueError: If chunk_length_ms is not positive
        
    Example:
        >>> chunk_files = split_audio("long_song.mp3", chunk_length_ms=5*60*1000)
        >>> print(f"Created {len(chunk_files)} chunks")
        Created 12 chunks
        
    Note:
        The function automatically creates the output directory if it doesn't exist.
        Chunk files are named sequentially as chunk_1.wav, chunk_2.wav, etc.
        The last chunk may be shorter than the specified length if the audio
        doesn't divide evenly.
    """
    # Input validation
    if not os.path.exists(input_file):
        raise FileNotFoundError(f"Input file not found: {input_file}")
    
    if chunk_length_ms <= 0:
        raise ValueError("Chunk length must be positive")
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Load audio file
    print(f"Loading audio file: {input_file}")
    audio = AudioSegment.from_file(input_file)
    total_length = len(audio)
    
    # Calculate number of chunks needed
    num_chunks = math.ceil(total_length / chunk_length_ms)
    chunk_files = []
    
    print(f"Splitting {input_file} into {num_chunks} chunks of {chunk_length_ms/1000/60:.1f} minutes each")
    
    # Process each chunk
    for i in range(num_chunks):
        start = i * chunk_length_ms
        end = min((i + 1) * chunk_length_ms, total_length)
        chunk = audio[start:end]
        
        # Generate chunk filename
        chunk_filename = os.path.join(output_dir, f"chunk_{i+1}.wav")
        
        # Export chunk as WAV
        chunk.export(chunk_filename, format="wav")
        chunk_files.append(chunk_filename)
        
        # Progress feedback
        chunk_duration = len(chunk) / 1000.0  # Convert to seconds
        print(f"Created chunk {i+1}/{num_chunks}: {chunk_filename} ({chunk_duration:.1f}s)")
    
    print(f"Audio splitting complete. {len(chunk_files)} chunks created in {output_dir}")
    return chunk_files


def get_audio_info(input_file: str) -> dict:
    """
    Get information about an audio file.
    
    Args:
        input_file: Path to the audio file
        
    Returns:
        Dictionary containing audio file information
        
    Raises:
        FileNotFoundError: If the input file doesn't exist
    """
    if not os.path.exists(input_file):
        raise FileNotFoundError(f"Input file not found: {input_file}")
    
    audio = AudioSegment.from_file(input_file)
    
    return {
        'duration_ms': len(audio),
        'duration_seconds': len(audio) / 1000.0,
        'duration_minutes': len(audio) / 1000.0 / 60.0,
        'channels': audio.channels,
        'sample_width': audio.sample_width,
        'frame_rate': audio.frame_rate,
        'file_size_mb': os.path.getsize(input_file) / (1024 * 1024)
    }


def estimate_chunk_count(input_file: str, chunk_length_ms: int) -> int:
    """
    Estimate the number of chunks that will be created.
    
    Args:
        input_file: Path to the input audio file
        chunk_length_ms: Length of each chunk in milliseconds
        
    Returns:
        Estimated number of chunks
        
    Raises:
        FileNotFoundError: If the input file doesn't exist
    """
    if not os.path.exists(input_file):
        raise FileNotFoundError(f"Input file not found: {input_file}")
    
    audio = AudioSegment.from_file(input_file)
    total_length = len(audio)
    
    return math.ceil(total_length / chunk_length_ms)


def validate_chunk_parameters(chunk_length_ms: int, min_chunk_ms: int = 1000) -> bool:
    """
    Validate chunk parameters for reasonable values.
    
    Args:
        chunk_length_ms: Length of each chunk in milliseconds
        min_chunk_ms: Minimum allowed chunk length in milliseconds
        
    Returns:
        True if parameters are valid, False otherwise
    """
    if chunk_length_ms < min_chunk_ms:
        print(f"Warning: Chunk length {chunk_length_ms}ms is very short. "
              f"Minimum recommended: {min_chunk_ms}ms")
        return False
    
    if chunk_length_ms > 60 * 60 * 1000:  # 1 hour
        print(f"Warning: Chunk length {chunk_length_ms}ms is very long. "
              "This may cause memory issues.")
        return False
    
    return True


if __name__ == "__main__":
    # Example usage and testing
    input_audio = "jump_king_mori.m4a"  # Change this to your input file if needed
    chunk_length_minutes = 10  # Change this to your preferred chunk length in minutes
    output_dir = "chunks"  # Change this to your preferred output directory
    
    # Validate parameters
    chunk_length_ms = chunk_length_minutes * 60 * 1000
    if not validate_chunk_parameters(chunk_length_ms):
        print("Parameter validation failed. Please adjust your settings.")
        exit(1)
    
    # Get audio file information
    try:
        audio_info = get_audio_info(input_audio)
        print(f"Audio file info:")
        print(f"  Duration: {audio_info['duration_minutes']:.1f} minutes")
        print(f"  Size: {audio_info['file_size_mb']:.1f} MB")
        print(f"  Channels: {audio_info['channels']}")
        print(f"  Sample rate: {audio_info['frame_rate']} Hz")
        
        # Estimate chunk count
        estimated_chunks = estimate_chunk_count(input_audio, chunk_length_ms)
        print(f"  Estimated chunks: {estimated_chunks}")
        
    except FileNotFoundError:
        print(f"Error: Input file '{input_audio}' not found.")
        print("Please update the input_audio variable with a valid file path.")
        exit(1)
    
    # Split the audio
    try:
        chunk_files = split_audio(
            input_audio,
            chunk_length_ms=chunk_length_ms,
            output_dir=output_dir
        )
        print(f"Successfully created {len(chunk_files)} chunks:")
        for chunk_file in chunk_files:
            print(f"  - {chunk_file}")
            
    except Exception as e:
        print(f"Error during audio splitting: {e}")
        exit(1) 