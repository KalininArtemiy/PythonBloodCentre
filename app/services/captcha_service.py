import logging
from playwright.async_api import Page 
from app.config import settings

logger = logging.getLogger('donor_bot')


async def wait_modal(page: Page, timeout_ms: int = 20000) -> bool:
    try:
        await page.wait_for_selector(settings.MODAL_SELECTOR, state = "visible", timeout = timeout_ms)
        logger.info("captcha: modal visible")
        return True
    except Exception as e:
        logger.error("captcha: modal not visible: %s", e)
        return False

async def click_checkbox(page: Page, timeout_ms: int = 20000) -> bool:
    frame = page.frame_locator(settings.CHECKBOX_IFRAME_SELECTOR)
    try:
        btn = frame.locator(settings.CHECKBOX_BUTTON_SELECTOR)
        await btn.wait_for(state='visible', timeout = timeout_ms)
        await btn.click()
        logger.info("captcha: checkbox clicked")
        return True
    except Exception as e:
        logger.error("captcha: checkbox click failed: %s", e)
        return False
    
    
async def get_challenge_image(page: Page, timeout_ms: int = 15000) -> bool:
    frame = page.frame_locator(settings.CHALLENGE_IFRAME_SELECTOR)
    try:
        img = frame.locator(settings.CHALLENGE_IMG_SELECTOR)
        await img.wait_for(state="visible", timeout=timeout_ms)
        await img.screenshot(path="captcha_image.png")
        logger.info("captcha: screenshot saved (captcha_image.png)")
        return True
    except Exception as e:
        logger.error("captcha: challenge image not found: %s", e)
        return False
    
async def handle_captcha(page: Page) -> bool:
    if not await wait_modal(page):
        return False
    if not await click_checkbox(page):
        return False
    return await get_challenge_image(page)