#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kindle Screenshot Tool
Automatically captures screenshots of Kindle App pages and combines them into PDF.
"""

import os
import sys
import time
import argparse
import hashlib
from pathlib import Path
from typing import List, Tuple, Optional

try:
    import win32gui
    import win32con
    import win32api
    import win32process
except ImportError:
    print("Error: pywin32 is not installed. Please install it with: pip install pywin32")
    sys.exit(1)

try:
    import pyautogui
except ImportError:
    print("Error: pyautogui is not installed. Please install it with: pip install pyautogui")
    sys.exit(1)

try:
    from PIL import Image
except ImportError:
    print("Error: Pillow is not installed. Please install it with: pip install Pillow")
    sys.exit(1)


def get_active_window() -> Optional[Tuple[int, str]]:
    """
    Get the currently active window handle and title.
    
    Returns:
        Tuple of (window_handle, window_title) or None if failed
    """
    try:
        hwnd = win32gui.GetForegroundWindow()
        title = win32gui.GetWindowText(hwnd)
        return (hwnd, title)
    except Exception as e:
        print(f"Error getting active window: {e}")
        return None


def find_kindle_windows() -> List[Tuple[int, str]]:
    """
    Find all windows with "kindle" in the title.
    
    Returns:
        List of tuples (window_handle, window_title)
    """
    kindle_windows = []
    
    def enum_handler(hwnd, ctx):
        if win32gui.IsWindowVisible(hwnd):
            title = win32gui.GetWindowText(hwnd)
            if title and 'kindle' in title.lower():
                kindle_windows.append((hwnd, title))
        return True
    
    try:
        win32gui.EnumWindows(enum_handler, None)
    except Exception as e:
        print(f"Error enumerating windows: {e}")
    
    return kindle_windows


def select_kindle_window() -> Optional[Tuple[int, str]]:
    """
    Find and select a Kindle window.
    If multiple windows are found, let the user choose.
    
    Returns:
        Tuple of (window_handle, window_title) or None if failed
    """
    kindle_windows = find_kindle_windows()
    
    if not kindle_windows:
        print("Error: No Kindle windows found")
        print("Please make sure Kindle App is running and has a visible window.")
        return None
    
    if len(kindle_windows) == 1:
        hwnd, title = kindle_windows[0]
        print(f"Found Kindle window: {title}")
        return (hwnd, title)
    
    # Multiple windows found - let user choose
    print(f"\nFound {len(kindle_windows)} Kindle window(s):")
    print("-" * 60)
    for i, (hwnd, title) in enumerate(kindle_windows, 1):
        # Get window dimensions for display
        try:
            rect = win32gui.GetWindowRect(hwnd)
            width = rect[2] - rect[0]
            height = rect[3] - rect[1]
            print(f"  {i}. {title}")
            print(f"     Size: {width}x{height}")
        except:
            print(f"  {i}. {title}")
    print("-" * 60)
    
    while True:
        try:
            choice = input(f"\nSelect window (1-{len(kindle_windows)}) or 'q' to quit: ").strip()
            if choice.lower() == 'q':
                return None
            
            index = int(choice) - 1
            if 0 <= index < len(kindle_windows):
                hwnd, title = kindle_windows[index]
                print(f"Selected: {title}")
                return (hwnd, title)
            else:
                print(f"Please enter a number between 1 and {len(kindle_windows)}")
        except ValueError:
            print("Please enter a valid number or 'q' to quit")
        except KeyboardInterrupt:
            print("\nCancelled by user")
            return None


def activate_window(hwnd: int) -> bool:
    """
    Activate and bring a window to the foreground (最前面に表示).
    Uses multiple methods including AttachThreadInput to ensure the window is activated.
    
    Args:
        hwnd: Window handle
        
    Returns:
        True if successful, False otherwise
    """
    try:
        # Get the thread ID of the target window
        target_thread_id = win32process.GetWindowThreadProcessId(hwnd)[0]
        # Get the thread ID of the current foreground window
        current_hwnd = win32gui.GetForegroundWindow()
        current_thread_id = win32process.GetWindowThreadProcessId(current_hwnd)[0] if current_hwnd else None
        
        # Attach to the target window's thread if different
        attached = False
        if current_thread_id and current_thread_id != target_thread_id:
            try:
                win32process.AttachThreadInput(current_thread_id, target_thread_id, True)
                attached = True
            except:
                pass
        
        try:
            # Method 1: Show the window if it's minimized
            win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
            time.sleep(0.1)
            
            # Method 2: Show window normally (ensure it's visible)
            win32gui.ShowWindow(hwnd, win32con.SW_SHOW)
            time.sleep(0.1)
            
            # Method 3: Set window position to top (最前面に配置)
            try:
                win32gui.SetWindowPos(
                    hwnd,
                    win32con.HWND_TOP,  # 最前面に配置
                    0, 0, 0, 0,
                    win32con.SWP_NOMOVE | win32con.SWP_NOSIZE | win32con.SWP_SHOWWINDOW
                )
                time.sleep(0.1)
            except:
                pass
            
            # Method 4: Bring window to top
            win32gui.BringWindowToTop(hwnd)
            time.sleep(0.1)
            
            # Method 5: Set active window first
            try:
                win32gui.SetActiveWindow(hwnd)
                time.sleep(0.1)
            except:
                pass
            
            # Method 6: Set foreground window (more likely to work after AttachThreadInput)
            win32gui.SetForegroundWindow(hwnd)
            time.sleep(0.1)
            
            # Method 7: Force window to top using SetWindowPos again
            try:
                win32gui.SetWindowPos(
                    hwnd,
                    win32con.HWND_TOP,
                    0, 0, 0, 0,
                    win32con.SWP_NOMOVE | win32con.SWP_NOSIZE | win32con.SWP_SHOWWINDOW
                )
                time.sleep(0.1)
            except:
                pass
            
            # Method 8: Try SetForegroundWindow again
            win32gui.SetForegroundWindow(hwnd)
            time.sleep(0.2)
            
        finally:
            # Detach from the thread
            if attached and current_thread_id:
                try:
                    win32process.AttachThreadInput(current_thread_id, target_thread_id, False)
                except:
                    pass
        
        # Verify the window is actually in foreground
        current_hwnd = win32gui.GetForegroundWindow()
        if current_hwnd == hwnd:
            return True
        else:
            # Last resort: Try clicking on the window
            try:
                rect = win32gui.GetWindowRect(hwnd)
                center_x = (rect[0] + rect[2]) // 2
                center_y = (rect[1] + rect[3]) // 2
                # Use pyautogui to click on the window center
                pyautogui.click(center_x, center_y)
                time.sleep(0.3)
                current_hwnd = win32gui.GetForegroundWindow()
                return current_hwnd == hwnd
            except:
                return False
            
    except Exception as e:
        print(f"Error activating window: {e}")
        return False


def get_window_rect(hwnd: int) -> Optional[Tuple[int, int, int, int]]:
    """
    Get the rectangle coordinates of a window.
    
    Args:
        hwnd: Window handle
        
    Returns:
        Tuple of (left, top, right, bottom) or None if failed
    """
    try:
        rect = win32gui.GetWindowRect(hwnd)
        return rect
    except Exception as e:
        print(f"Error getting window rect: {e}")
        return None


def trim_image_margins(image: Image.Image, threshold: int = 10) -> Image.Image:
    """
    Trim black and white margins from an image.
    
    Args:
        image: PIL Image object
        threshold: Threshold for black/white detection (default: 10)
    
    Returns:
        Trimmed PIL Image object
    """
    try:
        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        width, height = image.size
        pixels = image.load()
        
        def is_black_or_white_pixel(pixel: Tuple[int, int, int]) -> bool:
            """Check if a pixel is black or white (or nearly black/white)."""
            r, g, b = pixel[:3]
            is_black = r <= threshold and g <= threshold and b <= threshold
            is_white = r >= (255 - threshold) and g >= (255 - threshold) and b >= (255 - threshold)
            return is_black or is_white
        
        # Find top boundary
        top = 0
        for y in range(height):
            for x in range(width):
                if not is_black_or_white_pixel(pixels[x, y]):
                    top = y
                    break
            else:
                continue
            break
        
        # Find bottom boundary
        bottom = height - 1
        for y in range(height - 1, -1, -1):
            for x in range(width):
                if not is_black_or_white_pixel(pixels[x, y]):
                    bottom = y
                    break
            else:
                continue
            break
        
        # Find left boundary
        left = 0
        for x in range(width):
            for y in range(height):
                if not is_black_or_white_pixel(pixels[x, y]):
                    left = x
                    break
            else:
                continue
            break
        
        # Find right boundary
        right = width - 1
        for x in range(width - 1, -1, -1):
            for y in range(height):
                if not is_black_or_white_pixel(pixels[x, y]):
                    right = x
                    break
            else:
                continue
            break
        
        # If bounds are invalid, return original image
        if left >= right or top >= bottom:
            return image
        
        # Crop the image
        trimmed = image.crop((left, top, right + 1, bottom + 1))
        return trimmed
        
    except Exception as e:
        print(f"Error trimming image: {e}")
        return image  # Return original if trimming fails


def take_screenshot(window_rect: Tuple[int, int, int, int], output_path: str) -> Tuple[bool, Optional[Image.Image]]:
    """
    Take a screenshot of the specified window region and trim margins.
    
    Args:
        window_rect: Tuple of (left, top, right, bottom)
        output_path: Path to save the screenshot
        
    Returns:
        Tuple of (success: bool, image: PIL Image or None)
    """
    try:
        from screenshot_utils import take_screenshot_with_trim
        
        # Use screenshot_utils for taking screenshot with trim
        return take_screenshot_with_trim(window_rect, output_path, threshold=10)
    except ImportError:
        # Fallback to local implementation if screenshot_utils is not available
        try:
            left, top, right, bottom = window_rect
            width = right - left
            height = bottom - top
            
            # Take screenshot of the window region
            screenshot = pyautogui.screenshot(region=(left, top, width, height))
            
            # Trim black and white margins (自動的にトリミング)
            trimmed_screenshot = trim_image_margins(screenshot, threshold=10)
            
            # Save trimmed screenshot
            trimmed_screenshot.save(output_path)
            return (True, trimmed_screenshot)
        except Exception as e:
            print(f"Error taking screenshot: {e}")
            return (False, None)
    except Exception as e:
        print(f"Error taking screenshot: {e}")
        return (False, None)


def go_to_first_page() -> bool:
    """
    Navigate to the first page of the book.
    Uses Ctrl+Home or Home key to go to the beginning.
    
    Returns:
        True if successful, False otherwise
    """
    try:
        # Try Ctrl+Home first (common shortcut to go to beginning)
        pyautogui.hotkey('ctrl', 'home')
        time.sleep(1.0)  # Wait for navigation
        
        # Also try Home key as fallback
        pyautogui.press('home')
        time.sleep(0.5)
        
        return True
    except Exception as e:
        print(f"Error going to first page: {e}")
        return False


def scroll_page(scroll_type: str = 'pagedown', wait_time: float = 1.0, hwnd: Optional[int] = None) -> bool:
    """
    Scroll the page down.
    
    Args:
        scroll_type: 'pagedown' or 'scroll'
        wait_time: Time to wait after scrolling (seconds)
        hwnd: Window handle to check if scroll was successful (optional)
        
    Returns:
        True if scroll was successful (window position changed or scroll executed), False otherwise
    """
    try:
        # Get window position before scroll
        old_pos = None
        if hwnd:
            try:
                old_rect = win32gui.GetWindowRect(hwnd)
                old_pos = (old_rect[0], old_rect[1])
            except:
                pass
        
        if scroll_type == 'pagedown':
            pyautogui.press('pagedown')
        elif scroll_type == 'scroll':
            pyautogui.scroll(-3)  # Scroll down
        
        time.sleep(wait_time)  # Wait for page to load
        
        # Check if window position changed (indicates scroll might have worked)
        if hwnd and old_pos:
            try:
                new_rect = win32gui.GetWindowRect(hwnd)
                new_pos = (new_rect[0], new_rect[1])
                # Position change doesn't always indicate scroll success, so we return True anyway
                # The image comparison will be the main check
            except:
                pass
        
        return True
    except Exception as e:
        print(f"Error scrolling page: {e}")
        return False


def wait_for_page_load(wait_time: float = 0.5) -> None:
    """
    Wait for the page to load after scrolling.
    
    Args:
        wait_time: Time to wait (seconds)
    """
    time.sleep(wait_time)


def compare_images(img1: Image.Image, img2: Image.Image, threshold: float = 0.99) -> bool:
    """
    Compare two images to see if they are the same.
    Uses perceptual hash for fast comparison.
    
    Args:
        img1: First PIL Image
        img2: Second PIL Image
        threshold: Similarity threshold (0.0 to 1.0, default: 0.99)
        
    Returns:
        True if images are the same (above threshold), False otherwise
    """
    try:
        # Resize images to smaller size for faster comparison
        size = (64, 64)
        img1_resized = img1.resize(size, Image.Resampling.LANCZOS)
        img2_resized = img2.resize(size, Image.Resampling.LANCZOS)
        
        # Convert to grayscale
        img1_gray = img1_resized.convert('L')
        img2_gray = img2_resized.convert('L')
        
        # Calculate hash
        hash1 = hashlib.md5(img1_gray.tobytes()).hexdigest()
        hash2 = hashlib.md5(img2_gray.tobytes()).hexdigest()
        
        # If hashes are identical, images are the same
        if hash1 == hash2:
            return True
        
        # Calculate pixel difference for more accurate comparison
        pixels1 = list(img1_gray.getdata())
        pixels2 = list(img2_gray.getdata())
        
        if len(pixels1) != len(pixels2):
            return False
        
        # Calculate similarity
        total_pixels = len(pixels1)
        same_pixels = sum(1 for p1, p2 in zip(pixels1, pixels2) if abs(p1 - p2) < 5)
        similarity = same_pixels / total_pixels
        
        return similarity >= threshold
    except Exception as e:
        print(f"Error comparing images: {e}")
        return False


def save_image(image: Image.Image, page_num: int, output_dir: Path) -> Optional[str]:
    """
    Save an image to disk.
    
    Args:
        image: PIL Image object
        page_num: Page number
        output_dir: Output directory path
        
    Returns:
        Path to saved image or None if failed
    """
    try:
        output_path = output_dir / f"page_{page_num:04d}.png"
        image.save(output_path)
        return str(output_path)
    except Exception as e:
        print(f"Error saving image: {e}")
        return None


def combine_to_pdf(image_paths: List[str], output_pdf: str) -> bool:
    """
    Combine multiple images into a single PDF.
    
    Args:
        image_paths: List of image file paths
        output_pdf: Output PDF file path
        
    Returns:
        True if successful, False otherwise
    """
    if not image_paths:
        print("Error: No images to combine")
        return False
    
    try:
        images = []
        for img_path in image_paths:
            if os.path.exists(img_path):
                img = Image.open(img_path)
                # Convert to RGB if necessary (PDF requires RGB)
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                images.append(img)
        
        if not images:
            print("Error: No valid images found")
            return False
        
        # Save first image and append others
        images[0].save(
            output_pdf,
            save_all=True,
            append_images=images[1:],
            format='PDF'
        )
        return True
    except Exception as e:
        print(f"Error combining images to PDF: {e}")
        return False


def print_progress(current: int, total: int, message: str = "") -> None:
    """
    Print progress information.
    
    Args:
        current: Current page number
        total: Total number of pages
        message: Additional message to display
    """
    if total > 0:
        percentage = int((current / total) * 100)
        bar_length = 30
        filled = int(bar_length * current / total)
        bar = '=' * filled + '>' + ' ' * (bar_length - filled - 1)
        print(f"\r[{bar}] {percentage}% - Page {current}/{total} {message}", end='', flush=True)
    else:
        print(f"\rPage {current} {message}", end='', flush=True)


def main():
    parser = argparse.ArgumentParser(
        description='Automatically capture screenshots of Kindle App pages and combine into PDF'
    )
    parser.add_argument(
        '-n', '--pages',
        type=int,
        default=None,
        help='Number of pages to capture (if not specified, will auto-capture from start to end)'
    )
    parser.add_argument(
        '-o', '--output',
        type=str,
        default='kindle_output',
        help='Output directory name (default: kindle_output)'
    )
    parser.add_argument(
        '--pdf-name',
        type=str,
        default='kindle_book.pdf',
        help='Output PDF filename (default: kindle_book.pdf)'
    )
    parser.add_argument(
        '--scroll-type',
        type=str,
        choices=['pagedown', 'scroll'],
        default='pagedown',
        help='Scroll method: pagedown or scroll (default: pagedown)'
    )
    parser.add_argument(
        '--wait-time',
        type=float,
        default=1.0,
        help='Wait time after scrolling in seconds (default: 1.0)'
    )
    parser.add_argument(
        '--skip-images',
        action='store_true',
        help='Skip saving individual images, only create PDF'
    )
    parser.add_argument(
        '--auto-end',
        action='store_true',
        help='Automatically detect end of book (stops when same page appears 3 times in a row or scroll fails). Default when -n is not specified.'
    )
    parser.add_argument(
        '--max-pages',
        type=int,
        default=10000,
        help='Maximum number of pages when using --auto-end (default: 10000)'
    )
    parser.add_argument(
        '--from-start',
        action='store_true',
        help='Go to the first page before starting capture (works with --auto-end or -n). Default when -n is not specified.'
    )
    parser.add_argument(
        '--select-region',
        action='store_true',
        help='Select screen region with mouse drag at program start'
    )
    
    args = parser.parse_args()
    
    # Set default behavior: if -n is not specified, enable --from-start and --auto-end
    if args.pages is None:
        # Default: auto-capture from start to end
        args.from_start = True
        args.auto_end = True
    else:
        # If -n is specified, keep auto-end and from-start as user specified (False by default if not set)
        # User can still explicitly set --from-start or --auto-end with -n if they want
        pass
    
    # Create output directory
    output_dir = Path(args.output)
    output_dir.mkdir(exist_ok=True)
    
    print("=" * 60)
    print("Kindle Screenshot Tool")
    print("=" * 60)
    print(f"Output directory: {output_dir.absolute()}")
    if args.pages is not None:
        print(f"Pages to capture: {args.pages}")
    else:
        print("Pages to capture: Auto (from start to end)")
    print(f"Scroll type: {args.scroll_type}")
    print(f"Wait time: {args.wait_time}s")
    
    # Select region with mouse if requested
    if args.select_region:
        print("\nPlease select the screen region by dragging the mouse...")
        print("(Drag to select, ESC to cancel)")
        try:
            from screenshot_utils import select_region_with_mouse
            selected_region = select_region_with_mouse()
            if selected_region is None:
                print("Region selection cancelled.")
                return 1
            window_rect = selected_region
            print(f"Selected region: {window_rect}")
        except ImportError:
            print("Warning: screenshot_utils not available. Searching for Kindle windows instead...")
            # Fallback to window selection
            print("\nSearching for Kindle windows...")
            window_info = select_kindle_window()
            if not window_info:
                print("\nError: Could not find or select a Kindle window")
                return 1
            hwnd, title = window_info
            print(f"Selected window: {title}")
            window_rect = get_window_rect(hwnd)
            if not window_rect:
                print("\nError: Could not get window dimensions")
                return 1
        except Exception as e:
            print(f"Error selecting region: {e}")
            print("Searching for Kindle windows instead...")
            # Fallback to window selection
            print("\nSearching for Kindle windows...")
            window_info = select_kindle_window()
            if not window_info:
                print("\nError: Could not find or select a Kindle window")
                return 1
            hwnd, title = window_info
            print(f"Selected window: {title}")
            window_rect = get_window_rect(hwnd)
            if not window_rect:
                print("\nError: Could not get window dimensions")
                return 1
    else:
        # Find and select Kindle window (default behavior)
        print("\nSearching for Kindle windows...")
        window_info = select_kindle_window()
        
        if not window_info:
            print("\nError: Could not find or select a Kindle window")
            return 1
        
        hwnd, title = window_info
        print(f"Selected window: {title}")
        
        # Activate the selected window
        print("Activating window...")
        if activate_window(hwnd):
            print("Window activated successfully")
        else:
            print("Warning: Could not fully activate window. Continuing anyway...")
        
        # Verify window is active
        current_hwnd = win32gui.GetForegroundWindow()
        if current_hwnd != hwnd:
            print("Warning: Selected window is not in foreground. Please click on it manually.")
            response = input("Continue anyway? (y/n): ")
            if response.lower() != 'y':
                return 1
        
        # Get window rectangle
        window_rect = get_window_rect(hwnd)
        if not window_rect:
            print("\nError: Could not get window dimensions")
            return 1
        
        print("\nStarting in 3 seconds...")
        time.sleep(3)
    
    print(f"Capture region: {window_rect}")
    
    # Go to first page if requested
    if args.from_start:
        print("\nNavigating to first page...")
        if go_to_first_page():
            print("Moved to first page")
            time.sleep(1.0)  # Wait a bit more for page to fully load
        else:
            print("Warning: Could not navigate to first page. Continuing from current position...")
    
    # Determine total pages
    if args.auto_end:
        total_pages = args.max_pages
        if args.from_start:
            print(f"\nAuto-end mode (from start): Will capture from first page until end of book (max {args.max_pages} pages)")
        else:
            print(f"\nAuto-end mode: Will capture until end of book (max {args.max_pages} pages)")
    else:
        total_pages = args.pages
        if args.from_start:
            print(f"\nFixed page mode (from start): Will capture {args.pages} pages from the beginning")
        else:
            print(f"\nFixed page mode: Will capture {args.pages} pages")
    
    print("\nStarting capture...\n")
    
    image_paths = []
    failed_pages = []
    previous_image = None
    same_page_count = 0
    max_same_page_count = 3
    
    try:
        page_num = 1
        while True:
            # Check max pages limit
            if page_num > total_pages:
                print(f"\n\nReached maximum page limit ({total_pages})")
                break
            
            # Print progress
            if args.auto_end:
                print_progress(page_num, 0, f"- Taking screenshot... (same page: {same_page_count}/{max_same_page_count})")
            else:
                print_progress(page_num, total_pages, "- Taking screenshot...")
            
            # Take screenshot
            if not args.skip_images:
                img_path = output_dir / f"page_{page_num:04d}.png"
            else:
                # Use temporary path
                img_path = output_dir / f"temp_page_{page_num:04d}.png"
            
            success, current_image = take_screenshot(window_rect, str(img_path))
            
            if not success or current_image is None:
                failed_pages.append(page_num)
                print_progress(page_num, total_pages if not args.auto_end else 0, "- FAILED")
                page_num += 1
                continue
            
            # Check if this is the same as previous page (for auto-end mode)
            if args.auto_end and previous_image is not None:
                if compare_images(previous_image, current_image):
                    same_page_count += 1
                    if args.auto_end:
                        print_progress(page_num, 0, f"- Same page detected ({same_page_count}/{max_same_page_count})")
                    
                    if same_page_count >= max_same_page_count:
                        print(f"\n\nDetected end of book: Same page appeared {max_same_page_count} times in a row")
                        # Remove the duplicate pages from the list
                        for _ in range(same_page_count):
                            if image_paths:
                                removed_path = image_paths.pop()
                                try:
                                    if args.skip_images:
                                        os.remove(removed_path)
                                except:
                                    pass
                        break
                else:
                    same_page_count = 0
            
            # Save the image
            image_paths.append(str(img_path))
            previous_image = current_image
            
            if args.auto_end:
                print_progress(page_num, 0, "- Screenshot saved")
            else:
                print_progress(page_num, total_pages, "- Screenshot saved")
            
            # Check if we should continue
            if not args.auto_end and page_num >= args.pages:
                break
            
            # Scroll to next page
            wait_for_page_load(0.2)
            scroll_success = scroll_page(args.scroll_type, args.wait_time, hwnd)
            
            # Check if scroll failed (for auto-end mode)
            if args.auto_end and not scroll_success:
                print(f"\n\nDetected end of book: Scroll failed (cannot scroll further)")
                break
            
            page_num += 1
        
        print("\n\n" + "=" * 60)
        if args.auto_end:
            print(f"Capture completed! Total pages captured: {len(image_paths)}")
        else:
            print("Capture completed!")
        print("=" * 60)
        
        if failed_pages:
            print(f"Warning: Failed to capture {len(failed_pages)} page(s): {failed_pages}")
        
        if not image_paths:
            print("Error: No images were captured")
            return 1
        
        # Combine images to PDF
        print(f"\nCombining {len(image_paths)} images into PDF...")
        pdf_path = output_dir / args.pdf_name
        
        if combine_to_pdf(image_paths, str(pdf_path)):
            print(f"PDF created successfully: {pdf_path.absolute()}")
            
            # Clean up temporary images if requested
            if args.skip_images:
                print("Cleaning up temporary images...")
                for img_path in image_paths:
                    try:
                        os.remove(img_path)
                    except Exception as e:
                        print(f"Warning: Could not delete {img_path}: {e}")
        else:
            print("Error: Failed to create PDF")
            return 1
        
        print("\nDone!")
        return 0
        
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        if image_paths:
            print(f"\nSaving {len(image_paths)} captured pages to PDF...")
            pdf_path = output_dir / args.pdf_name
            if combine_to_pdf(image_paths, str(pdf_path)):
                print(f"Partial PDF created: {pdf_path.absolute()}")
        return 1
    except Exception as e:
        print(f"\n\nUnexpected error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())

