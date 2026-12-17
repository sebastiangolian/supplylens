import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

const viewports = [
  { name: "small mobile", width: 320, height: 800 },
  { name: "mobile", width: 375, height: 812 },
  { name: "large mobile", width: 430, height: 932 },
  { name: "tablet", width: 768, height: 1024 },
  { name: "small desktop", width: 1024, height: 768 },
  { name: "desktop", width: 1440, height: 900 },
];

test("renders the product homepage with valid metadata and landmarks", async ({
  page,
}) => {
  await page.goto("./");

  await expect(page).toHaveTitle(
    "SupplyLens — Software Supply Chain Evidence Analyzer",
  );
  await expect(page.locator('meta[name="description"]')).toHaveAttribute(
    "content",
    /SupplyLens connects software artifacts/,
  );
  await expect(page.locator('meta[property="og:title"]')).toHaveAttribute(
    "content",
    /SupplyLens/,
  );
  await expect(page.locator('meta[property="og:description"]')).toHaveAttribute(
    "content",
    /artifact identity/,
  );
  await expect(page.locator('meta[name="twitter:card"]')).toHaveAttribute(
    "content",
    "summary",
  );
  await expect(page.locator('meta[name="theme-color"]')).toHaveAttribute(
    "content",
    "#176b52",
  );

  await expect(page.getByRole("banner")).toBeVisible();
  await expect(
    page.getByRole("navigation", { name: "Main navigation" }),
  ).toBeVisible();
  await expect(page.getByRole("main")).toBeVisible();
  await expect(page.getByRole("contentinfo")).toBeVisible();
  await expect(
    page.getByRole("heading", {
      level: 1,
      name: /Know what your software evidence actually proves/,
    }),
  ).toBeVisible();
  await expect(page.getByRole("heading", { level: 1 })).toHaveCount(1);

  const headingLevels = await page
    .locator("main h1, main h2, main h3, main h4")
    .evaluateAll((headings) =>
      headings.map((heading) => Number(heading.tagName.slice(1))),
    );
  for (let index = 1; index < headingLevels.length; index += 1) {
    expect(
      headingLevels[index],
      `heading level skipped at index ${index}`,
    ).toBeLessThanOrEqual(headingLevels[index - 1] + 1);
  }

  const favicon = page.locator('link[rel="icon"]');
  await expect(favicon).toHaveAttribute("href", /favicon\\.svg$/);
  const faviconHref = await favicon.getAttribute("href");
  const faviconResponse = await page.request.get(
    new URL(faviconHref!, page.url()).toString(),
  );
  expect(faviconResponse.ok()).toBeTruthy();
});

