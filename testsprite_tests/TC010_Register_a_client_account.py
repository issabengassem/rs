import asyncio
import re
from playwright import async_api
from playwright.async_api import expect

async def run_test():
    pw = None
    browser = None
    context = None

    try:
        # Start a Playwright session in asynchronous mode
        pw = await async_api.async_playwright().start()

        # Launch a Chromium browser in headless mode with custom arguments
        browser = await pw.chromium.launch(
            headless=True,
            args=[
                "--window-size=1280,720",
                "--disable-dev-shm-usage",
                "--ipc=host",
                "--single-process"
            ],
        )

        # Create a new browser context (like an incognito window)
        context = await browser.new_context()
        # Wider default timeout to match the agent's DOM-stability budget;
        # auto-waiting Playwright APIs (expect, locator.wait_for) inherit this.
        context.set_default_timeout(15000)

        # Open a new page in the browser context
        page = await context.new_page()

        # Interact with the page elements to simulate user flow
        # -> navigate
        await page.goto("http://localhost:3000/")
        try:
            await page.wait_for_load_state("domcontentloaded", timeout=5000)
        except Exception:
            pass
        
        # -> Click the 'S'inscrire' link in the header to open the registration page.
        # S'inscrire link
        elem = page.get_by_role("link", name="S'inscrire")
        await elem.click(timeout=10000)
        
        # -> Fill the Prénom, Nom, Email, and Téléphone fields on the registration form.
        # Prénom text field
        elem = page.get_by_role("textbox", name="Prénom *")
        await elem.wait_for(state="visible", timeout=10000)
        await elem.fill("Test")
        
        # -> Fill the Prénom, Nom, Email, and Téléphone fields on the registration form.
        # Nom text field
        elem = page.get_by_role("textbox", name="Nom *", exact=True)
        await elem.wait_for(state="visible", timeout=10000)
        await elem.fill("Client")
        
        # -> Fill the Prénom, Nom, Email, and Téléphone fields on the registration form.
        # votre@email.com email field
        elem = page.get_by_role("textbox", name="Email *")
        await elem.wait_for(state="visible", timeout=10000)
        await elem.fill("testclient+20260910@example.com")
        
        # -> Fill the Prénom, Nom, Email, and Téléphone fields on the registration form.
        # +212 6 00 00 00 00 tel field
        elem = page.get_by_role("textbox", name="Téléphone *")
        await elem.wait_for(state="visible", timeout=10000)
        await elem.fill("+212600000001")
        
        # -> Fill the 'Mot de passe' and 'Confirmer le mot de passe' fields, check 'J'accepte les conditions d'utilisation', and click the 'S'inscrire' button to submit the registration form.
        # •••••••• password field
        elem = page.get_by_role("textbox", name="Mot de passe *", exact=True)
        await elem.wait_for(state="visible", timeout=10000)
        await elem.fill("Password123!")
        
        # -> Fill the 'Mot de passe' and 'Confirmer le mot de passe' fields, check 'J'accepte les conditions d'utilisation', and click the 'S'inscrire' button to submit the registration form.
        # •••••••• password field
        elem = page.get_by_role("textbox", name="Confirmer le mot de passe *")
        await elem.wait_for(state="visible", timeout=10000)
        await elem.fill("Password123!")
        
        # -> Fill the 'Mot de passe' and 'Confirmer le mot de passe' fields, check 'J'accepte les conditions d'utilisation', and click the 'S'inscrire' button to submit the registration form.
        # agreeToTerms checkbox
        elem = page.get_by_role("checkbox", name="J'accepte les conditions d'")
        await elem.click(timeout=10000)
        
        # -> Fill the 'Mot de passe' and 'Confirmer le mot de passe' fields, check 'J'accepte les conditions d'utilisation', and click the 'S'inscrire' button to submit the registration form.
        # S'inscrire button
        elem = page.get_by_role("button", name="S'inscrire", exact=True)
        await elem.click(timeout=10000)
        
        # --> Assertions to verify final state
        
        # --> Client account was not created — registration failed with a network error.
        # Assert-outcome: failed
        # Assert: Expected the registration submit button to be hidden after successful account creation.
        await expect(page.locator("xpath=/html/body/div[1]/div[1]/section/div/div[1]/form/div/button").nth(0)).not_to_be_visible(timeout=15000), "Expected the registration submit button to be hidden after successful account creation."
        await asyncio.sleep(5)

    finally:
        if context:
            await context.close()
        if browser:
            await browser.close()
        if pw:
            await pw.stop()

asyncio.run(run_test())
    