import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Locator, type Page } from "@playwright/test";

const viewports = [
  { width: 320, height: 800, name: "small mobile" },
  { width: 375, height: 812, name: "mobile" },
  { width: 430, height: 932, name: "large mobile" },
  { width: 768, height: 1024, name: "tablet" },
  { width: 1024, height: 768, name: "small desktop" },
  { width: 1440, height: 900, name: "desktop" },
];

type Rgba = [number, number, number, number];

function parseColor(value: string): Rgba | null {
  const match = value.match(/rgba?\(([^)]+)\)/);
  if (!match) return null;
  const parts = match[1]
    .split(/[\s,/]+/)
    .filter(Boolean)
    .map(Number);
  return [parts[0], parts[1], parts[2], parts[3] ?? 1];
}

/** Composites a list of colors (front-most first) over an opaque white canvas. */
function composite(colors: string[]): Rgba {
  let result: Rgba = [255, 255, 255, 1];
  for (const value of [...colors].reverse()) {
    const color = parseColor(value);
    if (!color || color[3] === 0) continue;
    const alpha = color[3];
    result = [
      color[0] * alpha + result[0] * (1 - alpha),
      color[1] * alpha + result[1] * (1 - alpha),
      color[2] * alpha + result[2] * (1 - alpha),
      1,
    ];
  }
  return result;
}

function relativeLuminance([red, green, blue]: Rgba): number {
  const channel = (value: number) => {
    const normalized = value / 255;
    return normalized <= 0.03928
      ? normalized / 12.92
      : ((normalized + 0.055) / 1.055) ** 2.4;
  };
  return 0.2126 * channel(red) + 0.7152 * channel(green) + 0.0722 * channel(blue);
}

/** WCAG contrast ratio between two opaque colors. */
function contrastRatio(first: Rgba, second: Rgba): number {
  const [lighter, darker] = [relativeLuminance(first), relativeLuminance(second)].sort(
    (a, b) => b - a,
  );
  return Math.round(((lighter + 0.05) / (darker + 0.05)) * 100) / 100;
}

// WCAG 2.2 SC 1.4.11 (non-text contrast) and 2.4.13 (focus appearance) use 3:1.
const NON_TEXT_CONTRAST = 3;

async function expectVisibleWithDiagnostics(
  page: Page,
  locator: Locator,
  description: string,
) {
  const pageState = await page.evaluate(() => ({
    url: window.location.href,
    title: document.title,
    readyState: document.readyState,
    bodyText: document.body?.innerText.slice(0, 500) ?? "",
    scripts: Array.from(document.scripts, (script) => script.src),
    stylesheets: Array.from(
      document.querySelectorAll<HTMLLinkElement>('link[rel="stylesheet"]'),
      (link) => link.href,
    ),
  }));
  await expect(
    locator,
    `${description}; browser page state: ${JSON.stringify(pageState)}`,
  ).toBeVisible();
}

test("all form controls have accessible names and navigation is keyboard reachable", async ({
  page,
}) => {
  await page.goto("./");
  await expectVisibleWithDiagnostics(
    page,
    page.getByRole("main"),
    "main landmark should render",
  );
  await page.keyboard.press("Tab");
  const skipLink = page.getByRole("link", { name: "Skip to content" });
  await expect(skipLink).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/#main-content$/);

  await expect(page.getByRole("combobox", { name: /Example scenario/ })).toBeVisible();
  await expect(page.getByRole("textbox", { name: /Artifact name/ })).toBeVisible();
  await expect(
    page.getByRole("textbox", { name: /Or UTF-8 artifact content/ }),
  ).toBeVisible();
  await expect(page.getByRole("textbox", { name: /SBOM document/ })).toBeVisible();
  await expect(
    page.getByRole("textbox", { name: /Provenance document/ }),
  ).toBeVisible();
  await expect(page.getByRole("textbox", { name: /Policy definition/ })).toBeVisible();
  await expect(page.getByLabel("Select local artifact file")).toBeAttached();
});

