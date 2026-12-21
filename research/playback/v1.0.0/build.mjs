import { build } from "esbuild";
import { readFileSync as read, writeFileSync as write } from "node:fs";
const file = (p) => read(p, "utf8");
const {
  outputFiles: [{ text: code }],
} = await build({
  entryPoints: ["atlas.js"],
  bundle: true,
  minify: true,
  write: false,
  legalComments: "inline",
});
const files = Object.keys(JSON.parse(file("cases.json")).cases);
const data = Object.fromEntries(files.map((k) => [k, file(".cache/" + k)]));
const licenses = ["three", "lucide", "@fontsource-variable/inter"]
  .map((x) => x + "\n" + file("node_modules/" + x + "/LICENSE"))
  .join("\n");
const html = file("template.html")
  .replace("@style", () => file("style.css"))
  .replace(
    "@font",
    read(
      "node_modules/@fontsource-variable/inter/files/inter-latin-wght-normal.woff2",
    ).toString("base64"),
  )
  .replace("@data", () => JSON.stringify(data))
  .replace("@code", () => code.replace(/<\/script/gi, "<\\/script"))
  .replace("@licenses", () => licenses.replaceAll("<", "&lt;"));
write("../../../docs/viewer/index.html", html);