test("primary navigation reaches every section", async ({ page }) => {
  await page.goto("./");

  const destinations = [
    ["How it works", "how-it-works"],
    ["Capabilities", "capabilities"],
    ["Technology", "technology"],
    ["Security & privacy", "security-privacy"],
    ["Open playground", "playground"],
  ] as const;

  for (const [label, target] of destinations) {
    const link = page
      .getByRole("navigation", { name: "Main navigation" })
      .getByRole("link", { name: new RegExp(label) });
    await expect(link).toHaveAttribute("href", `#${target}`);
    await link.click();
    await expect(page).toHaveURL(new RegExp(`#${target}$`));
    await expect(page.locator(`#${target}`)).toBeAttached();
  }

  await page.getByRole("link", { name: /Back to top/ }).click();
  await expect(page).toHaveURL(/#hero-title$/);
  await expect(page.locator("#hero-title")).toBeVisible();
});

test("every local anchor resolves to a unique element", async ({ page }) => {
  await page.goto("./");

  const anchorAudit = await page
    .locator('a[href^="#"]')
    .evaluateAll((links) => {
      const ids = Array.from(
        document.querySelectorAll("[id]"),
        (element) => element.id,
      );
      const duplicates = ids.filter((id, index) => ids.indexOf(id) !== index);
      const linksWithoutTargets = links
        .map(
          (link) =>
            (link as HTMLAnchorElement).getAttribute("href")?.slice(1) ?? "",
        )
        .filter(
          (id) => !id || !document.getElementById(decodeURIComponent(id)),
        );
      return { duplicates, linksWithoutTargets };
    });

  expect(anchorAudit.duplicates).toEqual([]);
  expect(anchorAudit.linksWithoutTargets).toEqual([]);
});

test("mobile navigation opens and follows the selected section", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto("./");

  const menu = page.locator(".mobile-navigation");
  await expect(menu).toBeVisible();
  await menu.locator("summary").click();
  await expect(menu).toHaveAttribute("open", "");
  await menu.getByRole("link", { name: "Technology" }).click();
  await expect(page).toHaveURL(/#technology$/);
  await expect(page.locator("#technology")).toBeInViewport();
});

test("playground journey runs a local assessment", async ({ page }) => {
  await page.goto("./");

  await page.getByRole("link", { name: /Try the local playground/ }).click();
  await expect(page).toHaveURL(/#playground$/);
  await expect(
    page.getByRole("heading", { name: /Explore evidence, not assumptions/ }),
  ).toBeVisible();

  await page.getByRole("button", { name: "Run local assessment" }).click();
  await expect(
    page.getByRole("heading", { name: /Policy outcome:/ }),
  ).toBeVisible();
});

test("playground geometry is stable on desktop and mobile", async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto("./");

  const grid = page.locator(".playground-grid");
  const fields = page.locator(".playground-field");
  await expect(grid).toBeVisible();
  await expect(fields).toHaveCount(5);

  const desktopLayout = await grid.evaluate((element) => {
    const columns = getComputedStyle(element).gridTemplateColumns
      .split(" ")
      .filter(Boolean).length;
    const bounds = Array.from(element.children, (child) => {
      const rect = child.getBoundingClientRect();
      return {
        left: rect.left,
        right: rect.right,
        top: rect.top,
        bottom: rect.bottom,
      };
    });
    return { columns, bounds };
  });

  expect(desktopLayout.columns).toBe(2);
  expect(desktopLayout.bounds[0].top).toBeCloseTo(
    desktopLayout.bounds[1].top,
    0,
  );
  expect(desktopLayout.bounds[0].right).toBeLessThan(
    desktopLayout.bounds[1].left,
  );
  for (const bounds of desktopLayout.bounds) {
    expect(bounds.right - bounds.left).toBeGreaterThan(300);
    expect(bounds.bottom).toBeGreaterThan(bounds.top);
  }

  await page.getByRole("button", { name: "Run local assessment" }).click();
  const results = page.locator(".playground-results");
  await expect(results).toBeVisible();
  await expect(
    results.getByRole("heading", { name: /Policy outcome:/ }),
  ).toBeVisible();
  await expect(
    results.getByRole("button", { name: "Download JSON report" }),
  ).toBeVisible();

  const desktopResults = await results.boundingBox();
  const desktopGrid = await grid.boundingBox();
  expect(desktopResults).not.toBeNull();
  expect(desktopGrid).not.toBeNull();
  expect(desktopResults!.x).toBeGreaterThanOrEqual(desktopGrid!.x);
  expect(desktopResults!.x + desktopResults!.width).toBeLessThanOrEqual(
    desktopGrid!.x + desktopGrid!.width + 1,
  );
  expect(desktopResults!.y).toBeGreaterThan(
    desktopGrid!.y + desktopGrid!.height,
  );

  const reportDetails = results.locator("details");
  await reportDetails.locator("summary").click();
  const reportPayload = reportDetails.locator("pre");
  await expect(reportPayload).toBeVisible();
  const reportBounds = await reportPayload.boundingBox();
  expect(reportBounds).not.toBeNull();
  expect(reportBounds!.width).toBeLessThanOrEqual(desktopResults!.width - 40);

  await page.setViewportSize({ width: 375, height: 812 });
  const mobileLayout = await grid.evaluate((element) => {
    const columns = getComputedStyle(element).gridTemplateColumns
      .split(" ")
      .filter(Boolean).length;
    const bounds = Array.from(element.children, (child) => {
      const rect = child.getBoundingClientRect();
      return {
        left: rect.left,
        right: rect.right,
        top: rect.top,
        bottom: rect.bottom,
      };
    });
    return { columns, bounds };
  });

  expect(mobileLayout.columns).toBe(1);
  for (let index = 0; index < mobileLayout.bounds.length; index += 1) {
    const bounds = mobileLayout.bounds[index];
    expect(bounds.left).toBeGreaterThanOrEqual(0);
    expect(bounds.right).toBeLessThanOrEqual(375);
    expect(bounds.bottom).toBeGreaterThan(bounds.top);
    if (index > 0) {
      expect(bounds.top).toBeGreaterThanOrEqual(
        mobileLayout.bounds[index - 1].bottom,
      );
    }
  }

  const mobileResults = await results.boundingBox();
  expect(mobileResults).not.toBeNull();
  expect(mobileResults!.x).toBeGreaterThanOrEqual(0);
  expect(mobileResults!.x + mobileResults!.width).toBeLessThanOrEqual(375);
  await expect(
    results.getByRole("heading", { name: /Policy outcome:/ }),
  ).toBeVisible();
  await expect(reportPayload).toBeVisible();
});

test("desktop keyboard focus is visible", async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto("./");

  const assertKeyboardFocusVisible = async (
    locator: ReturnType<typeof page.locator>,
  ) => {
    await expect(locator).toBeFocused();
    const focus = await locator.evaluate((element) => {
      const style = getComputedStyle(element);
      const bounds = element.getBoundingClientRect();
      return {
        matchesFocusVisible: element.matches(":focus-visible"),
        outlineStyle: style.outlineStyle,
        outlineWidth: style.outlineWidth,
        outlineColor: style.outlineColor,
        top: bounds.top,
        bottom: bounds.bottom,
      };
    });

    expect(focus.matchesFocusVisible).toBe(true);
    expect(focus.outlineStyle).toBe("solid");
    expect(focus.outlineWidth).toBe("3px");
    expect(focus.outlineColor).toBe("rgb(166, 93, 22)");
    expect(focus.top).toBeGreaterThanOrEqual(0);
    expect(focus.bottom).toBeLessThanOrEqual(900);
  };

  await page.keyboard.press("Tab");
  await assertKeyboardFocusVisible(
    page.getByRole("link", { name: "Skip to content" }),
  );

  await page.keyboard.press("Tab");
  await assertKeyboardFocusVisible(
    page.getByRole("link", { name: /SupplyLens home/ }),
  );

  await page.keyboard.press("Tab");
  await assertKeyboardFocusVisible(
    page
      .getByRole("navigation", { name: "Main navigation" })
      .getByRole("link", { name: "How it works" }),
  );
});

