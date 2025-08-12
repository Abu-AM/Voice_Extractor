from pydub import AudioSegment
import math
import os


def split_audio(input_file, chunk_length_ms=10*60*1000, output_dir="chunks"):
    """
    Splits the input audio file into chunks of specified length (in milliseconds).
    Returns a list of chunk file paths.
    """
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
    return chunk_files

if __name__ == "__main__":
    input_audio = "jump_king_mori.m4a"  # Change this to your input file if needed
    chunk_length_minutes = 10  # Change this to your preferred chunk length in minutes
    output_dir = "chunks"  # Change this to your preferred output directory

    chunk_files = split_audio(
        input_audio,
        chunk_length_ms=chunk_length_minutes*60*1000,
        output_dir=output_dir
    )
    print("Created chunks:", chunk_files) 