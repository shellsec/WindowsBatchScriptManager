"use strict";

const path = require("node:path");
const os = require("node:os");
const fs = require("node:fs/promises");
const { randomUUID } = require("node:crypto");

async function run(runtime, executable, target, profile) {
    if (target) {
        const stopped = await fs.stat(path.join(runtime, "stopped")).then(() => true, (error) => {
            if (error.code !== "ENOENT") throw error;
            return false;
        });
        if (stopped) throw new Error("WBSM browser automation is stopped.");
    }
    const { chromium } = require(path.join(runtime, "playwright", "package"));
    const options = {
        executablePath: executable,
        headless: true,
        timeout: 20000,
    };
    if (profile && (!target || !/^[a-z0-9][a-z0-9_-]{0,63}$/i.test(profile))) {
        throw new Error("Use a named WBSM profile with a target URL. Use up to 64 letters, digits, underscores or hyphens.");
    }
    const url = target ? new URL(target) : new URL("about:blank");
    if (target && (!["https:", "http:"].includes(url.protocol) || url.username || url.password)) {
        throw new Error("Provide an HTTP(S) URL without embedded credentials.");
    }
    if (profile) {
        const profilePath = path.join(os.homedir(), "WBSM-Browser-Profiles", "profile-" + profile.toLowerCase());
        const context = await chromium.launchPersistentContext(profilePath, options);
        try {
            await visit(context.pages()[0] ?? await context.newPage(), url, true);
        } finally {
            await context.close();
        }
        return;
    }
    const browser = await chromium.launch(options);
    try {
        await visit(await browser.newPage(), url, Boolean(target));
    } finally {
        await browser.close();
    }
}

async function visit(page, url, screenshot) {
    await page.goto(url.href, { timeout: screenshot ? 30000 : 5000 });
    if (screenshot) {
        const folder = path.join(os.homedir(), "WBSM-Screenshots");
        await fs.mkdir(folder, { recursive: true });
        const output = path.join(folder, "screenshot-" + randomUUID() + ".png");
        await page.screenshot({ path: output, timeout: 15000 });
        console.log(output);
    }
}

run(...process.argv.slice(2)).catch((error) => {
    console.error(error.message);
    process.exitCode = 1;
});
