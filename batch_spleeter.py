from pydub import AudioSegment
import math
import os
from spleeter.separator import Separator
import subprocess
import re

def split_audio(input_file, chunk_length_ms=10*60*1000, output_dir="chunks"):
    audio = AudioSegment.from_file(input_file)
    total_length = len(audio)
    os.makedirs(output_dir, exist_ok=True)
    num_chunks = math.ceil(total_length / chunk_length_ms)
    chunk_files = []
    for i in range(num_chunks):
        start = i * chunk_length_ms
        end = min((i + 1) * chunk_length_ms, total_length)
        chunk = audio[start:end]
        chunk_filename = os.path.join(output_dir, f"chunk_{i+1}.wav")
        chunk.export(chunk_filename, format="wav")
        chunk_files.append(chunk_filename)
    # Create done.txt to indicate completion
    with open(os.path.join(output_dir, "done.txt"), "w") as f:
        f.write("done\n")
    return chunk_files

def spleeter_process_cli(chunk_file, output_dir):
    subprocess.run([
        'spleeter', 'separate',
        '-p', 'spleeter:2stems',
        '-o', output_dir,
        chunk_file
    ], check=True)

def combine_chunks(chunk_dirs, stem, output_file):
    combined = None
    for chunk_dir in chunk_dirs:
        chunk_name = os.path.basename(chunk_dir)
        subdir = os.path.join(chunk_dir, chunk_name)
        stem_path = os.path.join(subdir, f"{stem}.wav")
        if os.path.exists(stem_path):
            audio = AudioSegment.from_wav(stem_path)
            if combined is None:
                combined = audio
            else:
                combined += audio
    if combined:
        combined.export(output_file, format="wav")
        print(f"Combined {stem} exported to {output_file}")
    else:
        print(f"No {stem}.wav files found to combine.")

def chunk_sort_key(path):
    # Extract the number from the filename, e.g., chunk_10.wav -> 10
    match = re.search(r'chunk_(\d+)\.wav$', path)
    return int(match.group(1)) if match else float('inf')

if __name__ == "__main__":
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
        chunk_files = split_audio(input_audio, chunk_length_ms=chunk_length_minutes*60*1000, output_dir=chunks_dir)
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