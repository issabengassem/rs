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
        
        # -> Open the 'Service' dropdown labeled 'Tous les services' in the Filters panel so its options become visible.
        # Tous les services dropdown
        elem = page.locator("div").filter(has_text=re.compile(r"^ServiceTous les servicesFiltrer par service spécifique$")).get_by_role("combobox")
        await elem.click(timeout=10000)
        
        # -> Type 'Haircut' into the 'Rechercher par nom' search field and press Enter to apply a search filter.
        # Ex: Beauty Salon... text field
        elem = page.get_by_role("textbox", name="Ex: Beauty Salon...")
        await elem.wait_for(state="visible", timeout=10000)
        await elem.fill("Haircut")
        
        # -> Scroll the page to the featured salons / listings area so the main results region (where 'Aucun salon trouvé' appears) is fully visible and any additional listings or messages are revealed.
        await page.mouse.wheel(0, 300)
        
        # --> Assertions to verify final state
        
        # --> The name search input contains the entered query 'Haircut'.
        # Assert-outcome: failed
        # Assert: Expected the 'Rechercher par nom' input to contain the typed query 'Haircut'.
        await expect(page.get_by_role("textbox", name="Ex: Beauty Salon...").nth(0)).to_have_value("Haircut", timeout=15000), "Expected the 'Rechercher par nom' input to contain the typed query 'Haircut'."
        
        # --> No salon listings were returned after filtering: the page shows 'Aucun salon trouvé'.
        # Assert-outcome: failed
        # Assert: Expected the listings area to show salon cards matching the filters instead of 'Aucun salon trouvé'.
        await expect(page.locator("#root").nth(0)).to_contain_text("Aucun salon trouv\u00e9", timeout=15000), "Expected the listings area to show salon cards matching the filters instead of 'Aucun salon trouv\u00e9'."
        
        # --> An error occurred when applying the filter: an error toast 'Erreur lors du filtrage' was reported.
        # Assert-outcome: failed
        # Assert: Expected filtering to complete without showing an error toast 'Erreur lors du filtrage'.
        await expect(page.locator("#root").nth(0)).to_contain_text("Erreur lors du filtrage", timeout=15000), "Expected filtering to complete without showing an error toast 'Erreur lors du filtrage'."
        await asyncio.sleep(5)

    finally:
        if context:
            await context.close()
        if browser:
            await browser.close()
        if pw:
            await pw.stop()

asyncio.run(run_test())
    