test("mobile navigation keyboard focus is visible", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto("./");

  const assertKeyboardFocusVisible = async (
    locator: ReturnType<typeof page.locator>,
  ) => {
    await expect(locator).toBeFocused();
    const focus = await locator.evaluate((element) => {
      const style = getComputedStyle(element);
      const bounds = element.getBoundingClientRect();
      return {
        matchesFocusVisible: element.matches(":focus-visible"),
        outlineStyle: style.outlineStyle,
        outlineWidth: style.outlineWidth,
        outlineColor: style.outlineColor,
        top: bounds.top,
        bottom: bounds.bottom,
      };
    });

    expect(focus.matchesFocusVisible).toBe(true);
    expect(focus.outlineStyle).toBe("solid");
    expect(focus.outlineWidth).toBe("3px");
    expect(focus.outlineColor).toBe("rgb(166, 93, 22)");
    expect(focus.top).toBeGreaterThanOrEqual(0);
    expect(focus.bottom).toBeLessThanOrEqual(812);
  };

  await page.keyboard.press("Tab");
  await assertKeyboardFocusVisible(
    page.getByRole("link", { name: "Skip to content" }),
  );

  await page.keyboard.press("Tab");
  await assertKeyboardFocusVisible(
    page.getByRole("link", { name: /SupplyLens home/ }),
  );

  await page.keyboard.press("Tab");
  await assertKeyboardFocusVisible(page.locator(".mobile-navigation summary"));
});

