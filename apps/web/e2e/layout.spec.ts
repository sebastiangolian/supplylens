import { expect, test, type Page } from "@playwright/test";

// Deterministic geometry checks for the playground workbench. They assert
// layout relationships (rows, columns, ordering, containment) rather than
// pixel baselines, so font rendering differences between machines do not
// affect them.

type Box = { x: number; y: number; width: number; height: number };

const viewports = [
  { width: 320, height: 800, name: "small mobile", columns: 1 },
  { width: 375, height: 812, name: "mobile", columns: 1 },
  { width: 430, height: 932, name: "large mobile", columns: 1 },
  { width: 768, height: 1024, name: "tablet", columns: 2 },
  { width: 1024, height: 768, name: "small desktop", columns: 3 },
  { width: 1440, height: 900, name: "desktop", columns: 3 },
] as const;

const PANELS = {
  input: ".configuration-panel",
  inspection: ".analysis-panel",
  decision: ".decision-panel",
  trace: ".execution-panel",
} as const;

// Sub-pixel tolerance for layout rounding.
const EPSILON = 1;

const right = (box: Box) => box.x + box.width;
const bottom = (box: Box) => box.y + box.height;

function expectContained(inner: Box, outer: Box, description: string) {
  const detail = `${description}: inner ${JSON.stringify(inner)} outer ${JSON.stringify(outer)}`;
  expect(inner.x, detail).toBeGreaterThanOrEqual(outer.x - EPSILON);
  expect(right(inner), detail).toBeLessThanOrEqual(right(outer) + EPSILON);
  expect(inner.y, detail).toBeGreaterThanOrEqual(outer.y - EPSILON);
  expect(bottom(inner), detail).toBeLessThanOrEqual(bottom(outer) + EPSILON);
}

function expectBelow(lower: Box, upper: Box, description: string) {
  expect(
    lower.y,
    `${description}: upper ${JSON.stringify(upper)} lower ${JSON.stringify(lower)}`,
  ).toBeGreaterThanOrEqual(bottom(upper) - EPSILON);
}

function expectSameRow(boxes: Box[], description: string) {
  for (const box of boxes) {
    expect(
      Math.abs(box.y - boxes[0].y),
      `${description}: ${JSON.stringify(boxes)}`,
    ).toBeLessThanOrEqual(EPSILON);
  }
}

function expectLeftToRight(boxes: Box[], description: string) {
  for (let index = 1; index < boxes.length; index += 1) {
    expect(
      boxes[index].x,
      `${description}: ${JSON.stringify(boxes)}`,
    ).toBeGreaterThanOrEqual(right(boxes[index - 1]) - EPSILON);
  }
}

function expectFullWidth(box: Box, grid: Box, description: string) {
  const detail = `${description}: box ${JSON.stringify(box)} grid ${JSON.stringify(grid)}`;
  expect(Math.abs(box.x - grid.x), detail).toBeLessThanOrEqual(EPSILON);
  expect(Math.abs(right(box) - right(grid)), detail).toBeLessThanOrEqual(EPSILON);
}

/** Bounding boxes in document coordinates, independent of the scroll position. */
async function documentBoxes(page: Page, selectors: Record<string, string>) {
  return page.evaluate((entries) => {
    const result: Record<string, Box> = {};
    for (const [key, selector] of Object.entries(entries)) {
      const element = document.querySelector(selector);
      if (!element) throw new Error(`Missing layout element ${selector}`);
      const rect = element.getBoundingClientRect();
      result[key] = {
        x: rect.x + window.scrollX,
        y: rect.y + window.scrollY,
        width: rect.width,
        height: rect.height,
      };
    }
    return result;
  }, selectors);
}

async function childBoxes(page: Page, container: string, selector: string) {
  return page
    .locator(container)
    .locator(selector)
    .evaluateAll((elements) =>
      elements
        .filter((element) => element.getClientRects().length > 0)
        .map((element) => {
          const rect = element.getBoundingClientRect();
          return {
            label: `${element.tagName.toLowerCase()}.${element.className}`,
            box: {
              x: rect.x + window.scrollX,
              y: rect.y + window.scrollY,
              width: rect.width,
              height: rect.height,
            },
          };
        }),
    );
}

