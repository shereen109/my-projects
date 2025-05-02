#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Enhanced file preview module for the Data Recovery Tool GUI.
Provides interactive preview for various file types with improved
file format detection and detailed information display.
"""

import os
import io
import re
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
from typing import Dict, List, Any, Optional, Callable, Tuple, Union
import binascii
import struct
import mimetypes
import math
import tempfile
import datetime
import hashlib
from PIL import Image, ImageTk
# Import for improved file format detection
from collections import defaultdict

class FilePreview:
    """Interactive file preview component for the Data Recovery Tool."""
    
    # File format signatures dictionary
    FILE_SIGNATURES = {
        # Images
        b'\xff\xd8\xff': ('jpeg', 'JPEG Image'),
        b'\x89PNG\r\n\x1a\n': ('png', 'PNG Image'),
        b'GIF87a': ('gif', 'GIF Image'),
        b'GIF89a': ('gif', 'GIF Image'),
        b'BM': ('bmp', 'BMP Image'),
        b'II*\x00': ('tiff', 'TIFF Image'),
        b'MM\x00*': ('tiff', 'TIFF Image'),
        
        # Documents
        b'%PDF': ('pdf', 'PDF Document'),
        
        # Archives
        b'\x1F\x8B': ('gzip', 'GZIP Archive'),
        b'Rar!\x1a\x07': ('rar', 'RAR Archive'),
        b'7z\xBC\xAF\x27\x1C': ('7z', '7-Zip Archive'),
        
        # Audio
        b'ID3': ('mp3', 'MP3 Audio'),
        b'\xFF\xFB': ('mp3', 'MP3 Audio'),
        b'OggS': ('ogg', 'OGG Audio'),
        b'fLaC': ('flac', 'FLAC Audio'),
        
        # Video
        b'\x00\x00\x00\x18ftypmp42': ('mp4', 'MP4 Video'),
        
        # Databases
        b'SQLite format': ('sqlite', 'SQLite Database'),
        
        # Disk Images
        b'KDMV': ('vmdk', 'VMDK Disk Image'),
        b'conectix': ('vhd', 'VHD Disk Image'),
        b'DRTIMG': ('drt', 'DRT Disk Image'),
    }
    
    # Common Office document types that use ZIP format
    OFFICE_SIGNATURES = {
        'word/': ('docx', 'Word Document'),
        'xl/': ('xlsx', 'Excel Spreadsheet'),
        'ppt/': ('pptx', 'PowerPoint Presentation'),
    }
    
    # Additional file extensions to check
    EXTENSION_TYPES = {
        '.vmdk': ('vmdk', 'VMDK Disk Image'),
        '.vhd': ('vhd', 'VHD Disk Image'),
        '.vdi': ('vdi', 'VDI Disk Image'),
        '.qcow2': ('qcow2', 'QCOW2 Disk Image'),
        '.img': ('img', 'Disk Image'),
        '.iso': ('iso', 'ISO Disk Image'),
        '.raw': ('raw', 'RAW Disk Image'),
        '.mft': ('mft', 'MFT Filesystem Data'),
        '.ntfs': ('ntfs', 'NTFS Filesystem Data'),
        '.dmg': ('dmg', 'macOS Disk Image'),
        '.toast': ('toast', 'Toast Disk Image'),
        '.wim': ('wim', 'Windows Imaging Format'),
        '.bin': ('bin', 'Binary Disk Image'),
    }
    
    def __init__(self, parent, _, allow_export=True):
        """
        Initialize the file preview component.
        
        Args:
            parent: Parent widget
            _: Translation function
            allow_export: Whether to allow file export
        """
        self.parent = parent
        self._ = _  # Translation function
        self.allow_export = allow_export
        
        # Current file state
        self.file_path = None
        self.file_data = None
        self.file_type = None
        self.file_size = 0
        self.file_metadata = {}
        
        # Create frame
        self.frame = ttk.Frame(parent)
        self.frame.pack(fill=tk.BOTH, expand=True)
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create preview widgets."""
        # Main layout with a header and content area
        self.header_frame = ttk.Frame(self.frame)
        self.header_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # Header with file info and buttons
        ttk.Label(self.header_frame, text=self._("File: ")).pack(side=tk.LEFT)
        self.filename_var = tk.StringVar(value="-")
        ttk.Label(self.header_frame, textvariable=self.filename_var, width=30).pack(side=tk.LEFT)
        
        ttk.Label(self.header_frame, text=self._("Type: ")).pack(side=tk.LEFT, padx=(10, 0))
        self.filetype_var = tk.StringVar(value="-")
        ttk.Label(self.header_frame, textvariable=self.filetype_var, width=20).pack(side=tk.LEFT)
        
        ttk.Label(self.header_frame, text=self._("Size: ")).pack(side=tk.LEFT, padx=(10, 0))
        self.filesize_var = tk.StringVar(value="-")
        ttk.Label(self.header_frame, textvariable=self.filesize_var, width=15).pack(side=tk.LEFT)
        
        # View controls
        self.view_frame = ttk.Frame(self.frame)
        self.view_frame.pack(fill=tk.X, padx=5, pady=2)
        
        ttk.Label(self.view_frame, text=self._("View Mode:")).pack(side=tk.LEFT)
        
        self.view_mode = tk.StringVar(value="auto")
        modes = [
            ("auto", self._("Auto")),
            ("hex", self._("Hex")),
            ("text", self._("Text")),
            ("image", self._("Image")),
            ("properties", self._("Properties"))
        ]
        
        for mode, text in modes:
            ttk.Radiobutton(self.view_frame, text=text, value=mode, 
                           variable=self.view_mode, command=self._change_view_mode).pack(side=tk.LEFT, padx=5)
        
        # Export button
        if self.allow_export:
            ttk.Button(self.view_frame, text=self._("Export File..."), 
                      command=self._export_file).pack(side=tk.RIGHT, padx=5)
        
        # Create a notebook for different views
        self.view_notebook = ttk.Notebook(self.frame)
        self.view_notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Create the different view frames
        self._create_hex_view()
        self._create_text_view()
        self._create_image_view()
        self._create_properties_view()
        
        # Hide the notebook tabs
        self.view_notebook.hide()
    
    def _create_hex_view(self):
        """Create hex view tab."""
        # Implementation remains the same
        pass
    
    def _create_text_view(self):
        """Create text view tab."""
        # Implementation remains the same
        pass
    
    def _create_image_view(self):
        """Create image view tab."""
        # Implementation remains the same
        pass
    
    def _create_properties_view(self):
        """Create properties view tab."""
        self.properties_frame = ttk.Frame(self.view_notebook)
        self.view_notebook.add(self.properties_frame, text=self._("Properties"))
        
        # Create a treeview for properties
        tree_frame = ttk.Frame(self.properties_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Scrollbar
        y_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        y_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # TreeView for properties
        self.properties_tree = ttk.Treeview(tree_frame, columns=("value",), 
                                          yscrollcommand=y_scrollbar.set, show="tree headings")
        self.properties_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Configure scrollbar
        y_scrollbar.config(command=self.properties_tree.yview)
        
        # Configure columns
        self.properties_tree.column("#0", width=200, stretch=True)
        self.properties_tree.column("value", width=300, stretch=True)
        
        self.properties_tree.heading("#0", text=self._("Property"))
        self.properties_tree.heading("value", text=self._("Value"))
    
    def load_file(self, file_path: str, data: Optional[bytes] = None):
        """
        Load a file for preview.
        
        Args:
            file_path: Path to the file
            data: Optional direct file data (bytes)
        """
        # Reset state
        self.file_path = file_path
        self.file_data = data
        self.file_type = None
        self.file_metadata = {}
        
        # Update filename display
        self.filename_var.set(os.path.basename(file_path) if file_path else "Unknown")
        
        try:
            # If data was not provided, read it from the file
            if data is None and file_path and os.path.exists(file_path):
                with open(file_path, 'rb') as f:
                    # Read up to 10MB for preview (avoid loading huge files)
                    self.file_data = f.read(10 * 1024 * 1024)
                    file_size = os.path.getsize(file_path)
                    if file_size > 10 * 1024 * 1024:
                        # Indicate truncation
                        self.filename_var.set(f"{os.path.basename(file_path)} (truncated)")
                        
                    # Store file metadata
                    if os.path.exists(file_path):
                        stat = os.stat(file_path)
                        self.file_metadata["created"] = datetime.datetime.fromtimestamp(stat.st_ctime)
                        self.file_metadata["modified"] = datetime.datetime.fromtimestamp(stat.st_mtime)
                        self.file_metadata["accessed"] = datetime.datetime.fromtimestamp(stat.st_atime)
                        self.file_metadata["full_path"] = os.path.abspath(file_path)
                        
                    # Calculate file hashes
                    if file_size <= 50 * 1024 * 1024:  # Only for files under 50MB
                        with open(file_path, 'rb') as f:
                            md5 = hashlib.md5()
                            sha1 = hashlib.sha1()
                            
                            # Read in chunks to handle large files
                            for chunk in iter(lambda: f.read(8192), b''):
                                md5.update(chunk)
                                sha1.update(chunk)
                                
                            self.file_metadata["md5"] = md5.hexdigest()
                            self.file_metadata["sha1"] = sha1.hexdigest()
            
            # Update file size
            if self.file_data is not None:
                self.file_size = len(self.file_data)
                if self.file_size < 1024:
                    size_str = f"{self.file_size} bytes"
                elif self.file_size < 1024 * 1024:
                    size_str = f"{self.file_size / 1024:.2f} KB"
                else:
                    size_str = f"{self.file_size / (1024 * 1024):.2f} MB"
                self.filesize_var.set(size_str)
            else:
                self.filesize_var.set("-")
            
            # Detect file type
            self._detect_file_type()
            
            # Update view based on detected type
            self._update_view()
            
        except Exception as e:
            self.file_data = None
            self.filesize_var.set("-")
            self.filetype_var.set("Error")
            # Show error in the text view
            self.text_view.config(state=tk.NORMAL)
            self.text_view.delete(1.0, tk.END)
            self.text_view.insert(tk.END, f"Error loading file: {str(e)}")
            self.text_view.config(state=tk.DISABLED)
            self.view_mode.set("text")
            self.view_notebook.select(1)  # Select text tab
    
    def _detect_file_type(self):
        """
        Detect file type based on content signatures, extension, and heuristics.
        Enhanced to support more file formats including recovery-specific formats.
        """
        if not self.file_data:
            self.file_type = "unknown"
            self.filetype_var.set("Unknown")
            return
        
        # Check for file signatures first
        for signature, (file_type, display_name) in self.FILE_SIGNATURES.items():
            if self.file_data.startswith(signature):
                self.file_type = file_type
                self.filetype_var.set(display_name)
                return
        
        # Special case for RIFF-based formats (WAV, AVI)
        if self.file_data.startswith(b'RIFF'):
            if b'WAVE' in self.file_data[8:16]:
                self.file_type = "wav"
                self.filetype_var.set("WAV Audio")
                return
            elif b'AVI ' in self.file_data[8:16]:
                self.file_type = "avi"
                self.filetype_var.set("AVI Video")
                return
        
        # Special case for ZIP-based formats (Office documents)
        if self.file_data.startswith(b'PK\x03\x04'):
            # Check for Office Open XML formats
            for marker, (office_type, display_name) in self.OFFICE_SIGNATURES.items():
                if marker.encode('ascii') in self.file_data[:4096]:
                    self.file_type = office_type
                    self.filetype_var.set(display_name)
                    return
            
            # If not a specific Office format, treat as ZIP
            self.file_type = "zip"
            self.filetype_var.set("ZIP Archive")
            return
        
        # Additional text-based formats
        if b'JFIF' in self.file_data[:20]:
            self.file_type = "jpeg"
            self.filetype_var.set("JPEG Image")
        elif self.file_data.startswith(b'{\r\n') or self.file_data.startswith(b'{\n'):
            if self._is_probably_json():
                self.file_type = "json"
                self.filetype_var.set("JSON Data")
            else:
                self.file_type = "text"
                self.filetype_var.set("Text")
        elif self.file_data.startswith(b'<!DOCTYPE html') or self.file_data.startswith(b'<html'):
            self.file_type = "html"
            self.filetype_var.set("HTML Document")
        elif self.file_data.startswith(b'<?xml'):
            self.file_type = "xml"
            self.filetype_var.set("XML Document")
        elif self._is_probably_text():
            self.file_type = "text"
            self.filetype_var.set("Text")
        else:
            # Check file extension if available
            if self.file_path:
                ext = os.path.splitext(self.file_path)[1].lower()
                
                # Check our specialized extension mapping first
                if ext in self.EXTENSION_TYPES:
                    self.file_type, display_name = self.EXTENSION_TYPES[ext]
                    self.filetype_var.set(display_name)
                    return
                
                # Fall back to MIME type detection
                mime_type, _ = mimetypes.guess_type(self.file_path)
                
                if mime_type:
                    if mime_type.startswith('image/'):
                        self.file_type = mime_type.split('/')[1]
                        self.filetype_var.set(f"{self.file_type.upper()} Image")
                    elif mime_type.startswith('text/'):
                        self.file_type = "text"
                        self.filetype_var.set("Text")
                    elif mime_type.startswith('audio/'):
                        self.file_type = mime_type.split('/')[1]
                        self.filetype_var.set(f"{self.file_type.upper()} Audio")
                    elif mime_type.startswith('video/'):
                        self.file_type = mime_type.split('/')[1]
                        self.filetype_var.set(f"{self.file_type.upper()} Video")
                    elif mime_type == 'application/pdf':
                        self.file_type = "pdf"
                        self.filetype_var.set("PDF Document")
                    elif mime_type == 'application/zip':
                        self.file_type = "zip"
                        self.filetype_var.set("ZIP Archive")
                    else:
                        self.file_type = "binary"
                        self.filetype_var.set("Binary Data")
                else:
                    self.file_type = "binary"
                    self.filetype_var.set("Binary Data")
            else:
                self.file_type = "binary"
                self.filetype_var.set("Binary Data")
    
    def _is_probably_text(self):
        """Check if the data is likely text."""
        # Sample the first 1024 bytes (or less if file is smaller)
        sample = self.file_data[:min(1024, len(self.file_data))]
        
        # Count printable ASCII characters
        printable_count = sum(32 <= b <= 126 or b in (9, 10, 13) for b in sample)
        
        # If more than 90% are printable, it's probably text
        return printable_count / len(sample) > 0.9 if sample else False
    
    def _is_probably_json(self):
        """Check if the data is likely JSON."""
        try:
            import json
            # Try to parse as JSON
            json.loads(self.file_data.decode('utf-8'))
            return True
        except:
            return False
    
    def _update_view(self):
        """Update view based on current mode and file type."""
        mode = self.view_mode.get()
        
        # If auto, select based on file type
        if mode == "auto":
            if self.file_type in ["jpeg", "png", "gif", "bmp", "tiff"]:
                mode = "image"
            elif self.file_type in ["text", "html", "xml", "json"]:
                mode = "text"
            else:
                mode = "hex"
        
        # Switch to the appropriate view
        if mode == "hex":
            self._update_hex_view()
            self.view_notebook.select(0)  # Hex tab
        elif mode == "text":
            self._update_text_view()
            self.view_notebook.select(1)  # Text tab
        elif mode == "image":
            self._update_image_view()
            self.view_notebook.select(2)  # Image tab
        elif mode == "properties":
            self._update_properties_view()
            self.view_notebook.select(3)  # Properties tab
    
    def _change_view_mode(self):
        """Handle view mode change."""
        self._update_view()
    
    def _update_properties_view(self):
        """Update properties view with file metadata."""
        # Clear current properties
        for item in self.properties_tree.get_children():
            self.properties_tree.delete(item)
        
        if not self.file_data:
            return
            
        # Basic file information
        basic_info = self.properties_tree.insert("", "end", text=self._("Basic Information"), open=True)
        self.properties_tree.insert(basic_info, "end", text=self._("File Name"), values=(os.path.basename(self.file_path) if self.file_path else "Unknown",))
        self.properties_tree.insert(basic_info, "end", text=self._("File Type"), values=(self.filetype_var.get(),))
        self.properties_tree.insert(basic_info, "end", text=self._("File Size"), values=(self.filesize_var.get(),))
        
        if "full_path" in self.file_metadata:
            self.properties_tree.insert(basic_info, "end", text=self._("Full Path"), values=(self.file_metadata["full_path"],))
        
        # Date information
        if any(key in self.file_metadata for key in ["created", "modified", "accessed"]):
            date_info = self.properties_tree.insert("", "end", text=self._("Date Information"), open=True)
            if "created" in self.file_metadata:
                self.properties_tree.insert(date_info, "end", text=self._("Created"), 
                                          values=(self.file_metadata["created"].strftime("%Y-%m-%d %H:%M:%S"),))
            if "modified" in self.file_metadata:
                self.properties_tree.insert(date_info, "end", text=self._("Modified"), 
                                          values=(self.file_metadata["modified"].strftime("%Y-%m-%d %H:%M:%S"),))
            if "accessed" in self.file_metadata:
                self.properties_tree.insert(date_info, "end", text=self._("Accessed"), 
                                          values=(self.file_metadata["accessed"].strftime("%Y-%m-%d %H:%M:%S"),))
        
        # Hash information
        if "md5" in self.file_metadata or "sha1" in self.file_metadata:
            hash_info = self.properties_tree.insert("", "end", text=self._("File Hashes"), open=True)
            if "md5" in self.file_metadata:
                self.properties_tree.insert(hash_info, "end", text=self._("MD5"), values=(self.file_metadata["md5"],))
            if "sha1" in self.file_metadata:
                self.properties_tree.insert(hash_info, "end", text=self._("SHA1"), values=(self.file_metadata["sha1"],))
        
        # Format-specific information
        if self.file_type in ["jpeg", "png", "gif", "bmp", "tiff"]:
            try:
                # Add image-specific properties
                image_info = self.properties_tree.insert("", "end", text=self._("Image Properties"), open=True)
                img = Image.open(io.BytesIO(self.file_data))
                self.properties_tree.insert(image_info, "end", text=self._("Dimensions"), 
                                          values=(f"{img.width} × {img.height} pixels",))
                self.properties_tree.insert(image_info, "end", text=self._("Format"), values=(img.format,))
                self.properties_tree.insert(image_info, "end", text=self._("Mode"), values=(img.mode,))
                
                # Add EXIF data if available
                exif = img._getexif() if hasattr(img, '_getexif') and img._getexif() else None
                if exif:
                    exif_info = self.properties_tree.insert("", "end", text=self._("EXIF Metadata"), open=False)
                    for tag_id, value in exif.items():
                        tag_name = str(tag_id)  # Default to tag ID
                        # Convert to string representation for display
                        if isinstance(value, bytes):
                            try:
                                value = value.decode('utf-8', errors='replace')
                            except:
                                value = str(value)
                        value_str = str(value)
                        self.properties_tree.insert(exif_info, "end", text=tag_name, values=(value_str[:100] + ('...' if len(value_str) > 100 else ''),))
            except:
                pass
        
        # Add disk image specific properties if applicable
        if self.file_type in ["vmdk", "vhd", "vdi", "qcow2", "img", "iso", "raw", "dmg"]:
            disk_info = self.properties_tree.insert("", "end", text=self._("Disk Image Properties"), open=True)
            # Extract basic signature info
            if self.file_data.startswith(b'KDMV'):
                self.properties_tree.insert(disk_info, "end", text=self._("Format"), values=("VMware VMDK",))
            elif self.file_data.startswith(b'conectix'):
                self.properties_tree.insert(disk_info, "end", text=self._("Format"), values=("Microsoft VHD",))
            elif self.file_data.startswith(b'DRTIMG'):
                self.properties_tree.insert(disk_info, "end", text=self._("Format"), values=("DRT Disk Image",))
            self.properties_tree.insert(disk_info, "end", text=self._("Recovery Tool"), 
                                     values=("Click 'Restore' in Disk Image tab to recover this image",))
        
        # File system specific properties
        if self.file_type in ["mft", "ntfs", "log"]:
            fs_info = self.properties_tree.insert("", "end", text=self._("Filesystem Properties"), open=True)
            self.properties_tree.insert(fs_info, "end", text=self._("Type"), 
                                     values=(self.file_type.upper() + " Filesystem Data",))
            self.properties_tree.insert(fs_info, "end", text=self._("Recovery Tool"), 
                                     values=("Use NTFS Recovery option in Recover tab",))

    # Other methods would remain the same (hex view, text view, image view, etc.)