const { test, expect } = require("@playwright/test");

const personas = [
  {
    session_id: "session_student_desktop",
    user_type: "student",
    age_bucket: "18-24",
    device: "desktop",
    clickAd: "ad_cloud_course"
  },
  {
    session_id: "session_gamer_desktop",
    user_type: "gamer",
    age_bucket: "18-24",
    device: "desktop",
    clickAd: "ad_gaming_laptop"
  },
  {
    session_id: "session_developer_desktop",
    user_type: "developer",
    age_bucket: "25-34",
    device: "desktop",
    clickAd: "ad_cloud_course"
  }
];

for (const persona of personas) {
  test(`simulate ad behavior for ${persona.session_id}`, async ({ page }) => {
    await page.addInitScript((profile) => {
      window.__USER_PROFILE__ = profile;
    }, {
      session_id: persona.session_id,
      user_type: persona.user_type,
      age_bucket: persona.age_bucket,
      device: persona.device
    });

    await page.goto("http://localhost:3000");

    await expect(page.getByText("Demo News Page")).toBeVisible();

    await page.locator(`[data-ad-id="${persona.clickAd}"]`).scrollIntoViewIfNeeded();

    await page.locator(`[data-click-ad="${persona.clickAd}"]`).click();

    await expect(page.locator("#click-result")).toHaveText(
      `Clicked fake ad: ${persona.clickAd}`
    );
  });
}