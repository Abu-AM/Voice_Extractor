"""
Batch Spleeter - Core processing logic for audio separation.

This module provides the core functionality for processing audio files with Spleeter,
including audio chunking, AI-powered separation, and chunk recombination.
"""

import math
import os
import re
import subprocess
from typing import List, Optional

from pydub import AudioSegment
from spleeter.separator import Separator


def split_audio(
    input_file: str, 
    chunk_length_ms: int = 10*60*1000, 
    output_dir: str = "chunks"
) -> List[str]:
    """
    Split the input audio file into chunks of specified length.
    
    Args:
        input_file: Path to the input audio file
        chunk_length_ms: Length of each chunk in milliseconds (default: 10 minutes)
        output_dir: Directory to store the audio chunks
        
    Returns:
        List of chunk file paths
        
    Raises:
        FileNotFoundError: If input file doesn't exist
        OSError: If there are issues with file I/O
    """
    if not os.path.exists(input_file):
        raise FileNotFoundError(f"Input file not found: {input_file}")
    
    # Load audio file
    audio = AudioSegment.from_file(input_file)
    total_length = len(audio)
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Calculate number of chunks needed
    num_chunks = math.ceil(total_length / chunk_length_ms)
    chunk_files = []
    
    print(f"Splitting {input_file} into {num_chunks} chunks...")
    
    # Process each chunk
    for i in range(num_chunks):
        start = i * chunk_length_ms
        end = min((i + 1) * chunk_length_ms, total_length)
        chunk = audio[start:end]
        
        chunk_filename = os.path.join(output_dir, f"chunk_{i+1}.wav")
        chunk.export(chunk_filename, format="wav")
        chunk_files.append(chunk_filename)
        
        print(f"Created chunk {i+1}/{num_chunks}: {chunk_filename}")
    
    # Create done.txt to indicate completion
    done_file = os.path.join(output_dir, "done.txt")
    with open(done_file, "w") as f:
        f.write("done\n")
    
    print(f"Audio splitting complete. {len(chunk_files)} chunks created in {output_dir}")
    return chunk_files


def spleeter_process_cli(chunk_file: str, output_dir: str) -> None:
    """
    Process audio chunk using Spleeter CLI interface.
    
    Args:
        chunk_file: Path to the audio chunk file to process
        output_dir: Output directory for separated audio
        
    Raises:
        subprocess.CalledProcessError: If Spleeter processing fails
        FileNotFoundError: If chunk file doesn't exist
    """
    if not os.path.exists(chunk_file):
        raise FileNotFoundError(f"Chunk file not found: {chunk_file}")
    
    print(f"Processing {chunk_file} with Spleeter...")
    
    # Run Spleeter separation
    subprocess.run([
        'spleeter', 'separate',
        '-p', 'spleeter:2stems',
        '-o', output_dir,
        chunk_file
    ], check=True)
    
    print(f"Spleeter processing complete for {chunk_file}")


def combine_chunks(chunk_dirs: List[str], stem: str, output_file: str) -> None:
    """
    Combine processed audio chunks back into a complete track.
    
    Args:
        chunk_dirs: List of directories containing processed chunks
        stem: Audio stem to combine ('vocals' or 'accompaniment')
        output_file: Output file path for the combined audio
        
    Raises:
        FileNotFoundError: If required chunk files are not found
        OSError: If there are issues with file I/O
    """
    if not chunk_dirs:
        print(f"No chunk directories provided for {stem} combination")
        return
    
    print(f"Combining {stem} chunks...")
    
    combined: Optional[AudioSegment] = None
    processed_chunks = 0
    
    for chunk_dir in chunk_dirs:
        chunk_name = os.path.basename(chunk_dir)
        subdir = os.path.join(chunk_dir, chunk_name)
        stem_path = os.path.join(subdir, f"{stem}.wav")
        
        if os.path.exists(stem_path):
            try:
                audio = AudioSegment.from_wav(stem_path)
                if combined is None:
                    combined = audio
                else:
                    combined += audio
                processed_chunks += 1
                print(f"Added {chunk_name} to {stem} track")
            except Exception as e:
                print(f"Warning: Could not process {stem_path}: {e}")
        else:
            print(f"Warning: {stem_path} not found")
    
    if combined:
        # Ensure output directory exists
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        # Export combined audio
        combined.export(output_file, format="wav")
        print(f"Combined {stem} exported to {output_file} ({processed_chunks} chunks)")
    else:
        print(f"No {stem}.wav files found to combine.")


