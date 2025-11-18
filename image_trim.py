#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Image Trimming Utility
Automatically trims black and white margins from images.
"""

from PIL import Image
from typing import Tuple, Optional


def is_black_or_white_pixel(pixel: Tuple[int, int, int], threshold: int = 10) -> bool:
    """
    Check if a pixel is black or white (or nearly black/white).
    
    Args:
        pixel: RGB tuple (r, g, b)
        threshold: Threshold for "nearly" black/white (default: 10)
                   For black: values 0-threshold
                   For white: values (255-threshold)-255
    
    Returns:
        True if pixel is black or white, False otherwise
    """
    r, g, b = pixel[:3]  # Handle RGBA if present
    
    # Check if nearly black (all values <= threshold)
    is_black = r <= threshold and g <= threshold and b <= threshold
    
    # Check if nearly white (all values >= 255 - threshold)
    is_white = r >= (255 - threshold) and g >= (255 - threshold) and b >= (255 - threshold)
    
    return is_black or is_white


def find_content_bounds(image: Image.Image, threshold: int = 10) -> Tuple[int, int, int, int]:
    """
    Find the bounding box of non-black/white content in an image.
    
    Args:
        image: PIL Image object
        threshold: Threshold for black/white detection (default: 10)
    
    Returns:
        Tuple of (left, top, right, bottom) bounding box
    """
    width, height = image.size
    pixels = image.load()
    
    # Find top boundary
    top = 0
    for y in range(height):
        for x in range(width):
            if not is_black_or_white_pixel(pixels[x, y], threshold):
                top = y
                break
        else:
            continue
        break
    
    # Find bottom boundary
    bottom = height - 1
    for y in range(height - 1, -1, -1):
        for x in range(width):
            if not is_black_or_white_pixel(pixels[x, y], threshold):
                bottom = y
                break
        else:
            continue
        break
    
    # Find left boundary
    left = 0
    for x in range(width):
        for y in range(height):
            if not is_black_or_white_pixel(pixels[x, y], threshold):
                left = x
                break
        else:
            continue
        break
    
    # Find right boundary
    right = width - 1
    for x in range(width - 1, -1, -1):
        for y in range(height):
            if not is_black_or_white_pixel(pixels[x, y], threshold):
                right = x
                break
        else:
            continue
        break
    
    return (left, top, right + 1, bottom + 1)  # right and bottom are exclusive in crop


def trim_image(image: Image.Image, threshold: int = 10) -> Image.Image:
    """
    Trim black and white margins from an image.
    
    Args:
        image: PIL Image object
        threshold: Threshold for black/white detection (default: 10)
    
    Returns:
        Trimmed PIL Image object
    """
    # Convert to RGB if necessary
    if image.mode != 'RGB':
        image = image.convert('RGB')
    
    # Find content bounds
    bounds = find_content_bounds(image, threshold)
    left, top, right, bottom = bounds
    
    # If bounds are invalid, return original image
    if left >= right or top >= bottom:
        return image
    
    # Crop the image
    trimmed = image.crop((left, top, right, bottom))
    
    return trimmed


def trim_image_file(input_path: str, output_path: str, threshold: int = 10) -> bool:
    """
    Trim black and white margins from an image file.
    
    Args:
        input_path: Path to input image file
        output_path: Path to save trimmed image
        threshold: Threshold for black/white detection (default: 10)
    
    Returns:
        True if successful, False otherwise
    """
    try:
        # Open image
        image = Image.open(input_path)
        
        # Trim margins
        trimmed = trim_image(image, threshold)
        
        # Save trimmed image
        trimmed.save(output_path)
        
        return True
    except Exception as e:
        print(f"Error trimming image {input_path}: {e}")
        return False