test("interactive boundaries meet non-text contrast", async ({ page }) => {
  const contrastRatio = (first: string, second: string) => {
    const luminance = (color: string) => {
      const channels = color
        .match(/\\d+(?:\\.\\d+)?/g)
        ?.slice(0, 3)
        .map(Number);
      if (!channels || channels.length !== 3) {
        throw new Error(`Unexpected computed color: ${color}`);
      }
      const [red, green, blue] = channels.map((channel) => {
        const value = channel / 255;
        return value <= 0.04045
          ? value / 12.92
          : ((value + 0.055) / 1.055) ** 2.4;
      });
      return 0.2126 * red + 0.7152 * green + 0.0722 * blue;
    };

    const values = [luminance(first), luminance(second)].sort(
      (a, b) => b - a,
    );
    return (values[0] + 0.05) / (values[1] + 0.05);
  };

  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto("./");

  const artifactInput = page.locator(".playground-field input").first();
  await expect(artifactInput).toBeVisible();
  const inputBorder = await artifactInput.evaluate(
    (element) => getComputedStyle(element).borderTopColor,
  );
  const inputContrast = contrastRatio(inputBorder, "rgb(255, 255, 255)");
  expect(
    inputContrast,
    `Input border contrast was ${inputContrast.toFixed(2)}:1; expected at least 3:1`,
  ).toBeGreaterThanOrEqual(3);

  const desktopAction = page.locator(".topbar-links .nav-cta");
  const desktopBorder = await desktopAction.evaluate(
    (element) => getComputedStyle(element).borderTopColor,
  );
  const desktopActionContrast = contrastRatio(
    desktopBorder,
    "rgb(245, 247, 244)",
  );
  expect(
    desktopActionContrast,
    `Desktop action border contrast was ${desktopActionContrast.toFixed(2)}:1; expected at least 3:1`,
  ).toBeGreaterThanOrEqual(3);

  await page.setViewportSize({ width: 375, height: 812 });
  const mobileDisclosure = page.locator(".mobile-navigation summary");
  await expect(mobileDisclosure).toBeVisible();
  const mobileBorder = await mobileDisclosure.evaluate(
    (element) => getComputedStyle(element).borderTopColor,
  );
  const mobileDisclosureContrast = contrastRatio(
    mobileBorder,
    "rgb(245, 247, 244)",
  );
  expect(
    mobileDisclosureContrast,
    `Mobile disclosure border contrast was ${mobileDisclosureContrast.toFixed(2)}:1; expected at least 3:1`,
  ).toBeGreaterThanOrEqual(3);

  await page.keyboard.press("Tab");
  const skipLink = page.getByRole("link", { name: "Skip to content" });
  await expect(skipLink).toBeFocused();
  const focusOutline = await skipLink.evaluate(
    (element) => getComputedStyle(element).outlineColor,
  );
  const focusOutlineContrast = contrastRatio(
    focusOutline,
    "rgb(245, 247, 244)",
  );
  expect(
    focusOutlineContrast,
    `Keyboard focus outline contrast was ${focusOutlineContrast.toFixed(2)}:1; expected at least 3:1`,
  ).toBeGreaterThanOrEqual(3);
});

test("reduced motion disables smooth scrolling", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "no-preference" });
  await page.goto("./");

  const primaryLink = page.locator(".primary-link").first();
  await expect(primaryLink).toBeVisible();

  const standardMotion = await primaryLink.evaluate((element) => ({
    scrollBehavior: getComputedStyle(document.documentElement).scrollBehavior,
    transitionDuration: getComputedStyle(element).transitionDuration,
  }));
  expect(standardMotion.scrollBehavior).toBe("smooth");
  expect(
    Number.parseFloat(standardMotion.transitionDuration),
  ).toBeGreaterThan(0.1);

  await page.emulateMedia({ reducedMotion: "reduce" });
  const reducedMotion = await primaryLink.evaluate((element) => ({
    scrollBehavior: getComputedStyle(document.documentElement).scrollBehavior,
    transitionDuration: getComputedStyle(element).transitionDuration,
  }));

  expect(reducedMotion.scrollBehavior).toBe("auto");
  expect(
    Number.parseFloat(reducedMotion.transitionDuration),
  ).toBeLessThanOrEqual(0.00001);
});

for (const viewport of viewports) {
  test(`has no horizontal overflow and passes axe at ${viewport.name}`, async ({
    page,
  }) => {
    await page.setViewportSize({
      width: viewport.width,
      height: viewport.height,
    });
    await page.goto("./");

    const dimensions = await page.evaluate(() => {
      const viewportWidth = document.documentElement.clientWidth;
      const overflowingElements = Array.from(
        document.body.querySelectorAll("*"),
      )
        .map((element) => {
          const rect = element.getBoundingClientRect();
          return {
            element: element.tagName.toLowerCase(),
            id: element.id || undefined,
            className:
              typeof element.className === "string"
                ? element.className
                : undefined,
            left: Math.round(rect.left * 100) / 100,
            right: Math.round(rect.right * 100) / 100,
            width: Math.round(rect.width * 100) / 100,
          };
        })
        .filter(
          (element) =>
            element.left < 0 || element.right > viewportWidth,
        );

      return {
        documentWidth: document.documentElement.scrollWidth,
        viewportWidth,
        bodyWidth: document.body.scrollWidth,
        overflowingElements,
      };
    });
    const overflowDiagnostics = JSON.stringify(dimensions, null, 2);
    expect(
      dimensions.documentWidth,
      `Document exceeds viewport. Measurements: ${overflowDiagnostics}`,
    ).toBeLessThanOrEqual(dimensions.viewportWidth);
    expect(
      dimensions.bodyWidth,
      `Body exceeds viewport. Measurements: ${overflowDiagnostics}`,
    ).toBeLessThanOrEqual(dimensions.viewportWidth);

    const accessibility = await new AxeBuilder({ page })
      .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"])
      .analyze();
    expect(
      accessibility.violations,
      JSON.stringify(accessibility.violations, null, 2),
    ).toEqual([]);
  });
}