for (const viewport of viewports) {
  test(
    "has no horizontal overflow and passes axe at " + viewport.name,
    async ({ page }, testInfo) => {
      await page.setViewportSize({
        width: viewport.width,
        height: viewport.height,
      });
      await page.goto("./");
      await expectVisibleWithDiagnostics(
        page,
        page.getByRole("heading", { name: /Inspect an artifact/ }),
        `playground heading should render at ${viewport.width}px`,
      );

      const dimensions = await page.evaluate(() => ({
        documentWidth: document.documentElement.scrollWidth,
        viewportWidth: document.documentElement.clientWidth,
        bodyWidth: document.body.scrollWidth,
      }));
      expect(
        dimensions.documentWidth,
        `document must not overflow horizontally; measured dimensions: ${JSON.stringify(dimensions)}`,
      ).toBeLessThanOrEqual(dimensions.viewportWidth);
      expect(
        dimensions.bodyWidth,
        `body must not overflow horizontally; measured dimensions: ${JSON.stringify(dimensions)}`,
      ).toBeLessThanOrEqual(dimensions.viewportWidth);

      await page.getByRole("button", { name: "Load example" }).click();
      await expect(page.getByRole("status")).toContainText(
        "Assessment updated. Policy outcome:",
      );

      const accessibility = await new AxeBuilder({ page })
        .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"])
        .analyze();
      expect(
        accessibility.violations,
        JSON.stringify(accessibility.violations, null, 2),
      ).toEqual([]);

      await page.screenshot({
        path: testInfo.outputPath(
          `playground-${viewport.name.replaceAll(" ", "-")}.png`,
        ),
        fullPage: true,
      });
    },
  );
}

test("scenario and execution trace controls support keyboard activation", async ({
  page,
}) => {
  await page.goto("./");
  const scenario = page.getByRole("combobox", { name: "Example scenario" });
  await scenario.focus();
  await page.keyboard.press("ArrowDown");
  await page.keyboard.press("Enter");
  await expect(page.getByRole("status")).toContainText(
    "Assessment updated. Policy outcome:",
  );
  await expect(page.locator(".trace-step")).toHaveCount(12);

  const nextStage = page.getByRole("button", { name: "Next stage" });
  await nextStage.focus();
  await page.keyboard.press("Enter");
  await expect(page.locator(".trace-step").nth(1)).toHaveAttribute(
    "aria-current",
    "step",
  );

  const reset = page.getByRole("button", { name: "Reset inspection" });
  await reset.focus();
  await page.keyboard.press("Space");
  await expect(page.locator(".trace-step").first()).toHaveAttribute(
    "aria-current",
    "step",
  );
});

