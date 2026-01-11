"""Screenshot utility for capturing web page previews."""
import asyncio
from pathlib import Path
from typing import Optional
import logging

logger = logging.getLogger(__name__)


async def capture_screenshot(html_path: Path, output_path: Optional[Path] = None) -> Optional[Path]:
    """
    Capture a screenshot of an HTML file.
    
    Args:
        html_path: Path to the HTML file
        output_path: Where to save the screenshot (defaults to same dir as HTML)
    
    Returns:
        Path to the screenshot, or None if capture failed
    """
    try:
        from playwright.async_api import async_playwright
        
        if not html_path.exists():
            logger.error(f"HTML file not found: {html_path}")
            return None
        
        # Default output path
        if output_path is None:
            output_path = html_path.parent / f"{html_path.stem}_screenshot.png"
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page(viewport={'width': 1280, 'height': 800})
            
            # Load the HTML file
            file_url = f"file://{html_path.absolute()}"
            await page.goto(file_url, wait_until='networkidle')
            
            # Wait a bit for any animations
            await asyncio.sleep(0.5)
            
            # Take screenshot
            await page.screenshot(path=str(output_path), full_page=False)
            
            await browser.close()
            
            logger.info(f"Screenshot saved: {output_path}")
            return output_path
            
    except ImportError:
        logger.warning("Playwright not installed, skipping screenshot")
        return None
    except Exception as e:
        logger.error(f"Screenshot failed: {e}")
        return None


def find_html_files(project_path: Path) -> list:
    """Find HTML files in a project directory."""
    html_files = []
    
    for ext in ['*.html', '*.htm']:
        html_files.extend(project_path.glob(ext))
        html_files.extend(project_path.rglob(ext))
    
    # Prioritize index.html
    html_files.sort(key=lambda f: (0 if f.name.lower() == 'index.html' else 1, f.name))
    
    # Remove duplicates
    seen = set()
    unique = []
    for f in html_files:
        if f not in seen:
            seen.add(f)
            unique.append(f)
    
    return unique[:3]  # Return max 3 files


async def capture_project_screenshots(project_path: Path) -> list:
    """Capture screenshots for all HTML files in a project."""
    screenshots = []
    
    html_files = find_html_files(project_path)
    
    for html_file in html_files:
        screenshot = await capture_screenshot(html_file)
        if screenshot:
            screenshots.append(screenshot)
    
    return screenshots
