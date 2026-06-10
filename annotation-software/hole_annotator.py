"""
Bee House Hole Annotation Tool
Standalone Python Application

Requirements:
pip install tkinter pillow opencv-python numpy

Usage:
python hole_annotator.py
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import cv2
import numpy as np
import os
import json
from pathlib import Path
import math

class HoleAnnotator:
    def __init__(self, root):
        self.root = root
        self.root.title("🐝 Bee House Hole Annotation Tool")
        self.root.geometry("1200x900")
        
        # Data storage
        self.images = []
        self.current_index = 0
        self.annotations = {}  # {image_name: [{'x': x, 'y': y, 'type': 'filled/empty', 'id': id}]}
        self.current_mode = 'filled'
        
        # Display variables
        self.current_image = None
        self.photo = None
        self.canvas_scale = 1.0
        self.canvas_offset_x = 0
        self.canvas_offset_y = 0
        
        # Colors
        self.colors = {
            'filled': '#8B4513',
            'empty': '#000000',
            'filled_fill': '#D2691E',
            'empty_fill': '#333333'
        }
        
        self.setup_ui()
        self.setup_bindings()
        
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Instructions
        instructions = ttk.LabelFrame(main_frame, text="Instructions", padding=10)
        instructions.pack(fill=tk.X, pady=(0, 10))
        
        inst_text = (
            "1. Load Images → Select your 435 bee house images\n"
            "2. Choose Mode → 'Filled' for mud-filled holes, 'Empty' for clear holes\n"
            "3. Click holes to annotate → They'll be marked with colored circles\n"
            "4. Right-click to remove annotations\n"
            "5. Use keyboard: A/D or ←/→ for navigation, F/E to switch modes\n"
            "6. Export when done → Creates YOLO format training files"
        )
        ttk.Label(instructions, text=inst_text, justify=tk.LEFT).pack()
        
        # Control panel
        control_frame = ttk.Frame(main_frame)
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Load images button
        ttk.Button(control_frame, text="📁 Load Images", 
                  command=self.load_images).pack(side=tk.LEFT, padx=(0, 20))
        
        # Mode selection
        mode_frame = ttk.LabelFrame(control_frame, text="Annotation Mode")
        mode_frame.pack(side=tk.LEFT, padx=(0, 20))
        
        self.mode_var = tk.StringVar(value='filled')
        ttk.Radiobutton(mode_frame, text="🟤 Filled Holes", variable=self.mode_var, 
                       value='filled', command=self.change_mode).pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(mode_frame, text="⚫ Empty Holes", variable=self.mode_var, 
                       value='empty', command=self.change_mode).pack(side=tk.LEFT, padx=5)
        
        # Navigation
        nav_frame = ttk.LabelFrame(control_frame, text="Navigation")
        nav_frame.pack(side=tk.LEFT, padx=(0, 20))
        
        self.prev_btn = ttk.Button(nav_frame, text="← Previous", command=self.prev_image)
        self.prev_btn.pack(side=tk.LEFT, padx=2)
        
        self.next_btn = ttk.Button(nav_frame, text="Next →", command=self.next_image)
        self.next_btn.pack(side=tk.LEFT, padx=2)
        
        # Progress and counts
        info_frame = ttk.Frame(main_frame)
        info_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.progress_label = ttk.Label(info_frame, text="No images loaded", font=('Arial', 10))
        self.progress_label.pack(side=tk.LEFT)
        
        self.counts_label = ttk.Label(info_frame, text="Filled: 0 | Empty: 0 | Total: 0", 
                                     font=('Arial', 10, 'bold'))
        self.counts_label.pack(side=tk.RIGHT)
        
        # Canvas frame with scrollbars
        canvas_frame = ttk.Frame(main_frame)
        canvas_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create canvas with scrollbars
        self.canvas = tk.Canvas(canvas_frame, bg='white')
        v_scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.VERTICAL, command=self.canvas.yview)
        h_scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL, command=self.canvas.xview)
        self.canvas.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Pack scrollbars and canvas
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Export button
        export_frame = ttk.Frame(main_frame)
        export_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.export_btn = ttk.Button(export_frame, text="💾 Export Annotations (YOLO Format)", 
                                    command=self.export_annotations, state=tk.DISABLED)
        self.export_btn.pack(side=tk.LEFT)
        
        # Auto-save checkbox
        self.autosave_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(export_frame, text="Auto-save progress", 
                       variable=self.autosave_var).pack(side=tk.RIGHT)
        
    def setup_bindings(self):
        # Canvas bindings
        self.canvas.bind("<Button-1>", self.canvas_click)
        self.canvas.bind("<Button-3>", self.canvas_right_click)  # Right click
        
        # Keyboard bindings
        self.root.bind("<Left>", lambda e: self.prev_image())
        self.root.bind("<Right>", lambda e: self.next_image())
        self.root.bind("<a>", lambda e: self.prev_image())
        self.root.bind("<d>", lambda e: self.next_image())
        self.root.bind("<f>", lambda e: self.set_mode('filled'))
        self.root.bind("<e>", lambda e: self.set_mode('empty'))
        self.root.bind("<space>", lambda e: self.next_image())
        
        # Focus on root for keyboard events
        self.root.focus_set()
        
    def load_images(self):
        filetypes = [
            ("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff *.tif"),
            ("All files", "*.*")
        ]
        
        filenames = filedialog.askopenfilenames(
            title="Select Bee House Images",
            filetypes=filetypes
        )
        
        if not filenames:
            return
            
        self.images = []
        self.annotations = {}
        
        # Load images
        for filename in sorted(filenames):
            try:
                img = Image.open(filename)
                img_name = os.path.basename(filename)
                
                self.images.append({
                    'path': filename,
                    'name': img_name,
                    'image': img,
                    'width': img.width,
                    'height': img.height
                })
                
                self.annotations[img_name] = []
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load {filename}: {str(e)}")
        
        if self.images:
            self.current_index = 0
            self.display_current_image()
            self.update_ui()
            self.export_btn.config(state=tk.NORMAL)
            
            # Try to load existing annotations
            self.load_progress()
            
            messagebox.showinfo("Success", f"Loaded {len(self.images)} images successfully!")
    
    def display_current_image(self):
        if not self.images:
            return
            
        current = self.images[self.current_index]
        img = current['image']
        
        # Calculate scale to fit canvas
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        if canvas_width <= 1 or canvas_height <= 1:
            # Canvas not ready yet, try again later
            self.root.after(100, self.display_current_image)
            return
        
        scale_x = canvas_width / img.width
        scale_y = canvas_height / img.height
        self.canvas_scale = min(scale_x, scale_y, 1.0)  # Don't upscale
        
        # Resize image
        new_width = int(img.width * self.canvas_scale)
        new_height = int(img.height * self.canvas_scale)
        
        display_img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        self.photo = ImageTk.PhotoImage(display_img)
        
        # Clear canvas and add image
        self.canvas.delete("all")
        
        # Center image on canvas
        self.canvas_offset_x = (canvas_width - new_width) // 2
        self.canvas_offset_y = (canvas_height - new_height) // 2
        
        self.canvas.create_image(self.canvas_offset_x, self.canvas_offset_y, 
                               anchor=tk.NW, image=self.photo)
        
        # Draw annotations
        self.draw_annotations()
        
        # Update scroll region
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        
    def draw_annotations(self):
        if not self.images:
            return
            
        current_img_name = self.images[self.current_index]['name']
        annotations = self.annotations.get(current_img_name, [])
        
        for ann in annotations:
            # Convert image coordinates to canvas coordinates
            canvas_x = ann['x'] * self.canvas_scale + self.canvas_offset_x
            canvas_y = ann['y'] * self.canvas_scale + self.canvas_offset_y
            
            # Draw circle
            radius = 8
            color = self.colors[ann['type']]
            fill_color = self.colors[f"{ann['type']}_fill"]
            
            # Outer circle (border)
            self.canvas.create_oval(
                canvas_x - radius, canvas_y - radius,
                canvas_x + radius, canvas_y + radius,
                outline=color, width=3, tags=f"annotation_{ann['id']}"
            )
            
            # Inner circle (fill)
            self.canvas.create_oval(
                canvas_x - radius + 3, canvas_y - radius + 3,
                canvas_x + radius - 3, canvas_y + radius - 3,
                fill=fill_color, outline="", tags=f"annotation_{ann['id']}"
            )
    
    def canvas_click(self, event):
        if not self.images:
            return
            
        # Convert canvas coordinates to image coordinates
        canvas_x = self.canvas.canvasx(event.x)
        canvas_y = self.canvas.canvasy(event.y)
        
        # Check if click is within image bounds
        img_x = canvas_x - self.canvas_offset_x
        img_y = canvas_y - self.canvas_offset_y
        
        if img_x < 0 or img_y < 0:
            return
            
        # Convert to original image coordinates
        orig_x = img_x / self.canvas_scale
        orig_y = img_y / self.canvas_scale
        
        current_img = self.images[self.current_index]
        if orig_x > current_img['width'] or orig_y > current_img['height']:
            return
        
        # Add annotation
        annotation = {
            'x': orig_x,
            'y': orig_y,
            'type': self.current_mode,
            'id': len(self.annotations[current_img['name']]) + 1
        }
        
        self.annotations[current_img['name']].append(annotation)
        self.display_current_image()
        self.update_counts()
        
        # Auto-save if enabled
        if self.autosave_var.get():
            self.save_progress()
    
    def canvas_right_click(self, event):
        if not self.images:
            return
            
        canvas_x = self.canvas.canvasx(event.x)
        canvas_y = self.canvas.canvasy(event.y)
        
        current_img_name = self.images[self.current_index]['name']
        annotations = self.annotations[current_img_name]
        
        # Find closest annotation within 20 pixels
        min_distance = 20
        closest_index = -1
        
        for i, ann in enumerate(annotations):
            ann_canvas_x = ann['x'] * self.canvas_scale + self.canvas_offset_x
            ann_canvas_y = ann['y'] * self.canvas_scale + self.canvas_offset_y
            
            distance = math.sqrt((canvas_x - ann_canvas_x)**2 + (canvas_y - ann_canvas_y)**2)
            if distance < min_distance:
                min_distance = distance
                closest_index = i
        
        # Remove annotation if found
        if closest_index >= 0:
            annotations.pop(closest_index)
            self.display_current_image()
            self.update_counts()
            
            if self.autosave_var.get():
                self.save_progress()
    
    def change_mode(self):
        self.current_mode = self.mode_var.get()
    
    def set_mode(self, mode):
        self.current_mode = mode
        self.mode_var.set(mode)
    
    def prev_image(self):
        if self.images and self.current_index > 0:
            self.current_index -= 1
            self.display_current_image()
            self.update_ui()
    
    def next_image(self):
        if self.images and self.current_index < len(self.images) - 1:
            self.current_index += 1
            self.display_current_image()
            self.update_ui()
    
    def update_ui(self):
        if not self.images:
            self.progress_label.config(text="No images loaded")
            self.prev_btn.config(state=tk.DISABLED)
            self.next_btn.config(state=tk.DISABLED)
            return
        
        # Update progress
        current_img = self.images[self.current_index]
        progress_text = f"Image {self.current_index + 1} of {len(self.images)}: {current_img['name']}"
        self.progress_label.config(text=progress_text)
        
        # Update navigation buttons
        self.prev_btn.config(state=tk.NORMAL if self.current_index > 0 else tk.DISABLED)
        self.next_btn.config(state=tk.NORMAL if self.current_index < len(self.images) - 1 else tk.DISABLED)
        
        self.update_counts()
    
    def update_counts(self):
        if not self.images:
            return
            
        current_img_name = self.images[self.current_index]['name']
        annotations = self.annotations.get(current_img_name, [])
        
        filled_count = sum(1 for ann in annotations if ann['type'] == 'filled')
        empty_count = sum(1 for ann in annotations if ann['type'] == 'empty')
        total_count = len(annotations)
        
        self.counts_label.config(text=f"Filled: {filled_count} | Empty: {empty_count} | Total: {total_count}")
    
    def save_progress(self):
        """Save current progress to JSON file"""
        if not self.images:
            return
            
        progress_file = "annotation_progress.json"
        
        # Prepare data for saving
        save_data = {
            'images': [{'path': img['path'], 'name': img['name']} for img in self.images],
            'annotations': self.annotations,
            'current_index': self.current_index
        }
        
        try:
            with open(progress_file, 'w') as f:
                json.dump(save_data, f, indent=2)
        except Exception as e:
            print(f"Failed to save progress: {e}")
    
    def load_progress(self):
        """Load previous progress from JSON file"""
        progress_file = "annotation_progress.json"
        
        if not os.path.exists(progress_file):
            return
            
        try:
            with open(progress_file, 'r') as f:
                save_data = json.load(f)
            
            # Restore annotations for matching images
            saved_annotations = save_data.get('annotations', {})
            for img_name, annotations in saved_annotations.items():
                if img_name in self.annotations:
                    self.annotations[img_name] = annotations
            
            self.display_current_image()
            self.update_ui()
            
            messagebox.showinfo("Progress Loaded", 
                              f"Restored previous annotations from {progress_file}")
            
        except Exception as e:
            print(f"Failed to load progress: {e}")
    
    def export_annotations(self):
        if not self.images:
            messagebox.showwarning("Warning", "No images loaded!")
            return
        
        # Choose export directory
        export_dir = filedialog.askdirectory(title="Select Export Directory")
        if not export_dir:
            return
        
        export_path = Path(export_dir)
        
        # Create YOLO format files
        exported_count = 0
        total_filled = 0
        total_empty = 0
        
        for img_data in self.images:
            img_name = img_data['name']
            annotations = self.annotations.get(img_name, [])
            
            if not annotations:
                continue
            
            # Create YOLO format content
            yolo_lines = []
            for ann in annotations:
                # YOLO format: class_id center_x center_y width height (all normalized)
                class_id = 1 if ann['type'] == 'filled' else 0
                center_x = ann['x'] / img_data['width']
                center_y = ann['y'] / img_data['height']
                width = 0.05  # Estimate 5% of image width
                height = 0.05  # Estimate 5% of image height
                
                yolo_lines.append(f"{class_id} {center_x:.6f} {center_y:.6f} {width:.6f} {height:.6f}")
                
                if ann['type'] == 'filled':
                    total_filled += 1
                else:
                    total_empty += 1
            
            # Save annotation file
            txt_filename = Path(img_name).stem + '.txt'
            txt_path = export_path / txt_filename
            
            with open(txt_path, 'w') as f:
                f.write('\n'.join(yolo_lines))
            
            exported_count += 1
        
        # Create summary file
        summary_content = f"""Annotation Export Summary