def chunk_sort_key(path: str) -> int:
    """
    Extract the numeric index from chunk filename for proper sorting.
    
    Args:
        path: File path containing chunk filename
        
    Returns:
        Integer index for sorting, or infinity if no match found
        
    Example:
        >>> chunk_sort_key("chunk_10.wav")
        10
        >>> chunk_sort_key("chunk_1.wav")
        1
    """
    match = re.search(r'chunk_(\d+)\.wav$', path)
    return int(match.group(1)) if match else float('inf')


def get_audio_duration(audio_file: str) -> float:
    """
    Get the duration of an audio file in seconds.
    
    Args:
        audio_file: Path to the audio file
        
    Returns:
        Duration in seconds
        
    Raises:
        FileNotFoundError: If audio file doesn't exist
    """
    if not os.path.exists(audio_file):
        raise FileNotFoundError(f"Audio file not found: {audio_file}")
    
    audio = AudioSegment.from_file(audio_file)
    return len(audio) / 1000.0  # Convert milliseconds to seconds


def validate_chunk_files(chunk_files: List[str]) -> bool:
    """
    Validate that all chunk files exist and are readable.
    
    Args:
        chunk_files: List of chunk file paths to validate
        
    Returns:
        True if all files are valid, False otherwise
    """
    for chunk_file in chunk_files:
        if not os.path.exists(chunk_file):
            print(f"Warning: Chunk file not found: {chunk_file}")
            return False
        
        if not os.access(chunk_file, os.R_OK):
            print(f"Warning: Chunk file not readable: {chunk_file}")
            return False
    
    return True


def estimate_processing_time(chunk_files: List[str], model: str = "spleeter:2stems") -> float:
    """
    Estimate the total processing time for Spleeter operations.
    
    Args:
        chunk_files: List of chunk files to process
        model: Spleeter model being used
        
    Returns:
        Estimated processing time in minutes
    """
    # Rough estimates based on model complexity
    model_multipliers = {
        "spleeter:2stems": 1.0,
        "spleeter:4stems": 1.5,
        "spleeter:5stems": 2.0
    }
    
    multiplier = model_multipliers.get(model, 1.0)
    total_duration = sum(get_audio_duration(f) for f in chunk_files)
    
    # Rough estimate: 1 minute of audio takes ~2-3 minutes to process
    estimated_minutes = (total_duration * 2.5 * multiplier) / 60
    
    return estimated_minutes


if __name__ == "__main__":
    # Example usage and testing
    input_audio = "jump_king_mori.m4a"  # Change if needed
    chunk_length_minutes = 10
    chunks_dir = "chunks"
    spleeter_out_dir = "spleeter_chunks"
    
    os.makedirs(spleeter_out_dir, exist_ok=True)

    # 1. Split audio (if not already done)
    done_file = os.path.join(chunks_dir, "done.txt")
    if os.path.exists(done_file):
        print("Chunks already created, skipping splitting.")
        chunk_files = [
            os.path.join(chunks_dir, f) for f in os.listdir(chunks_dir)
            if f.endswith('.wav')
        ]
        chunk_files.sort(key=chunk_sort_key)  # Ensure order
    else:
        chunk_files = split_audio(
            input_audio, 
            chunk_length_ms=chunk_length_minutes*60*1000, 
            output_dir=chunks_dir
        )
        print("Chunks created and done.txt written.")

    # 2. Spleeter processing with done.txt check
    spleeter_done_file = os.path.join(spleeter_out_dir, "done.txt")
    chunk_output_dirs = []
    
    if os.path.exists(spleeter_done_file):
        print("Spleeter processing already done, skipping.")
        # Prepare chunk_output_dirs for combining
        for chunk_file in chunk_files:
            chunk_name = os.path.splitext(os.path.basename(chunk_file))[0]
            chunk_out_dir = os.path.join(spleeter_out_dir, chunk_name)
            chunk_output_dirs.append(chunk_out_dir)
    else:
        for chunk_file in chunk_files:
            chunk_name = os.path.splitext(os.path.basename(chunk_file))[0]
            chunk_out_dir = os.path.join(spleeter_out_dir, chunk_name)
            os.makedirs(chunk_out_dir, exist_ok=True)
            spleeter_process_cli(chunk_file, chunk_out_dir)
            chunk_output_dirs.append(chunk_out_dir)
        
        # Create done.txt after all chunks processed
        with open(spleeter_done_file, "w") as f:
            f.write("done\n")
        print("Spleeter processing done and done.txt written.")

    # 3. Combine all vocals and accompaniments
    combine_chunks(chunk_output_dirs, "vocals", "vocal.wav")
    combine_chunks(chunk_output_dirs, "accompaniment", "accompaniment.wav") 