import { createRequire } from "node:module";
import { readFileSync } from "node:fs";
const { chromium } = createRequire(
  new URL("../../playback/v1.0.0/package.json", import.meta.url),
)("playwright-core");
const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM || "/usr/bin/chromium",
  args: ["--no-sandbox"],
});
try {
  const page = await browser.newPage();
  await page.emulateMedia({ media: "print" });
  await page.setContent(readFileSync(process.argv[2], "utf8"), {
    waitUntil: "load",
    timeout: 60000,
  });
  console.log(
    await page.evaluate(async () => {
      await document.fonts.ready;
      if ([...document.images].some((i) => !i.naturalWidth))
        throw Error("Missing plate");
      return [...document.querySelectorAll("main")].map((m, i) => {
        const a = m.parentNode;
        let pt = 12.5;
        do {
          pt -= 0.1;
          m.style.fontSize = pt + "pt";
        } while (m.offsetHeight > a.clientHeight && pt > 8);
        if (
          m.offsetHeight > a.clientHeight ||
          m.scrollWidth > a.clientWidth + 1
        )
          throw Error("overflow p" + (i + 1));
        return [
          i + 1,
          pt.toFixed(1),
          Math.round((m.offsetHeight / a.clientHeight) * 100),
        ].join("/");
      });
    }),
  );
  await page.pdf({
    path: process.argv[3],
    printBackground: true,
    preferCSSPageSize: true,
    tagged: true,
    outline: true,
  });
} finally {
  await browser.close();
}