test("every keyboard-focusable playground control shows a visible, 3:1-contrast focus indicator", async ({
  page,
}) => {
  await page.goto("./");
  const playground = page.locator("#playground");
  await expectVisibleWithDiagnostics(
    page,
    playground.getByRole("heading", { name: /Inspect an artifact/ }),
    "playground heading should render",
  );
  await page.getByRole("button", { name: "Load example" }).click();
  await expect(page.locator(".trace-step").first()).toBeVisible();
  // Include the simulated-signature controls, which are collapsed by default.
  await page.getByText("Signature demonstration parameters").click();

  // Start keyboard navigation just before the playground and tab through it.
  await page.locator(".playground-entry .primary-link").focus();
  const visited: string[] = [];
  const missingIndicator: unknown[] = [];
  const lowContrastIndicator: unknown[] = [];
  for (let step = 0; step < 200; step += 1) {
    await page.keyboard.press("Tab");
    const focused = await page.evaluate(() => {
      const element = document.activeElement as HTMLElement | null;
      const container = document.getElementById("playground");
      if (!element || !container?.contains(element)) return null;
      const style = window.getComputedStyle(element);
      const rect = element.getBoundingClientRect();
      const label =
        element.getAttribute("aria-label") ??
        element.textContent?.trim().slice(0, 60) ??
        "";
      // Backgrounds behind the indicator, front-most first, down to the first
      // opaque one: an outline is drawn outside the control, over its ancestors.
      const backdrop: string[] = [];
      for (
        let ancestor = element.parentElement;
        ancestor;
        ancestor = ancestor.parentElement
      ) {
        const background = window.getComputedStyle(ancestor).backgroundColor;
        backdrop.push(background);
        if (/^rgb\(/.test(background)) break;
      }
      return {
        description: `${element.tagName.toLowerCase()} "${label}"`,
        outlineColor: style.outlineColor,
        backdrop,
        outlineStyle: style.outlineStyle,
        outlineWidth: Number.parseFloat(style.outlineWidth),
        boxShadow: style.boxShadow,
        width: rect.width,
        height: rect.height,
      };
    });
    if (!focused) {
      if (visited.length > 0) break;
      continue;
    }
    visited.push(focused.description);
    const hasOutline = focused.outlineStyle !== "none" && focused.outlineWidth >= 2;
    const hasShadow = focused.boxShadow !== "none";
    const isRendered = focused.width >= 4 && focused.height >= 4;
    if (!(hasOutline || hasShadow) || !isRendered) missingIndicator.push(focused);
    const indicator = parseColor(hasOutline ? focused.outlineColor : focused.boxShadow);
    const contrast = indicator
      ? contrastRatio(
          composite([`rgba(${indicator.join(", ")})`, ...focused.backdrop]),
          composite(focused.backdrop),
        )
      : 0;
    if (contrast < NON_TEXT_CONTRAST) {
      lowContrastIndicator.push({
        control: focused.description,
        indicator: hasOutline ? focused.outlineColor : focused.boxShadow,
        background: focused.backdrop,
        contrast,
      });
    }
  }

  expect(visited.length, `focused controls: ${visited.join(", ")}`).toBeGreaterThan(15);
  expect(missingIndicator, "controls without a visible focus indicator").toEqual([]);
  expect(
    lowContrastIndicator,
    "focus indicators below 3:1 against the adjacent background",
  ).toEqual([]);
});

test("text, file and selection controls have a 3:1 boundary against their background", async ({
  page,
}) => {
  await page.goto("./");
  await expectVisibleWithDiagnostics(
    page,
    page.getByRole("heading", { name: /Inspect an artifact/ }),
    "playground heading should render",
  );
  await page.getByText("Signature demonstration parameters").click();

  const controls = await page
    .locator(
      "#playground input:not([type=checkbox]):not(.sr-only), #playground select, #playground textarea",
    )
    .evaluateAll((elements) =>
      elements
        .filter((element) => element.getClientRects().length > 0)
        .map((element) => {
          const style = window.getComputedStyle(element);
          const backdrop: string[] = [];
          for (
            let ancestor = element.parentElement;
            ancestor;
            ancestor = ancestor.parentElement
          ) {
            const background = window.getComputedStyle(ancestor).backgroundColor;
            backdrop.push(background);
            if (/^rgb\(/.test(background)) break;
          }
          return {
            control:
              element.getAttribute("aria-label") ??
              element.closest("label")?.querySelector("span")?.textContent?.trim() ??
              element.tagName.toLowerCase(),
            borderWidth: Number.parseFloat(style.borderTopWidth),
            borderStyle: style.borderTopStyle,
            borderColor: style.borderTopColor,
            fill: style.backgroundColor,
            backdrop,
          };
        }),
    );

  expect(controls.length, JSON.stringify(controls)).toBeGreaterThanOrEqual(8);
  const weakBoundaries = controls
    .map((control) => {
      const surrounding = composite(control.backdrop);
      const fill = composite([control.fill, ...control.backdrop]);
      const border = composite([
        control.borderColor,
        control.fill,
        ...control.backdrop,
      ]);
      const hasBorder = control.borderStyle !== "none" && control.borderWidth >= 1;
      // Either the border or the control's own fill must separate it from
      // the surrounding surface.
      const contrast = Math.max(
        hasBorder ? contrastRatio(border, surrounding) : 0,
        contrastRatio(fill, surrounding),
      );
      return { ...control, contrast };
    })
    .filter((control) => control.contrast < NON_TEXT_CONTRAST);
  expect(weakBoundaries, "form controls whose boundary is below 3:1").toEqual([]);
});

test("reduced-motion preference removes transitions, animations and smooth scrolling", async ({
  page,
}) => {
  const motionStyles = () =>
    page.evaluate(() => {
      const seconds = (value: string) =>
        Math.max(
          ...value
            .split(",")
            .map((part) =>
              part.trim().endsWith("ms")
                ? Number.parseFloat(part) / 1000
                : Number.parseFloat(part),
            ),
        );
      const moving: string[] = [];
      for (const element of Array.from(document.querySelectorAll("*"))) {
        for (const pseudo of [null, "::before", "::after"]) {
          const style = window.getComputedStyle(element, pseudo);
          const transition = seconds(style.transitionDuration);
          const animation =
            style.animationName === "none" ? 0 : seconds(style.animationDuration);
          if (transition > 0.001 || animation > 0.001) {
            moving.push(
              `${element.tagName.toLowerCase()}.${String(element.className)}${pseudo ?? ""} transition=${style.transitionDuration} animation=${style.animationName} ${style.animationDuration}`,
            );
          }
        }
      }
      return {
        scrollBehavior: window.getComputedStyle(document.documentElement)
          .scrollBehavior,
        moving,
      };
    });

  // Without a preference the page uses motion, so the check below is meaningful.
  await page.emulateMedia({ reducedMotion: "no-preference" });
  await page.goto("./");
  await expect(
    page.getByRole("heading", { name: /Inspect an artifact/ }),
  ).toBeVisible();
  const withMotion = await motionStyles();
  expect(withMotion.scrollBehavior).toBe("smooth");
  expect(withMotion.moving.length).toBeGreaterThan(0);

  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.getByRole("button", { name: "Load example" }).click();
  await expect(
    page.getByRole("status").filter({ hasText: "Assessment" }),
  ).toContainText("Assessment updated. Policy outcome:");
  const reduced = await motionStyles();
  expect(reduced.scrollBehavior).toBe("auto");
  expect(reduced.moving, "elements that still animate with reduced motion").toEqual([]);
});
