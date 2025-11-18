#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Screenshot Utilities
Functions for taking screenshots and selecting screen regions with mouse.
"""

import time
import pyautogui
from PIL import Image
import tkinter as tk
from typing import Tuple, Optional


def select_region_with_mouse() -> Optional[Tuple[int, int, int, int]]:
    """
    Allow user to select a screen region by dragging the mouse.
    Draws a rectangle and displays coordinates.
    
    Returns:
        Tuple of (left, top, right, bottom) or None if cancelled
    """
    root = tk.Tk()
    root.attributes('-fullscreen', True)
    root.attributes('-alpha', 0.3)  # Semi-transparent overlay
    root.attributes('-topmost', True)
    root.configure(bg='black')
    
    canvas = tk.Canvas(root, highlightthickness=0, bg='black')
    canvas.pack(fill=tk.BOTH, expand=True)
    
    start_x = None
    start_y = None
    rect_id = None
    coord_label = None
    
    def on_mouse_press(event):
        nonlocal start_x, start_y, rect_id, coord_label
        start_x = event.x
        start_y = event.y
        
        # Remove previous rectangle and label
        if rect_id:
            canvas.delete(rect_id)
        if coord_label:
            canvas.delete(coord_label)
        
        # Create rectangle
        rect_id = canvas.create_rectangle(
            start_x, start_y, start_x, start_y,
            outline='red', width=2
        )
        
        # Create coordinate label
        coord_label = canvas.create_text(
            start_x + 5, start_y - 15,
            text=f"({start_x}, {start_y})",
            fill='yellow', font=('Arial', 12, 'bold'),
            anchor='nw'
        )
    
    def on_mouse_drag(event):
        nonlocal rect_id, coord_label, start_x, start_y
        if start_x is None or start_y is None:
            return
        
        # Update rectangle
        if rect_id:
            canvas.delete(rect_id)
        rect_id = canvas.create_rectangle(
            start_x, start_y, event.x, event.y,
            outline='red', width=2
        )
        
        # Update coordinate label
        if coord_label:
            canvas.delete(coord_label)
        width = abs(event.x - start_x)
        height = abs(event.y - start_y)
        coord_label = canvas.create_text(
            min(start_x, event.x) + 5, min(start_y, event.y) - 15,
            text=f"({min(start_x, event.x)}, {min(start_y, event.y)}) - ({max(start_x, event.x)}, {max(start_y, event.y)})\n{width}x{height}",
            fill='yellow', font=('Arial', 12, 'bold'),
            anchor='nw'
        )
    
    def on_mouse_release(event):
        nonlocal start_x, start_y
        if start_x is None or start_y is None:
            return
        
        # Calculate region
        left = min(start_x, event.x)
        top = min(start_y, event.y)
        right = max(start_x, event.x)
        bottom = max(start_y, event.y)
        
        # Store result and close
        root.region = (left, top, right, bottom)
        root.quit()
    
    def on_escape(event):
        root.region = None
        root.quit()
    
    canvas.bind('<Button-1>', on_mouse_press)
    canvas.bind('<B1-Motion>', on_mouse_drag)
    canvas.bind('<ButtonRelease-1>', on_mouse_release)
    root.bind('<Escape>', on_escape)
    
    # Instructions
    instruction = canvas.create_text(
        root.winfo_screenwidth() // 2,
        50,
        text="Drag to select region. Press ESC to cancel.",
        fill='white', font=('Arial', 16, 'bold'),
        anchor='center'
    )
    
    root.region = None
    root.mainloop()
    
    region = getattr(root, 'region', None)
    root.destroy()
    
    return region


def take_screenshot(region: Tuple[int, int, int, int], output_path: str) -> Tuple[bool, Optional[Image.Image]]:
    """
    Take a screenshot of the specified region.
    
    Args:
        region: Tuple of (left, top, right, bottom)
        output_path: Path to save the screenshot
        
    Returns:
        Tuple of (success: bool, image: PIL Image or None)
    """
    try:
        left, top, right, bottom = region
        width = right - left
        height = bottom - top
        
        # Take screenshot of the region
        screenshot = pyautogui.screenshot(region=(left, top, width, height))
        screenshot.save(output_path)
        return (True, screenshot)
    except Exception as e:
        print(f"Error taking screenshot: {e}")
        return (False, None)


def take_screenshot_with_trim(region: Tuple[int, int, int, int], output_path: str, threshold: int = 10) -> Tuple[bool, Optional[Image.Image]]:
    """
    Take a screenshot of the specified region and trim black/white margins.
    
    Args:
        region: Tuple of (left, top, right, bottom)
        output_path: Path to save the screenshot
        threshold: Threshold for black/white detection (default: 10)
        
    Returns:
        Tuple of (success: bool, image: PIL Image or None)
    """
    try:
        from image_trim import trim_image
        
        # Take screenshot
        success, image = take_screenshot(region, output_path)
        if not success or image is None:
            return (False, None)
        
        # Trim margins
        trimmed_image = trim_image(image, threshold)
        
        # Save trimmed image
        trimmed_image.save(output_path)
        return (True, trimmed_image)
    except Exception as e:
        print(f"Error taking screenshot with trim: {e}")
        return (False, None)

