import { chromium } from "playwright-core";
import assert from "node:assert/strict";
import { readFileSync, writeFileSync } from "node:fs";
import { createServer } from "node:http";
import { createHash } from "node:crypto";
const file = readFileSync("../../../docs/viewer/index.html");
const server = createServer((req, res) => {
  res.setHeader("Content-Type", "text/html");
  res.end(file);
});
await new Promise((ok) => server.listen(0, "127.0.0.1", ok));
const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM || "/usr/bin/chromium",
  args: ["--no-sandbox", "--enable-unsafe-swiftshader"],
});
const errors = [],
  log = {
    browser: browser.version(),
    sha256: createHash("sha256").update(file).digest("hex"),
    bytes: file.length,
  };
try {
  const page = await browser.newPage({
    viewport: { width: 1366, height: 768 },
  });
  page.on("pageerror", (e) => {
    console.log("ERROR", e);
    errors.push(String(e));
  });
  page.on("console", (m) => {
    if (m.type() === "error") {
      console.error(m.text());
      errors.push(m.text());
    }
  });
  page.setDefaultTimeout(12000);
  const start = performance.now();
  await page.goto("http://127.0.0.1:" + server.address().port);
  await page.waitForSelector("[data-ready]");
  log.ready_ms = Math.round(performance.now() - start);
  const text = async (id) => page.locator("#" + id).innerText();
  const button = async (id) => page.locator("#" + id).click();
  const shot = async (name) =>
    page.screenshot({ path: ".cache/" + name + ".png" });
  const choose = async (key) => {
    await page.selectOption("#cases", key);
    await page.waitForFunction((k) => document.body.dataset.case === k, key);
    assert(
      !/NaN|undefined|Infinity/.test(await page.locator("main").innerText()),
      key,
    );
  };
  const csv = async (name) => {
    const p = page.waitForEvent("download");
    await button("export");
    await (await p).saveAs(".cache/" + name + ".csv");
  };
  await shot("desktop");
  log.first_screenshot_ms = Math.round(performance.now() - start);
  assert.equal(await page.locator(".pane").count(), 3);
  assert.match(await text("subtitle"), /ref\/base\/96100/);
  assert.match(await text("time"), /28802/);
  assert.match(await text("records"), /-0.025945/);
  assert.match(await text("records"), /-0.198685/);
  await csv("ref");
  await button("next");
  assert.match(await text("time"), /29100/);
  assert.match(await text("stamp"), /Held/);
  await page.keyboard.press("ArrowLeft");
  assert.match(await text("time"), /28802/);
  log.gl = await page.evaluate(() => {
    const gl = document.getElementById("canvas").getContext("webgl2");
    return gl.getParameter(
      gl.getExtension("WEBGL_debug_renderer_info").UNMASKED_RENDERER_WEBGL,
    );
  });
  log.step_ms = await page.evaluate(async () => {
    const step = () => new Promise((ok) => requestAnimationFrame(ok));
    const times = [];
    for (let i = 0; i < 22; i++) {
      const a = await step();
      document.getElementById("next").click();
      times.push((await step()) - a);
    }
    return times.slice(2).map((v) => Math.round(v * 10) / 10);
  });
  await page.locator("#stage button").last().click();
  assert.match(await text("stamp"), /Reduced axial pull/);
  assert.match(await text("stamp"), /peak/);
  await shot("pull");
  await page.selectOption("#field", "broken");
  await page.keyboard.press("Tab");
  await button("prev");
  await button("play");
  await page.waitForTimeout(400);
  await page.evaluate(
    () =>
      document.querySelector("#play svg.lucide-pause") &&
      document.getElementById("play").click(),
  );
  await choose("guide94089");
  assert.match(await text("records"), /51300/);
  assert.match(await text("stamp"), /latch/);
  await csv("event");
  await button("prev");
  assert.match(await text("time"), /51300/);
  await choose("guide94000");
  assert.match(await text("foot1"), /No latch/);
  await csv("silent");
  await choose("guide94002");
  assert.equal(await page.locator("#stage button").count(), 0);
  assert.match(await text("records"), /47400.1/);
  await choose("idealprotect");
  assert.match(await text("subtitle"), /hypothetical/);
  assert.equal(await page.locator("#canvas").isVisible(), false);
  await shot("ideal");
  await choose("tie96100joint");
  await csv("tie");
  await shot("tie");
  await choose("spatial");
  assert.match(await text("time"), /5.800/);
  assert.match(await text("stamp"), /loss/);
  await csv("fe");
  await shot("fe");
  await button("prev");
  assert.match(await text("time"), /5.800/);
  await choose("ref96217");
  assert.match(await text("records"), /1.226456/);
  assert.match(await text("subtitle"), /Outcome-selected/);
  await choose("motor");
  await csv("motor");
  const keys = await page
    .locator("#cases option")
    .evaluateAll((options) => options.map((x) => x.value));
  for (const key of keys) {
    console.log("open", key);
    await choose(key);
  }
  log.cases = keys.length;
  await choose("ref96100");
  const b = await page.locator("#canvas").boundingBox();
  const x = b.x + b.width * 0.194,
    y = b.y + b.height * 0.63;
  await page.mouse.click(x, y);
  assert.notEqual(await page.inputValue("#site"), "8");
  await page.mouse.move(x, y);
  await page.mouse.down();
  await page.mouse.move(x + 60, y + 8, { steps: 3 });
  await page.mouse.up();
  await button("bone");
  await button("fibers");
  await button("reset");
  await page.setViewportSize({ width: 390, height: 844 });
  await page.waitForTimeout(250);
  assert(await page.evaluate(() => document.body.scrollWidth <= 390));
  await shot("mobile");
  assert.deepEqual(errors, []);
  console.log(log);
  writeFileSync("browser.json", JSON.stringify(log, null, 2) + "\n");
} finally {
  await browser.close();
  server.close();
}