async function loadExample(page: Page) {
  await page.goto("./");
  await expect(
    page.getByRole("heading", { name: /Inspect an artifact/ }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Load example" }).click();
  await expect(
    page.getByRole("status").filter({ hasText: "Assessment" }),
  ).toContainText("Assessment updated. Policy outcome:");
  await expect(page.locator(".workbench-grid")).toHaveAttribute("aria-busy", "false");
}

for (const viewport of viewports) {
  test(`workbench panels form ${viewport.columns} ordered column(s) at ${viewport.name}`, async ({
    page,
  }) => {
    await page.setViewportSize({ width: viewport.width, height: viewport.height });
    await loadExample(page);

    const tracks = await page
      .locator(".workbench-grid")
      .evaluate((grid) => getComputedStyle(grid).gridTemplateColumns.split(" ").length);
    expect(tracks).toBe(viewport.columns);

    const boxes = await documentBoxes(page, { grid: ".workbench-grid", ...PANELS });
    const { grid, input, inspection, decision, trace } = boxes;
    expect(right(grid)).toBeLessThanOrEqual(viewport.width + EPSILON);
    for (const panel of [input, inspection, decision, trace]) {
      expect(panel.width).toBeGreaterThan(0);
      expect(panel.height).toBeGreaterThan(0);
      expectContained(panel, grid, "panel stays inside the workbench grid");
    }

    if (viewport.columns === 3) {
      // Input, inspection and decision share the first row, in reading order;
      // the execution trace spans the full width below all three.
      expectSameRow([input, inspection, decision], "numbered panels share one row");
      expectLeftToRight([input, inspection, decision], "numbered panels are ordered");
      expect(right(decision)).toBeGreaterThan(right(grid) - EPSILON * 2);
      for (const panel of [input, inspection, decision]) {
        expectBelow(trace, panel, "execution trace sits below the numbered panels");
      }
      expectFullWidth(trace, grid, "execution trace spans the workbench");
    } else if (viewport.columns === 2) {
      expectSameRow([input, inspection], "input and inspection share the first row");
      expectLeftToRight([input, inspection], "input precedes inspection");
      expectBelow(decision, input, "decision follows input");
      expectBelow(decision, inspection, "decision follows inspection");
      expectFullWidth(decision, grid, "decision spans the workbench");
      expectBelow(trace, decision, "execution trace follows the decision");
      expectFullWidth(trace, grid, "execution trace spans the workbench");
    } else {
      const ordered = [input, inspection, decision, trace];
      for (const panel of ordered) {
        expectFullWidth(panel, grid, "single-column panel spans the workbench");
      }
      for (let index = 1; index < ordered.length; index += 1) {
        expectBelow(
          ordered[index],
          ordered[index - 1],
          "panels stack in reading order",
        );
      }
    }
  });

  test(`input grid and result panels keep their content contained at ${viewport.name}`, async ({
    page,
  }) => {
    await page.setViewportSize({ width: viewport.width, height: viewport.height });
    await loadExample(page);

    // Input grid: every field is stacked in source order and stays inside the panel.
    const panels = await documentBoxes(page, PANELS);
    const fields = await childBoxes(page, PANELS.input, ".playground-field");
    expect(fields.map((field) => field.label)).toHaveLength(6);
    for (const field of fields) {
      expectContained(field.box, panels.input, `input field ${field.label}`);
    }
    for (let index = 1; index < fields.length; index += 1) {
      expectBelow(
        fields[index].box,
        fields[index - 1].box,
        "input fields stack in order",
      );
    }
    const controls = await childBoxes(
      page,
      PANELS.input,
      ".playground-field select, .playground-field input:not([type=file]), .playground-field textarea",
    );
    for (const control of controls) {
      expectContained(control.box, panels.input, `input control ${control.label}`);
    }
    const actions = await childBoxes(page, PANELS.input, ".scenario-actions button");
    expect(actions).toHaveLength(4);
    for (const action of actions) {
      expectContained(action.box, panels.input, `scenario action ${action.label}`);
    }

    // Result content: digest, evidence, checks and rule rows with their status tags.
    const inspectionContent = await childBoxes(
      page,
      PANELS.inspection,
      ".digest-card, .evidence-result, .relationship-map, .check-row, .check-row .state-tag",
    );
    expect(inspectionContent.length).toBeGreaterThan(5);
    for (const item of inspectionContent) {
      expectContained(item.box, panels.inspection, `inspection result ${item.label}`);
    }
    const rules = await childBoxes(page, PANELS.decision, ".rule-row");
    expect(rules).toHaveLength(4);
    for (const rule of rules) {
      expectContained(rule.box, panels.decision, "policy rule row");
    }
    for (let index = 1; index < rules.length; index += 1) {
      expectBelow(
        rules[index].box,
        rules[index - 1].box,
        "policy rules stack in order",
      );
    }
    const ruleTags = await page.locator(".rule-row").evaluateAll((rows) =>
      rows.map((row) => {
        const rowRect = row.getBoundingClientRect();
        const tag = row.querySelector(".state-tag")!.getBoundingClientRect();
        return {
          contained:
            tag.left >= rowRect.left - 1 &&
            tag.right <= rowRect.right + 1 &&
            tag.top >= rowRect.top - 1 &&
            tag.bottom <= rowRect.bottom + 1,
        };
      }),
    );
    expect(ruleTags.every((tag) => tag.contained)).toBe(true);
    const decisionActions = await childBoxes(
      page,
      PANELS.decision,
      ".playground-actions button",
    );
    expect(decisionActions).toHaveLength(2);
    for (const action of decisionActions) {
      expectContained(action.box, panels.decision, `decision action ${action.label}`);
    }

    // Short labels in the relationship map must not be split mid-word.
    const labelLines = await page
      .locator(".relationship-map strong")
      .evaluateAll((labels) =>
        labels.map((label) => {
          const range = document.createRange();
          range.selectNodeContents(label);
          return { text: label.textContent, lines: range.getClientRects().length };
        }),
      );
    expect(labelLines.length).toBeGreaterThan(0);
    for (const label of labelLines) {
      expect(label.lines, `relationship label ${label.text}`).toBe(1);
    }

    // Execution trace: step list and inspector side by side on wide layouts,
    // stacked on narrow ones, both inside the trace panel.
    const trace = await documentBoxes(page, {
      steps: ".trace-steps",
      inspector: ".trace-inspector",
    });
    expectContained(trace.steps, panels.trace, "trace step list");
    expectContained(trace.inspector, panels.trace, "trace inspector");
    if (viewport.width > 760) {
      expectLeftToRight([trace.steps, trace.inspector], "trace inspector beside steps");
    } else {
      expectBelow(trace.inspector, trace.steps, "trace inspector below steps");
    }
  });

  test(`rejected input keeps the empty result state and error inside the playground at ${viewport.name}`, async ({
    page,
  }) => {
    await page.setViewportSize({ width: viewport.width, height: viewport.height });
    await loadExample(page);
    await page
      .getByRole("textbox", { name: "Policy definition" })
      .fill("{ invalid json");
    await expect(page.getByRole("alert")).toContainText(/invalid JSON syntax/i);
    await expect(page.locator(".workbench-grid")).toHaveAttribute("aria-busy", "false");

    const boxes = await documentBoxes(page, {
      playground: ".playground",
      grid: ".workbench-grid",
      empty: ".analysis-panel .empty-workspace",
      emptyPolicy: ".decision-panel .empty-state",
      emptyTrace: ".execution-panel .trace-empty",
      error: ".playground > .playground-error",
      ...PANELS,
    });
    expectContained(boxes.empty, boxes.inspection, "empty inspection state");
    expectContained(boxes.emptyPolicy, boxes.decision, "empty policy result state");
    expectContained(boxes.emptyTrace, boxes.trace, "empty trace state");
    expectContained(boxes.error, boxes.playground, "assessment error");
    expectBelow(boxes.error, boxes.grid, "assessment error follows the workbench");
    expect(right(boxes.error)).toBeLessThanOrEqual(viewport.width + EPSILON);
  });
}
