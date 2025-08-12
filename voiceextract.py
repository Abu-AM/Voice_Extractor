#!/usr/bin/env python3
import argparse
import os
from batch_spleeter import split_audio, spleeter_process_cli, combine_chunks, chunk_sort_key

def main():
    try:
        parser = argparse.ArgumentParser(description='Extract vocals and accompaniment from audio/video files.')
        parser.add_argument('input_file', help='Input audio or video file (e.g., input.mp4)')
        parser.add_argument('-o', '--output-dir', default='.', help='Output directory (default: current directory)')
        parser.add_argument('-m', '--model', default='spleeter:2stems', help='Spleeter model to use (default: spleeter:2stems)')
        parser.add_argument('--chunk-length', type=int, default=10, help='Chunk length in minutes (default: 10)')
        parser.add_argument('--keep-chunks', action='store_true', help='Keep intermediate chunk and spleeter_chunk folders (default: delete after processing)')
        parser.add_argument('--input-type', choices=['audio', 'video'], required=True, help='Specify if the input file is audio or video.')
        parser.add_argument('--merge', choices=['vocal', 'accompaniment', 'none'], default='none', help='If input is video, merge the selected output audio (vocal/accompaniment) back with the video (default: none).')
        parser.add_argument('--video-output', default=None, help='Output video file name if merging audio back with video.')
        args = parser.parse_args()

        input_audio = args.input_file
        chunk_length_minutes = args.chunk_length
        output_dir = os.path.abspath(args.output_dir)
        model = args.model

        chunks_dir = os.path.join(output_dir, 'chunks')
        spleeter_out_dir = os.path.join(output_dir, 'spleeter_chunks')
        os.makedirs(spleeter_out_dir, exist_ok=True)

        print(f"Input file: {input_audio}")
        print(f"Output directory: {output_dir}")
        print(f"Model: {model}")
        print(f"Chunk length (minutes): {chunk_length_minutes}")
        print(f"Input type: {args.input_type}")
        print(f"Merge option: {args.merge}")
        print(f"Video output: {args.video_output}")
        print(f"Keep chunks: {args.keep_chunks}")

        # Handle input type
        working_audio = input_audio
        video_no_audio = None
        if args.input_type == 'video':
            import subprocess
            import tempfile
            # Extract audio from video
            base_name = os.path.splitext(os.path.basename(input_audio))[0]
            extracted_audio = os.path.join(output_dir, f'{base_name}_extracted_audio.wav')
            video_no_audio = os.path.join(output_dir, f'{base_name}_noaudio.mp4')
            print('Extracting audio from video using ffmpeg...', flush=True)
            subprocess.run([
                'ffmpeg', '-y', '-i', input_audio, '-vn', '-acodec', 'pcm_s16le', extracted_audio
            ], check=True)
            print('Creating video without audio using ffmpeg...', flush=True)
            subprocess.run([
                'ffmpeg', '-y', '-i', input_audio, '-an', video_no_audio
            ], check=True)
            working_audio = extracted_audio
            print(f'Audio extracted to {extracted_audio}, video without audio saved as {video_no_audio}')
        else:
            print('Input is audio, proceeding with audio processing.')

        # Check ffmpeg availability if video processing is needed
        if args.input_type == 'video':
            print('Checking for ffmpeg in PATH...')
            import shutil
            if shutil.which('ffmpeg') is None:
                print('Error: ffmpeg is required for video input but was not found in your PATH. Please install ffmpeg and ensure it is available in your system PATH.')
                exit(1)
            print('ffmpeg found.')

        # 1. Split audio (if not already done)
        done_file = os.path.join(chunks_dir, 'done.txt')
        if os.path.exists(done_file):
            print('Chunks already created, skipping splitting.')
            chunk_files = [
                os.path.join(chunks_dir, f) for f in os.listdir(chunks_dir)
                if f.endswith('.wav')
            ]
            chunk_files.sort(key=chunk_sort_key)
            print(f"Found {len(chunk_files)} chunk files.")
        else:
            print(f"Splitting audio into chunks of {chunk_length_minutes} minutes...")
            chunk_files = split_audio(working_audio, chunk_length_ms=chunk_length_minutes*60*1000, output_dir=chunks_dir)
            print(f'Chunks created and done.txt written. {len(chunk_files)} chunks generated.')

        # 2. Spleeter processing with done.txt check
        spleeter_done_file = os.path.join(spleeter_out_dir, 'done.txt')
        chunk_output_dirs = []
        if os.path.exists(spleeter_done_file):
            print('Spleeter processing already done, skipping.')
            for chunk_file in chunk_files:
                chunk_name = os.path.splitext(os.path.basename(chunk_file))[0]
                chunk_out_dir = os.path.join(spleeter_out_dir, chunk_name)
                chunk_output_dirs.append(chunk_out_dir)
            print(f"Found {len(chunk_output_dirs)} spleeter chunk output directories.")
        else:
            print('Running Spleeter on each chunk...')
            for chunk_file in chunk_files:
                chunk_name = os.path.splitext(os.path.basename(chunk_file))[0]
                chunk_out_dir = os.path.join(spleeter_out_dir, chunk_name)
                os.makedirs(chunk_out_dir, exist_ok=True)
                print(f"Processing chunk: {chunk_file} -> {chunk_out_dir}")
                spleeter_process_cli_with_model(chunk_file, chunk_out_dir, model)
                chunk_output_dirs.append(chunk_out_dir)
            with open(spleeter_done_file, 'w') as f:
                f.write('done\n')
            print('Spleeter processing done and done.txt written.')

        # 3. Combine all vocals and accompaniments (only if not already done)
        combine_done_file = os.path.join(output_dir, 'done.txt')
        if os.path.exists(combine_done_file):
            print('Chunk merging already completed previously. Skipping combining step.')
        else:
            print('Combining all vocals and accompaniments...')
            vocal_wav = os.path.join(output_dir, 'vocal.wav')
            accompaniment_wav = os.path.join(output_dir, 'accompaniment.wav')
            combine_chunks(chunk_output_dirs, 'vocals', vocal_wav)
            combine_chunks(chunk_output_dirs, 'accompaniment', accompaniment_wav)
            with open(combine_done_file, 'w') as f:
                f.write('done\n')
            print('Chunk merging complete.')

        # 3b. If input was video and merge is requested, merge selected audio with video
        if args.input_type == 'video' and args.merge in ['vocal', 'accompaniment']:
            print(f"Preparing to merge {args.merge} audio with video...")
            # Determine which audio to merge
            if args.merge == 'vocal':
                audio_to_merge = vocal_wav
            else:
                audio_to_merge = accompaniment_wav
            video_input = video_no_audio
            video_output = args.video_output or os.path.join(output_dir, f'{os.path.splitext(os.path.basename(input_audio))[0]}_{args.merge}.mp4')
            merge_done_file = os.path.join(output_dir, 'merge_done.txt')
            # Check if merge is already done
            if os.path.exists(audio_to_merge) and os.path.exists(merge_done_file):
                print(f"Merge already completed previously. Skipping merging step. Output: {video_output}")
            else:
                # Select audio and video codec based on output extension
                ext = os.path.splitext(video_output)[1].lower()
                if ext == '.webm':
                    audio_codec = 'libopus'
                    video_codec = 'libvpx-vp9'
                    video_bitrate = '2M'
                    ffmpeg_cmd = [
                        'ffmpeg', '-y', '-i', video_input, '-i', audio_to_merge,
                        '-c:v', video_codec, '-b:v', video_bitrate, '-c:a', audio_codec,
                        '-map', '0:v:0', '-map', '1:a:0', video_output
                    ]
                elif ext == '.mp4':
                    audio_codec = 'aac'
                    ffmpeg_cmd = [
                        'ffmpeg', '-y', '-i', video_input, '-i', audio_to_merge,
                        '-c:v', 'copy', '-c:a', audio_codec, '-strict', 'experimental',
                        '-map', '0:v:0', '-map', '1:a:0', video_output
                    ]
                else:
                    audio_codec = 'aac'  # Default to AAC for other formats
                    ffmpeg_cmd = [
                        'ffmpeg', '-y', '-i', video_input, '-i', audio_to_merge,
                        '-c:v', 'copy', '-c:a', audio_codec, '-strict', 'experimental',
                        '-map', '0:v:0', '-map', '1:a:0', video_output
                    ]
                # Announce the merge step instead of printing the full command
                print(f"Merging {args.merge} audio with video using ffmpeg...", flush=True)
                try:
                    subprocess.run(ffmpeg_cmd, check=True)
                    print(f"Merged {args.merge} audio with video. Output saved as {video_output}")
                    with open(merge_done_file, 'w') as f:
                        f.write('done\n')
                except subprocess.CalledProcessError as e:
                    print(f"Merging failed: {e}")

        # 4. Cleanup unless --keep-chunks is set
        if not args.keep_chunks:
            import shutil
            for folder in [chunks_dir, spleeter_out_dir]:
                if os.path.exists(folder):
                    shutil.rmtree(folder)
            print('Intermediate folders deleted.')
        else:
            print('Intermediate folders kept (--keep-chunks set).')

    except KeyboardInterrupt:
        print('\nProcess interrupted by user. Cleaning up...')
        # Attempt to clean up intermediate folders if not keeping chunks
        try:
            import shutil
            if not ("args" in locals() and hasattr(args, "keep_chunks") and args.keep_chunks):
                for folder in [locals().get('chunks_dir'), locals().get('spleeter_out_dir')]:
                    if folder and os.path.exists(folder):
                        shutil.rmtree(folder)
                print('Intermediate folders deleted due to interruption.')
        except Exception as e:
            print(f'Cleanup failed: {e}')
        exit(130)

def spleeter_process_cli_with_model(chunk_file, output_dir, model):
    import subprocess
    subprocess.run([
        'spleeter', 'separate',
        '-p', model,
        '-o', output_dir,
        chunk_file
    ], check=True)

if __name__ == '__main__':
    main() 