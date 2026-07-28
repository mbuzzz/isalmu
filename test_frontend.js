const { chromium } = require('playwright');

(async () => {
  console.log('Starting Playwright test...');
  let browser;
  try {
    browser = await chromium.launch({ headless: true });
    const context = await browser.newContext({ ignoreHTTPSErrors: true });
    const page = await context.newPage();
    
    // Set a timeout of 10 seconds per operation
    page.setDefaultTimeout(10000);
    
    console.log('Navigating to http://localhost:3000...');
    await page.goto('http://localhost:3000');
    
    // Wait for the page to render something
    await page.waitForLoadState('networkidle');
    
    // 1. Check branding
    const title = await page.title();
    console.log(`Page title: ${title}`);
    if (title.includes('isalmu.com')) {
      console.log('✅ Title branding is correct!');
    } else {
      console.log('⚠️ Title branding does not match expected "isalmu.com". Current:', title);
    }
    
    // 2. Try to find the sign-in / welcome text to confirm app loaded
    const textContent = await page.content();
    if (textContent.toLowerCase().includes('isalmu.com')) {
        console.log('✅ Found isalmu.com branding in the page body!');
    } else {
        console.log('⚠️ Could not find isalmu.com text in page body.');
    }
    
    // Give it a moment just in case
    await page.waitForTimeout(2000);
    
    // Take a screenshot
    await page.screenshot({ path: '/tmp/isalmu-login.png' });
    console.log('📸 Screenshot saved to /tmp/isalmu-login.png');
    
  } catch (err) {
    console.error('❌ Playwright test failed:', err);
  } finally {
    if (browser) {
      await browser.close();
    }
  }
})();
