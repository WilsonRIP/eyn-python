"""
GUI module for EYN Python CLI

This module provides graphical user interfaces for various CLI functions,
including AI background removal with file upload and URL input options.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import os
import io
from pathlib import Path
from typing import Optional, Callable
import requests
from PIL import Image, ImageTk

from eyn_python.logging import get_logger

logger = get_logger(__name__)


class BackgroundRemovalGUI:
    """GUI for AI background removal with file upload and URL input."""
    
    def __init__(self, on_process_callback: Callable[[str, str, str], None]):
        """
        Initialize the background removal GUI.
        
        Args:
            on_process_callback: Function to call when user wants to process an image
                                Signature: callback(image_source, provider, output_path)
        """
        self.on_process_callback = on_process_callback
        self.root = None
        self.image_source = None
        self.provider = "picsart"
        self.output_path = None
        
    def show(self):
        """Show the GUI window."""
        self.root = tk.Tk()
        self.root.title("EYN Python - AI Background Removal")
        self.root.geometry("600x500")
        self.root.resizable(True, True)
        
        # Configure style
        style = ttk.Style()
        style.theme_use('clam')
        
        self._create_widgets()
        self._center_window()
        
        # Start the GUI
        self.root.mainloop()
    
    def _center_window(self):
        """Center the window on the screen."""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def _create_widgets(self):
        """Create and layout the GUI widgets."""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(
            main_frame, 
            text="🤖 AI Background Removal", 
            font=("Arial", 16, "bold")
        )
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Image source selection
        source_frame = ttk.LabelFrame(main_frame, text="Image Source", padding="10")
        source_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 20))
        source_frame.columnconfigure(1, weight=1)
        
        # File upload option
        ttk.Label(source_frame, text="📁 Upload Image:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        file_frame = ttk.Frame(source_frame)
        file_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        file_frame.columnconfigure(0, weight=1)
        
        self.file_path_var = tk.StringVar()
        file_entry = ttk.Entry(file_frame, textvariable=self.file_path_var, state="readonly")
        file_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 10))
        
        browse_btn = ttk.Button(file_frame, text="Browse", command=self._browse_file)
        browse_btn.grid(row=0, column=1)
        
        # URL input option
        ttk.Label(source_frame, text="🌐 Image URL:").grid(row=2, column=0, sticky=tk.W, pady=(0, 5))
        self.url_var = tk.StringVar()
        url_entry = ttk.Entry(source_frame, textvariable=self.url_var, width=50)
        url_entry.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Preview frame
        preview_frame = ttk.LabelFrame(main_frame, text="Preview", padding="10")
        preview_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 20))
        
        self.preview_label = ttk.Label(preview_frame, text="No image selected", anchor="center")
        self.preview_label.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        # Settings frame
        settings_frame = ttk.LabelFrame(main_frame, text="Settings", padding="10")
        settings_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 20))
        settings_frame.columnconfigure(1, weight=1)
        
        # Provider selection
        ttk.Label(settings_frame, text="AI Provider:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.provider_var = tk.StringVar(value="picsart")
        provider_combo = ttk.Combobox(
            settings_frame, 
            textvariable=self.provider_var,
            values=["picsart", "remove_bg", "clipdrop"],
            state="readonly",
            width=20
        )
        provider_combo.grid(row=0, column=1, sticky=tk.W, pady=(0, 10))
        
        # Output path
        ttk.Label(settings_frame, text="Save to:").grid(row=1, column=0, sticky=tk.W, pady=(0, 5))
        output_frame = ttk.Frame(settings_frame)
        output_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        output_frame.columnconfigure(0, weight=1)
        
        self.output_var = tk.StringVar()
        output_entry = ttk.Entry(output_frame, textvariable=self.output_var)
        output_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 10))
        
        output_browse_btn = ttk.Button(output_frame, text="Browse", command=self._browse_output)
        output_browse_btn.grid(row=0, column=1)
        
        # Buttons frame
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.grid(row=4, column=0, columnspan=2, pady=(0, 10))
        
        # Process button
        self.process_btn = ttk.Button(
            buttons_frame, 
            text="🚀 Remove Background", 
            command=self._process_image,
            style="Accent.TButton"
        )
        self.process_btn.grid(row=0, column=0, padx=(0, 10))
        
        # Cancel button
        cancel_btn = ttk.Button(buttons_frame, text="❌ Cancel", command=self._cancel)
        cancel_btn.grid(row=0, column=1)
        
        # Progress bar
        self.progress_var = tk.StringVar(value="Ready")
        progress_label = ttk.Label(main_frame, textvariable=self.progress_var)
        progress_label.grid(row=5, column=0, columnspan=2, pady=(10, 0))
        
        self.progress_bar = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress_bar.grid(row=6, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(5, 0))
        
        # Bind events
        url_entry.bind('<KeyRelease>', self._on_url_change)
        file_entry.bind('<FocusIn>', self._on_file_focus)
        
        # Set default output path
        default_output = str(Path.home() / "Desktop" / "background_removed.png")
        self.output_var.set(default_output)
    
    def _browse_file(self):
        """Open file dialog to select an image file."""
        filetypes = [
            ("Image files", "*.jpg *.jpeg *.png *.webp *.bmp *.gif"),
            ("All files", "*.*")
        ]
        
        filename = filedialog.askopenfilename(
            title="Select Image File",
            filetypes=filetypes
        )
        
        if filename:
            self.file_path_var.set(filename)
            self.url_var.set("")  # Clear URL when file is selected
            self._update_preview(filename)
    
    def _browse_output(self):
        """Open file dialog to select output path."""
        filetypes = [
            ("PNG files", "*.png"),
            ("JPEG files", "*.jpg *.jpeg"),
            ("All files", "*.*")
        ]
        
        filename = filedialog.asksaveasfilename(
            title="Save Result As",
            filetypes=filetypes,
            defaultextension=".png"
        )
        
        if filename:
            self.output_var.set(filename)
    
    def _on_url_change(self, event):
        """Handle URL input changes."""
        if self.url_var.get().strip():
            self.file_path_var.set("")  # Clear file when URL is entered
            self._update_preview_from_url(self.url_var.get().strip())
    
    def _on_file_focus(self, event):
        """Handle file input focus."""
        if self.file_path_var.get():
            self.url_var.set("")  # Clear URL when file is focused
    
    def _update_preview(self, image_path: str):
        """Update the preview with a local image file."""
        try:
            # Load and resize image for preview
            image = Image.open(image_path)
            image.thumbnail((200, 200), Image.Resampling.LANCZOS)
            
            # Convert to PhotoImage
            photo = ImageTk.PhotoImage(image)
            self.preview_label.configure(image=photo, text="")
            self.preview_label.image = photo  # Keep a reference
            
            self.image_source = image_path
            self.progress_var.set(f"Preview: {os.path.basename(image_path)}")
            
        except Exception as e:
            self.preview_label.configure(image="", text="❌ Invalid image file")
            self.preview_label.image = None
            self.image_source = None
            logger.error(f"Error loading image preview: {e}")
    
    def _update_preview_from_url(self, url: str):
        """Update the preview with an image from URL."""
        def load_url_image():
            try:
                self.progress_var.set("Loading image from URL...")
                response = requests.get(url, timeout=10)
                response.raise_for_status()
                
                # Load image from bytes
                image = Image.open(io.BytesIO(response.content))
                image.thumbnail((200, 200), Image.Resampling.LANCZOS)
                
                # Convert to PhotoImage
                photo = ImageTk.PhotoImage(image)
                self.preview_label.configure(image=photo, text="")
                self.preview_label.image = photo  # Keep a reference
                
                self.image_source = url
                self.progress_var.set(f"Preview: {url[:50]}...")
                
            except Exception as e:
                self.preview_label.configure(image="", text="❌ Failed to load image from URL")
                self.preview_label.image = None
                self.image_source = None
                self.progress_var.set("❌ Invalid URL or image")
                logger.error(f"Error loading image from URL: {e}")
        
        # Load image in a separate thread to avoid blocking UI
        threading.Thread(target=load_url_image, daemon=True).start()
    
    def _process_image(self):
        """Process the selected image for background removal."""
        if not self.image_source:
            messagebox.showerror("Error", "Please select an image file or enter an image URL")
            return
        
        if not self.output_var.get().strip():
            messagebox.showerror("Error", "Please specify an output path")
            return
        
        # Disable process button and show progress
        self.process_btn.configure(state="disabled")
        self.progress_bar.start()
        self.progress_var.set("Processing image...")
        
        # Get settings
        provider = self.provider_var.get()
        output_path = self.output_var.get().strip()
        
        def process_in_thread():
            try:
                # Call the callback function
                self.on_process_callback(self.image_source, provider, output_path)
                
                # Update UI on success
                self.root.after(0, self._on_process_success)
                
            except Exception as e:
                # Update UI on error
                self.root.after(0, lambda: self._on_process_error(str(e)))
        
        # Process in a separate thread
        threading.Thread(target=process_in_thread, daemon=True).start()
    
    def _on_process_success(self):
        """Handle successful processing."""
        self.progress_bar.stop()
        self.progress_var.set("✅ Background removal completed!")
        self.process_btn.configure(state="normal")
        
        messagebox.showinfo("Success", f"Background removed successfully!\nSaved to: {self.output_var.get()}")
    
    def _on_process_error(self, error_message: str):
        """Handle processing error."""
        self.progress_bar.stop()
        self.progress_var.set("❌ Processing failed")
        self.process_btn.configure(state="normal")
        
        messagebox.showerror("Error", f"Background removal failed:\n{error_message}")
    
    def _cancel(self):
        """Cancel and close the window."""
        self.root.destroy()


def show_background_removal_gui(on_process_callback: Callable[[str, str, str], None]):
    """
    Show the background removal GUI.
    
    Args:
        on_process_callback: Function to call when user wants to process an image
                            Signature: callback(image_source, provider, output_path)
    """
    gui = BackgroundRemovalGUI(on_process_callback)
    gui.show()
