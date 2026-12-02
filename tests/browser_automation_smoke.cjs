"use strict";

// Run under the actual SSH account with the deployed Node and Playwright.
const assert = require("node:assert/strict");
const fs = require("node:fs/promises");
const http = require("node:http");
const path = require("node:path");

async function run(runtime, executable, output) {
    const server = http.createServer((request, response) => {
        response.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
        response.end(`<!doctype html><label>Name <input id="name"></label>
            <button onclick="document.querySelector('output').textContent =
                document.querySelector('#name').value">Confirm</button><output></output>`);
    });
    const { chromium } = require(path.join(runtime, "playwright", "package"));
    await new Promise((resolve, reject) => {
        server.once("error", reject);
        server.listen(0, "127.0.0.1", resolve);
    });
    try {
        const browser = await chromium.launch({ executablePath: executable, headless: true, timeout: 20000 });
        try {
            const page = await browser.newPage();
            await page.goto(`http://127.0.0.1:${server.address().port}/`, { timeout: 10000 });
            await page.getByLabel("Name").fill("WBSM browser smoke test");
            await page.getByRole("button", { name: "Confirm" }).click();
            assert.equal(await page.locator("output").textContent(), "WBSM browser smoke test");
            await fs.mkdir(path.dirname(output), { recursive: true });
            await page.screenshot({ path: output, timeout: 10000 });
            const png = await fs.readFile(output);
            assert.equal(png.subarray(0, 8).toString("hex"), "89504e470d0a1a0a");
            console.log(output);
        } finally {
            await browser.close();
        }
    } finally {
        server.close();
    }
}

run(...process.argv.slice(2)).catch((error) => {
    console.error(error);
    process.exitCode = 1;
});