========================
Export Date: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}
Total Images: {len(self.images)}
Images with Annotations: {exported_count}
Total Filled Holes: {total_filled}
Total Empty Holes: {total_empty}
Total Annotations: {total_filled + total_empty}

YOLO Format Information:
- Class 0: Empty holes
- Class 1: Filled holes
- Coordinates are normalized (0.0 to 1.0)
- Format: class_id center_x center_y width height

Files exported to: {export_path}
"""
        
        summary_path = export_path / 'annotation_summary.txt'
        with open(summary_path, 'w') as f:
            f.write(summary_content)
        
        # Create classes.txt for YOLO training
        classes_path = export_path / 'classes.txt'
        with open(classes_path, 'w') as f:
            f.write('empty\nfilled\n')
        
        messagebox.showinfo("Export Complete", 
                          f"Successfully exported {exported_count} annotation files!\n\n"
                          f"Total annotations: {total_filled + total_empty}\n"
                          f"Filled holes: {total_filled}\n"
                          f"Empty holes: {total_empty}\n\n"
                          f"Files saved to: {export_path}")

def main():
    # Add pandas import for timestamp
    try:
        import pandas as pd
    except ImportError:
        # Fallback if pandas not available
        import datetime
        class pd:
            class Timestamp:
                @staticmethod
                def now():
                    return datetime.datetime.now()
    
    root = tk.Tk()
    app = HoleAnnotator(root)
    
    # Center window on screen
    root.update_idletasks()
    x = (root.winfo_screenwidth() - root.winfo_width()) // 2
    y = (root.winfo_screenheight() - root.winfo_height()) // 2
    root.geometry(f"+{x}+{y}")
    
    root.mainloop()

if __name__ == "__main__":
    main()
