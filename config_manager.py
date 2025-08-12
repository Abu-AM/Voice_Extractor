"""
Configuration Manager - Handles loading and managing Voice Extractor settings.

This module provides functionality to load configuration from YAML files,
validate settings, and provide default values for the Voice Extractor tool.
"""

import os
from pathlib import Path
from typing import Any, Dict, Optional, Union

import yaml


class ConfigManager:
    """
    Manages configuration settings for the Voice Extractor tool.
    
    This class handles loading configuration from YAML files, providing
    default values, and validating configuration parameters.
    """
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize the configuration manager.
        
        Args:
            config_path: Path to configuration file. If None, uses default location.
        """
        self.config_path = config_path or self._get_default_config_path()
        self.config: Dict[str, Any] = {}
        self.load_config()
    
    def _get_default_config_path(self) -> str:
        """
        Get the default configuration file path.
        
        Returns:
            Path to the default configuration file
        """
        # Look for config in current directory first, then in user home
        current_dir_config = "config.yaml"
        if os.path.exists(current_dir_config):
            return current_dir_config
        
        # Fall back to user home directory
        home_config = os.path.join(os.path.expanduser("~"), ".voice_extractor", "config.yaml")
        return home_config
    
    def load_config(self) -> None:
        """
        Load configuration from the specified file.
        
        If the configuration file doesn't exist, creates a default one.
        """
        try:
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    self.config = yaml.safe_load(f) or {}
                print(f"Configuration loaded from: {self.config_path}")
            else:
                print(f"Configuration file not found: {self.config_path}")
                print("Using default configuration")
                self.config = self._get_default_config()
                self._create_config_file()
        except Exception as e:
            print(f"Error loading configuration: {e}")
            print("Using default configuration")
            self.config = self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """
        Get default configuration values.
        
        Returns:
            Dictionary containing default configuration
        """
        return {
            'processing': {
                'default_chunk_length': 10,
                'default_model': 'spleeter:2stems',
                'keep_intermediate': False,
                'max_chunk_length': 60,
                'min_chunk_length': 1
            },
            'audio': {
                'output_format': 'wav',
                'sample_rate': 44100,
                'channels': 2,
                'bit_depth': 16
            },
            'video': {
                'default_video_codec': 'copy',
                'default_audio_codec': 'aac',
                'webm_video_codec': 'libvpx-vp9',
                'webm_audio_codec': 'libopus',
                'webm_video_bitrate': '2M'
            },
            'spleeter': {
                'available_models': [
                    'spleeter:2stems',
                    'spleeter:4stems',
                    'spleeter:5stems'
                ],
                'default_model': 'spleeter:2stems',
                'model_descriptions': {
                    'spleeter:2stems': 'Separates vocals and accompaniment',
                    'spleeter:4stems': 'Separates vocals, drums, bass, and other',
                    'spleeter:5stems': 'Separates vocals, drums, bass, piano, and other'
                }
            },
            'performance': {
                'enable_progress_bars': True,
                'enable_verbose_logging': False,
                'memory_limit_mb': 4096,
                'parallel_processing': False
            },
            'output': {
                'create_logs': True,
                'log_level': 'INFO',
                'timestamp_outputs': False,
                'organize_by_date': False
            },
            'ffmpeg': {
                'overwrite_output': True,
                'quiet_mode': False,
                'show_progress': True,
                'threads': 0
            },
            'development': {
                'enable_debug_mode': False,
                'save_intermediate_files': False,
                'performance_metrics': False
            }
        }
    
    def _create_config_file(self) -> None:
        """
        Create the configuration file with default values.
        """
        try:
            # Ensure directory exists
            config_dir = os.path.dirname(self.config_path)
            if config_dir:
                os.makedirs(config_dir, exist_ok=True)
            
            # Write default configuration
            with open(self.config_path, 'w', encoding='utf-8') as f:
                yaml.dump(self.config, f, default_flow_style=False, indent=2)
            
            print(f"Default configuration created at: {self.config_path}")
        except Exception as e:
            print(f"Warning: Could not create configuration file: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a configuration value using dot notation.
        
        Args:
            key: Configuration key (e.g., 'processing.default_chunk_length')
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        keys = key.split('.')
        value = self.config
        
        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default
    
    def set(self, key: str, value: Any) -> None:
        """
        Set a configuration value using dot notation.
        
        Args:
            key: Configuration key (e.g., 'processing.default_chunk_length')
            value: Value to set
        """
        keys = key.split('.')
        config = self.config
        
        # Navigate to the parent of the target key
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        # Set the value
        config[keys[-1]] = value
    
    def save_config(self) -> None:
        """
        Save the current configuration to file.
        """
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                yaml.dump(self.config, f, default_flow_style=False, indent=2)
            print(f"Configuration saved to: {self.config_path}")
        except Exception as e:
            print(f"Error saving configuration: {e}")
    
    def validate_config(self) -> bool:
        """
        Validate the current configuration.
        
        Returns:
            True if configuration is valid, False otherwise
        """
        errors = []
        
        # Validate processing settings
        chunk_length = self.get('processing.default_chunk_length')
        if not isinstance(chunk_length, (int, float)) or chunk_length <= 0:
            errors.append("processing.default_chunk_length must be a positive number")
        
        max_chunk = self.get('processing.max_chunk_length')
        min_chunk = self.get('processing.min_chunk_length')
        if chunk_length > max_chunk or chunk_length < min_chunk:
            errors.append(f"default_chunk_length must be between {min_chunk} and {max_chunk}")
        
        # Validate model
        model = self.get('processing.default_model')
        available_models = self.get('spleeter.available_models', [])
        if model not in available_models:
            errors.append(f"default_model '{model}' not in available models: {available_models}")
        
        # Validate audio settings
        sample_rate = self.get('audio.sample_rate')
        if not isinstance(sample_rate, int) or sample_rate <= 0:
            errors.append("audio.sample_rate must be a positive integer")
        
        # Report errors
        if errors:
            print("Configuration validation errors:")
            for error in errors:
                print(f"  - {error}")
            return False
        
        return True
    
    def get_ffmpeg_args(self, overwrite: bool = True, quiet: bool = False) -> list:
        """
        Get FFmpeg command line arguments based on configuration.
        
        Args:
            overwrite: Whether to overwrite output files
            quiet: Whether to run in quiet mode
            
        Returns:
            List of FFmpeg arguments
        """
        args = []
        
        if overwrite and self.get('ffmpeg.overwrite_output', True):
            args.append('-y')
        
        if quiet or self.get('ffmpeg.quiet_mode', False):
            args.extend(['-loglevel', 'error'])
        elif not self.get('ffmpeg.show_progress', True):
            args.extend(['-loglevel', 'warning'])
        
        threads = self.get('ffmpeg.threads', 0)
        if threads > 0:
            args.extend(['-threads', str(threads)])
        
        return args
    
    def get_model_info(self, model: str) -> Dict[str, Any]:
        """
        Get information about a specific Spleeter model.
        
        Args:
            model: Model name (e.g., 'spleeter:2stems')
            
        Returns:
            Dictionary containing model information
        """
        available_models = self.get('spleeter.available_models', [])
        descriptions = self.get('spleeter.model_descriptions', {})
        
        return {
            'name': model,
            'available': model in available_models,
            'description': descriptions.get(model, 'No description available'),
            'stems': model.split(':')[1] if ':' in model else 'unknown'
        }


# Global configuration instance
config = ConfigManager()


def get_config() -> ConfigManager:
    """
    Get the global configuration instance.
    
    Returns:
        Global ConfigManager instance
    """
    return config


if __name__ == "__main__":
    # Test configuration loading and validation
    print("Testing configuration manager...")
    
    # Load configuration
    config_manager = ConfigManager()
    
    # Test getting values
    print(f"Default chunk length: {config_manager.get('processing.default_chunk_length')}")
    print(f"Default model: {config_manager.get('processing.default_model')}")
    print(f"Available models: {config_manager.get('spleeter.available_models')}")
    
    # Test validation
    if config_manager.validate_config():
        print("Configuration validation passed")
    else:
        print("Configuration validation failed")
    
    # Test setting values
    config_manager.set('processing.default_chunk_length', 15)
    print(f"Updated chunk length: {config_manager.get('processing.default_chunk_length')}")
    
    # Test FFmpeg args
    ffmpeg_args = config_manager.get_ffmpeg_args()
    print(f"FFmpeg args: {ffmpeg_args}")
    
    # Test model info
    model_info = config_manager.get_model_info('spleeter:2stems')
    print(f"Model info: {model_info}")
