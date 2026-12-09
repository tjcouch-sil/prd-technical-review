// Screenshot every screen of a bet pitch's design sketch, so a reviewer can see the Paratext 10
// mockup instead of guessing it from compiled bundles.
//
// Needs Playwright with Chromium; paranext-core's node_modules has both. Unpack the downloaded
// .zip first (extract_artifact.py --unzip), then:
//
//   NODE_PATH=<paranext-core>/node_modules node render_sketch.cjs <unpacked-site-dir> <out-dir>
//
// It serves the folder on a local port, opens the page's "Try it in Paratext 10" tab and saves one
// PNG per entry in its "Look at" list. Pages from other generators may not have those controls; it
// then saves a screenshot of each tab instead.
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json',
  '.svg': 'image/svg+xml', '.png': 'image/png', '.woff2': 'font/woff2', '.md': 'text/markdown' };

async function main() {
  const [siteDir, outDir] = process.argv.slice(2);
  if (!siteDir || !outDir) throw new Error('usage: render_sketch.cjs <unpacked-site-dir> <out-dir>');
  const root = path.resolve(siteDir);
  fs.mkdirSync(outDir, { recursive: true });

  const server = http.createServer((req, res) => {
    const file = path.join(root, decodeURIComponent(new URL(req.url, 'http://x').pathname));
    if (!file.startsWith(root) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) {
      res.writeHead(404).end();
      return;
    }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' });
    fs.createReadStream(file).pipe(res);
  });
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
  const base = `http://127.0.0.1:${server.address().port}`;

  const browser = await chromium.launch();
  try {
    const page = await browser.newPage({ viewport: { width: 1500, height: 1000 } });
    await page.goto(`${base}/index.html`);
    if (await page.$('#tab-try')) {
      await page.click('#tab-try');
      await page.waitForTimeout(5000); // the sketch iframe boots the real App Shell
      const views = await page.$$eval('#viewpick option', (os) => os.map((o) => [o.value, o.textContent]));
      for (const [value, label] of views) {
        await page.selectOption('#viewpick', value);
        await page.waitForTimeout(1500);
        const target = path.join(outDir, `${value}.png`);
        await (await page.$('#appframe')).screenshot({ path: target });
        console.log(`${label}: ${target}`);
      }
    } else {
      const tabs = await page.$$('[role="tab"]');
      for (let i = 0; i < Math.max(1, tabs.length); i += 1) {
        if (tabs[i]) await tabs[i].click();
        await page.waitForTimeout(2000);
        const target = path.join(outDir, `tab-${i}.png`);
        await page.screenshot({ path: target, fullPage: true });
        console.log(target);
      }
    }
  } finally {
    await browser.close();
    server.close();
  }
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
