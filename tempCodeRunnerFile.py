#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
DataRecoveryTool - A comprehensive multi-platform data recovery desktop application
featuring advanced recovery algorithms, multi-threading, and GPU acceleration.
"""

import os
import sys
import platform
import logging
import threading
import multiprocessing
import tkinter as tk
from tkinter import ttk, messagebox

# Internal imports
from config import Config
from utils.tools_manager import ToolsManager
from utils.filesystem import FileSystemScanner
from utils.recovery import RecoveryEngine
from utils.gpu_accelerator import GPUAccelerator
from utils.file_carver import FileCarver
from utils.data_wiper import DataWiper
from utils.disk_imager import DiskImager
from utils.raid_manager import RAIDManager
from gui.main_window import MainWindow
from gui.file_preview import FilePreview
from gui.recovery_progress import RecoveryProgressView
from gui.disk_image_tab import DiskImageTab
from locales.localization import Localization


class DataRecoveryTool:
    """Main application class for the Data Recovery Tool."""
    
    def __init__(self):
        """Initialize the application components."""
        # Setup logging
        self.setup_logging()
        
        # Load configuration
        self.config = Config()
        
        # Initialize localization
        language_code = self.config.get_language()
        if not isinstance(language_code, str):
            language_code = "en"  # Default to English if not a string
        self.localization = Localization(language_code)
        self._ = self.localization.get_translation
        
        # Detect system information
        self.detect_system_info()
        
        # Check external tool dependencies
        self.tools_manager = ToolsManager(self.config)
        dependency_status = self.tools_manager.check_and_install_dependencies()
        if not dependency_status:
            logging.warning("Some external tool dependencies could not be installed")
            messagebox.showwarning(
                self._("Warning"), 
                self._("Some external tool dependencies could not be installed. Advanced features may be limited.")
            )
        
        # Initialize recovery components
        self.init_components()
        
        # Initialize GUI
        self.init_gui()
        
        logging.info("Data Recovery Tool initialized successfully")
    
    def setup_logging(self):
        """Configure logging for the application."""
        log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        logging.basicConfig(
            level=logging.INFO,
            format=log_format,
            handlers=[
                logging.FileHandler("data_recovery.log"),
                logging.StreamHandler()
            ]
        )
    
    def detect_system_info(self):
        """Detect and log system information."""
        self.system_info = {
            "os": platform.system(),
            "os_release": platform.release(),
            "architecture": platform.architecture()[0],
            "processor": platform.processor(),
            "python_version": platform.python_version(),
            "cpu_count": os.cpu_count()
        }
        
        logging.info(f"System information: {self.system_info}")
        
        # Check if GPU is available
        try:
            gpu_accelerator = GPUAccelerator()
            self.system_info["gpu_available"] = gpu_accelerator.is_available()
            self.system_info["gpu_info"] = gpu_accelerator.get_device_info()
        except Exception as e:
            logging.warning(f"Failed to detect GPU: {e}")
            self.system_info["gpu_available"] = False
            self.system_info["gpu_info"] = "Not available"
    
    def init_components(self):
        """Initialize core application components."""
        # Initialize filesystem scanner
        self.fs_scanner = FileSystemScanner(self.config, self.system_info)
        
        # Initialize recovery engine
        self.recovery_engine = RecoveryEngine(
            self.config, 
            self.system_info,
            self.tools_manager
        )
        
        # Initialize file carver
        self.file_carver = FileCarver(
            self.config, 
            self.system_info,
            self.tools_manager
        )
        
        # Initialize data wiper
        self.data_wiper = DataWiper(
            self.config, 
            self.system_info
        )
        
        # Initialize disk imager
        self.disk_imager = DiskImager(
            self.config,
            self.system_info
        )
        
        # Initialize RAID manager
        self.raid_manager = RAIDManager(
            self.config,
            self.system_info
        )
        
        # Initialize GPU accelerator if available
        if self.system_info["gpu_available"]:
            self.gpu_accelerator = GPUAccelerator()
            self.recovery_engine.set_gpu_accelerator(self.gpu_accelerator)
            self.file_carver.set_gpu_accelerator(self.gpu_accelerator)
        
        logging.info("Core components initialized successfully")
    
    def init_gui(self):
        """Initialize the graphical user interface."""
        # Create root window
        self.root = tk.Tk()
        
        # Create main window
        self.main_window = MainWindow(
            self.root,
            self.config,
            self.localization,
            self.fs_scanner,
            self.recovery_engine,
            self.file_carver,
            self.data_wiper,
            self.raid_manager,
            self.disk_imager,
            self.system_info,
            self.tools_manager
        )
        
        logging.info("GUI initialized successfully")
    
    def run(self):
        """Run the application main loop."""
        try:
            # Display the main window
            self.root.mainloop()
        except Exception as e:
            logging.critical(f"Application crashed: {e}", exc_info=True)
            messagebox.showerror(
                self._("Fatal Error"), 
                self._("Application crashed: {0}").format(str(e))
            )
        finally:
            # Cleanup resources
            self.cleanup()
    
    def cleanup(self):
        """Clean up resources before exiting."""
        logging.info("Cleaning up resources...")
        
        # Close database connections
        if hasattr(self.recovery_engine, 'close'):
            self.recovery_engine.close()
        
        # Release GPU resources if used
        if self.system_info["gpu_available"] and hasattr(self, 'gpu_accelerator'):
            self.gpu_accelerator.cleanup()
        
        logging.info("Cleanup completed, exiting application")


if __name__ == "__main__":
    # DPI support only enabled on Windows, skipping for other platforms
    
    # Set process name for better identification
    multiprocessing.set_start_method('spawn', force=True)
    
    # Create and run application
    app = DataRecoveryTool()
    app.run()
