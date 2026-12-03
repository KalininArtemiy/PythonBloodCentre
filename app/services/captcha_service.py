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
        
        # скриншот
        await page.screenshot(path="after_checkbox_click.png", full_page=True)
        
        logger.info("captcha: checkbox clicked")
        return True
    except Exception as e:
        logger.error("captcha: checkbox click failed: %s", e)
        return False
    
    
async def get_challenge_image_src(page: Page, timeout_ms: int = 15000) -> str | None:
    frame = page.frame_locator(settings.CHECKBOX_IFRAME_SELECTOR)
    try:
        img = frame.locator(settings.CHALLENGE_IMG_SELECTOR)
        await img.wait_for(state = 'visible', timeout = timeout_ms)
        src = await img.get_attribute("src")
        logger.info("captcha: challange image src=%s", src)
        if src:
            resp = await page.request.get(src)
            if resp.ok:
                body = await resp.body()
                with open("captcha_image.jpeg", "wb") as f:
                    f.write(body)
                logger.info("captcha: image saved, %d bytes", len(body))
            else:
                logger.error("captcha: image download failed status=%d", resp.status)
        return src
    except Exception as e:
        logger.error('challenge image not found: %s', e)
        return None

async def handle_captcha(page: Page)->str|None:
    if not await wait_modal(page):
        return None
    if not await click_checkbox(page):
        return None
    src = await get_challenge_image_src(page)
    return src