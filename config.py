#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Configuration module for the Data Recovery Tool.
"""

import os
import json
import logging
from pathlib import Path
import platform


class Config:
    """Configuration manager for the application."""
    
    # Default configuration values
    DEFAULT_CONFIG = {
        "language": "en",
        "theme": "system",
        "max_threads": 4,
        "use_gpu": True,
        "temp_directory": "",
        "recovery_directory": "",
        "sqlite_db_path": "",
        "mysql": {
            "host": "localhost",
            "port": 3306,
            "user": "recovery_user",
            "password": "",
            "database": "data_recovery"
        },
        "scan_settings": {
            "quick_scan": True,
            "deep_scan": False,
            "scan_unallocated": True,
            "file_types": ["jpg", "png", "doc", "docx", "pdf", "zip", "mp3", "mp4"]
        },
        "carving_settings": {
            "signature_based": True,
            "advanced_carving": False,
            "fragment_recovery": False,
            "max_file_size_mb": 1024
        },
        "wiping_settings": {
            "wiping_method": "DOD-3",  # Options: simple, DOD-3, DOD-7, Gutmann
            "verification": True
        },
        "tool_paths": {
            "testdisk": "",
            "photorec": "",
            "sleuthkit": "",
            "ntfs_3g": "",
            "extundelete": ""
        },
        "advanced": {
            "log_level": "INFO",
            "buffer_size_mb": 64,
            "save_recovery_session": True,
            "auto_update_check": True,
            "gpu_memory_limit_mb": 1024
        }
    }
    
    def __init__(self):
        """Initialize configuration manager."""
        self.config_dir = self._get_config_dir()
        self.config_path = os.path.join(self.config_dir, "config.json")
        self.config = self._load_config()
        
        # Ensure required directories exist
        self._ensure_directories()
        
        # Initialize with system-specific defaults
        self._init_system_defaults()
    
    def _get_config_dir(self):
        """Get the configuration directory based on the platform."""
        system = platform.system()
        
        if system == "Windows":
            config_dir = os.path.join(os.environ.get("APPDATA", ""), "DataRecoveryTool")
        elif system == "Darwin":  # macOS
            config_dir = os.path.join(os.path.expanduser("~"), "Library", "Application Support", "DataRecoveryTool")
        else:  # Linux/Unix
            config_dir = os.path.join(os.path.expanduser("~"), ".config", "datarecoverytool")
        
        # Create directory if it doesn't exist
        os.makedirs(config_dir, exist_ok=True)
        
        return config_dir
    
    def _load_config(self):
        """Load configuration from file or create default if it doesn't exist."""
        try:
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r') as f:
                    user_config = json.load(f)
                    
                # Merge with defaults to ensure all keys exist
                config = self.DEFAULT_CONFIG.copy()
                self._deep_update(config, user_config)
                return config
            else:
                # Create new config file with defaults
                return self._save_config(self.DEFAULT_CONFIG)
        except Exception as e:
            logging.error(f"Error loading configuration: {e}")
            return self.DEFAULT_CONFIG.copy()
    
    def _deep_update(self, d, u):
        """Recursively update a dictionary with another dictionary."""
        for k, v in u.items():
            if isinstance(v, dict) and k in d and isinstance(d[k], dict):
                self._deep_update(d[k], v)
            else:
                d[k] = v
    
    def _save_config(self, config):
        """Save configuration to file."""
        try:
            with open(self.config_path, 'w') as f:
                json.dump(config, f, indent=4)
            return config
        except Exception as e:
            logging.error(f"Error saving configuration: {e}")
            return config
    
    def _ensure_directories(self):
        """Ensure required directories exist."""
        # Create temp directory if not set
        if not self.config["temp_directory"]:
            temp_dir = os.path.join(self.config_dir, "temp")
            os.makedirs(temp_dir, exist_ok=True)
            self.config["temp_directory"] = temp_dir
        
        # Create recovery directory if not set
        if not self.config["recovery_directory"]:
            recovery_dir = os.path.join(self.config_dir, "recovered")
            os.makedirs(recovery_dir, exist_ok=True)
            self.config["recovery_directory"] = recovery_dir
        
        # Create SQLite database path if not set
        if not self.config["sqlite_db_path"]:
            self.config["sqlite_db_path"] = os.path.join(self.config_dir, "recovery.db")
        
        # Save changes
        self._save_config(self.config)
    
    def _init_system_defaults(self):
        """Initialize system-specific default values."""
        # Set max threads based on CPU count
        cpu_count = os.cpu_count()
        if cpu_count and cpu_count > 1:
            # Use N-1 cores by default to leave one for the system
            self.config["max_threads"] = max(1, cpu_count - 1)
        
        # Detect system paths for external tools
        self._detect_tool_paths()
        
        # Save changes
        self._save_config(self.config)
    
    def _detect_tool_paths(self):
        """Detect system paths for external tools."""
        system = platform.system()
        path_separator = ";" if system == "Windows" else ":"
        
        # Get all directories in system PATH
        system_paths = os.environ.get("PATH", "").split(path_separator)
        
        # Check for tools in system PATH
        for tool, path_value in self.config["tool_paths"].items():
            if not path_value:  # Only search if not already set
                # For Windows, look for .exe extension
                tool_name = f"{tool}.exe" if system == "Windows" else tool
                
                for path_dir in system_paths:
                    potential_path = os.path.join(path_dir, tool_name)
                    if os.path.isfile(potential_path) and os.access(potential_path, os.X_OK):
                        self.config["tool_paths"][tool] = potential_path
                        break
    
    def save(self):
        """Save current configuration to file."""
        return self._save_config(self.config)
    
    def get(self, key, default=None):
        """Get a configuration value."""
        try:
            # Support nested keys with dot notation
            if "." in key:
                parts = key.split(".")
                value = self.config
                for part in parts:
                    value = value.get(part, {})
                return value if value != {} else default
            return self.config.get(key, default)
        except Exception:
            return default
    
    def set(self, key, value):
        """Set a configuration value."""
        try:
            # Support nested keys with dot notation
            if "." in key:
                parts = key.split(".")
                config_part = self.config
                for part in parts[:-1]:
                    if part not in config_part:
                        config_part[part] = {}
                    config_part = config_part[part]
                config_part[parts[-1]] = value
            else:
                self.config[key] = value
            
            # Save configuration to file
            self._save_config(self.config)
            return True
        except Exception as e:
            logging.error(f"Error setting configuration value: {e}")
            return False
    
    def get_language(self):
        """Get current language code."""
        return self.get("language", "en")
    
    def set_language(self, language_code):
        """Set language code."""
        return self.set("language", language_code)
    
    def get_theme(self):
        """Get current UI theme."""
        return self.get("theme", "system")
    
    def get_max_threads(self):
        """Get maximum number of threads to use."""
        return self.get("max_threads", os.cpu_count() or 2)
    
    def use_gpu(self):
        """Check if GPU acceleration should be used."""
        return self.get("use_gpu", True)
    
    def get_tool_path(self, tool_name):
        """Get path for an external tool."""
        return self.get(f"tool_paths.{tool_name}", "")
    
    def get_recovery_directory(self):
        """Get directory for recovered files."""
        return self.get("recovery_directory", "")
    
    def get_temp_directory(self):
        """Get temporary directory for processing."""
        return self.get("temp_directory", "")
    
    def get_sqlite_path(self):
        """Get SQLite database path."""
        return self.get("sqlite_db_path", "")
    
    def get_mysql_config(self):
        """Get MySQL connection configuration."""
        return self.get("mysql", {})
    
    def get_all(self):
        """Get entire configuration dictionary."""
        return self.config.copy()
