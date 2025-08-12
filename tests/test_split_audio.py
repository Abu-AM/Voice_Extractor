"""
Tests for the split_audio module.

This module contains unit tests for audio splitting functionality.
"""

import os
import tempfile
import unittest
from unittest.mock import patch, MagicMock

import numpy as np
from pydub import AudioSegment

# Import the module to test
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from split_audio import (
    split_audio,
    get_audio_info,
    estimate_chunk_count,
    validate_chunk_parameters
)


class TestSplitAudio(unittest.TestCase):
    """Test cases for the split_audio function."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.test_audio_path = os.path.join(self.temp_dir, "test_audio.wav")
        
        # Create a test audio file (1 second of silence)
        sample_rate = 44100
        duration_ms = 1000
        samples = np.zeros(sample_rate * duration_ms // 1000, dtype=np.int16)
        
        # Convert to AudioSegment
        audio = AudioSegment(
            samples.tobytes(),
            frame_rate=sample_rate,
            sample_width=2,
            channels=1
        )
        audio.export(self.test_audio_path, format="wav")
    
    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_split_audio_basic(self):
        """Test basic audio splitting functionality."""
        chunk_length_ms = 500  # 0.5 seconds
        output_dir = os.path.join(self.temp_dir, "chunks")
        
        chunk_files = split_audio(
            self.test_audio_path,
            chunk_length_ms=chunk_length_ms,
            output_dir=output_dir
        )
        
        # Should create 2 chunks (1 second / 0.5 seconds)
        self.assertEqual(len(chunk_files), 2)
        self.assertTrue(all(os.path.exists(f) for f in chunk_files))
        
        # Check that done.txt was created
        done_file = os.path.join(output_dir, "done.txt")
        self.assertTrue(os.path.exists(done_file))
    
    def test_split_audio_invalid_input(self):
        """Test audio splitting with invalid input file."""
        with self.assertRaises(FileNotFoundError):
            split_audio("nonexistent_file.wav")
    
    def test_split_audio_invalid_chunk_length(self):
        """Test audio splitting with invalid chunk length."""
        with self.assertRaises(ValueError):
            split_audio(self.test_audio_path, chunk_length_ms=0)
        
        with self.assertRaises(ValueError):
            split_audio(self.test_audio_path, chunk_length_ms=-100)
    
    def test_split_audio_output_directory_creation(self):
        """Test that output directory is created if it doesn't exist."""
        output_dir = os.path.join(self.temp_dir, "new_chunks_dir")
        
        chunk_files = split_audio(
            self.test_audio_path,
            chunk_length_ms=1000,
            output_dir=output_dir
        )
        
        self.assertTrue(os.path.exists(output_dir))
        self.assertEqual(len(chunk_files), 1)  # 1 second audio, 1 second chunks
    
    def test_split_audio_chunk_naming(self):
        """Test that chunks are named correctly."""
        chunk_length_ms = 300  # 0.3 seconds
        output_dir = os.path.join(self.temp_dir, "chunks")
        
        chunk_files = split_audio(
            self.test_audio_path,
            chunk_length_ms=chunk_length_ms,
            output_dir=output_dir
        )
        
        # Should create 4 chunks (1 second / 0.3 seconds, rounded up)
        self.assertEqual(len(chunk_files), 4)
        
        # Check naming convention
        for i, chunk_file in enumerate(chunk_files, 1):
            expected_name = f"chunk_{i}.wav"
            self.assertEqual(os.path.basename(chunk_file), expected_name)


class TestGetAudioInfo(unittest.TestCase):
    """Test cases for the get_audio_info function."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.test_audio_path = os.path.join(self.temp_dir, "test_audio.wav")
        
        # Create a test audio file
        sample_rate = 22050
        duration_ms = 2000
        samples = np.zeros(sample_rate * duration_ms // 1000, dtype=np.int16)
        
        audio = AudioSegment(
            samples.tobytes(),
            frame_rate=sample_rate,
            sample_width=2,
            channels=2
        )
        audio.export(self.test_audio_path, format="wav")
    
    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_get_audio_info_basic(self):
        """Test basic audio info retrieval."""
        info = get_audio_info(self.test_audio_path)
        
        self.assertEqual(info['duration_ms'], 2000)
        self.assertEqual(info['duration_seconds'], 2.0)
        self.assertEqual(info['duration_minutes'], 2.0 / 60.0)
        self.assertEqual(info['channels'], 2)
        self.assertEqual(info['sample_width'], 2)
        self.assertEqual(info['frame_rate'], 22050)
        self.assertIn('file_size_mb', info)
    
    def test_get_audio_info_nonexistent_file(self):
        """Test audio info retrieval with nonexistent file."""
        with self.assertRaises(FileNotFoundError):
            get_audio_info("nonexistent_file.wav")


class TestEstimateChunkCount(unittest.TestCase):
    """Test cases for the estimate_chunk_count function."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.test_audio_path = os.path.join(self.temp_dir, "test_audio.wav")
        
        # Create a test audio file
        sample_rate = 44100
        duration_ms = 3000
        samples = np.zeros(sample_rate * duration_ms // 1000, dtype=np.int16)
        
        audio = AudioSegment(
            samples.tobytes(),
            frame_rate=sample_rate,
            sample_width=2,
            channels=1
        )
        audio.export(self.test_audio_path, format="wav")
    
    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_estimate_chunk_count_exact_division(self):
        """Test chunk count estimation with exact division."""
        chunk_length_ms = 1000  # 1 second
        count = estimate_chunk_count(self.test_audio_path, chunk_length_ms)
        self.assertEqual(count, 3)  # 3 seconds / 1 second = 3 chunks
    
    def test_estimate_chunk_count_inexact_division(self):
        """Test chunk count estimation with inexact division."""
        chunk_length_ms = 1000  # 1 second
        count = estimate_chunk_count(self.test_audio_path, chunk_length_ms)
        self.assertEqual(count, 3)  # 3 seconds / 1 second = 3 chunks
    
    def test_estimate_chunk_count_nonexistent_file(self):
        """Test chunk count estimation with nonexistent file."""
        with self.assertRaises(FileNotFoundError):
            estimate_chunk_count("nonexistent_file.wav", 1000)


class TestValidateChunkParameters(unittest.TestCase):
    """Test cases for the validate_chunk_parameters function."""
    
    def test_validate_chunk_parameters_valid(self):
        """Test parameter validation with valid values."""
        self.assertTrue(validate_chunk_parameters(1000))  # 1 second
        self.assertTrue(validate_chunk_parameters(60000))  # 1 minute
        self.assertTrue(validate_chunk_parameters(300000))  # 5 minutes
    
    def test_validate_chunk_parameters_too_short(self):
        """Test parameter validation with too short chunk length."""
        self.assertFalse(validate_chunk_parameters(500))  # 0.5 seconds
        self.assertFalse(validate_chunk_parameters(100))  # 0.1 seconds
    
    def test_validate_chunk_parameters_too_long(self):
        """Test parameter validation with too long chunk length."""
        self.assertFalse(validate_chunk_parameters(3600000))  # 1 hour
        self.assertFalse(validate_chunk_parameters(7200000))  # 2 hours
    
    def test_validate_chunk_parameters_custom_minimum(self):
        """Test parameter validation with custom minimum."""
        self.assertTrue(validate_chunk_parameters(500, min_chunk_ms=500))
        self.assertFalse(validate_chunk_parameters(400, min_chunk_ms=500))


if __name__ == '__main__':
    unittest.main()
