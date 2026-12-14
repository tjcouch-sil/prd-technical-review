// Screenshot every screen of a bet pitch's design sketch, so a reviewer can see the Paratext 10
// mockup instead of guessing it from compiled bundles.
//
// Needs Playwright with Chromium; paranext-core's node_modules has both. Unpack the downloaded
// .zip first (extract_artifact.py --unzip), then:
//
//   NODE_PATH=<paranext-core>/node_modules node render_sketch.cjs <unpacked-site-dir> <out-dir> [--set <select-id>=<value> ...]
//
// It serves the folder on a local port, opens the page's "Try it in Paratext 10" tab, and saves one
// PNG per entry in its "Look at" list. Controls are found by what they do, not by id, because the
// page generator renames them between versions. It prints the other pickers it finds (role, layout
// mode, design options) with their values; rerun with --set to render the screens for another
// role or mode, e.g. --set rolePick=Administrator (use the values it prints). Pages without a "Look at" list get one screenshot
// per tab instead.
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json',
  '.svg': 'image/svg+xml', '.png': 'image/png', '.woff2': 'font/woff2', '.md': 'text/markdown' };

function parseArgs(argv) {
  const positional = [];
  const sets = [];
  for (let i = 0; i < argv.length; i += 1) {
    if (argv[i] === '--set') sets.push(argv[(i += 1)]);
    else positional.push(argv[i]);
  }
  return { siteDir: positional[0], outDir: positional[1], sets: sets.map((s) => s.split('=')) };
}

// The pickers above the sketch, each with its label text and options.
async function pickers(page) {
  return page.$$eval('select', (selects) => selects.map((s) => {
    const label = (s.id && document.querySelector(`label[for="${s.id}"]`)) || s.closest('label') || s.previousElementSibling;
    return {
      id: s.id,
      label: ((label && label.textContent) || s.getAttribute('aria-label') || '').trim(),
      options: [...s.options].map((o) => [o.value, o.textContent.trim()]),
    };
  }));
}

// Sketches often leave Hebrew and Greek to the system's serif or sans fonts. A machine without
// fonts for those scripts (common on Linux) then draws boxes, so append web fonts that cover them
// to the font stack of every element holding such text. Where the system has a font, it still wins.
const FALLBACK_FONTS_CSS =
  'https://fonts.googleapis.com/css2?family=Noto+Serif+Hebrew:wght@400;700&family=Noto+Serif:ital,wght@0,400;0,700;1,400&display=swap';
const FALLBACK_FAMILIES = '"Noto Serif Hebrew", "Noto Serif"';

async function addScriptFallbackFonts(page) {
  for (const frame of page.frames()) {
    try {
      await frame.evaluate(
        async ({ css, families }) => {
          if (!document.getElementById('render-sketch-fallback-fonts')) {
            const link = document.createElement('link');
            link.id = 'render-sketch-fallback-fonts';
            link.rel = 'stylesheet';
            link.href = css;
            document.head.appendChild(link);
          }
          const scripts = /[Ͱ-Ͽ֐-׿ἀ-῿יִ-ﭏ]/;
          for (const el of document.querySelectorAll('body *')) {
            const ownText = [...el.childNodes].filter((n) => n.nodeType === 3).map((n) => n.data).join('');
            if (!scripts.test(ownText)) continue;
            const stack = getComputedStyle(el).fontFamily;
            if (!stack.includes('Noto Serif Hebrew')) el.style.fontFamily = `${stack}, ${families}`;
          }
          await document.fonts.ready;
        },
        { css: FALLBACK_FONTS_CSS, families: FALLBACK_FAMILIES },
      );
    } catch {
      // A frame that navigated or detached mid-run has nothing to fix.
    }
  }
  await page.waitForTimeout(500);
}

async function main() {
  const { siteDir, outDir, sets } = parseArgs(process.argv.slice(2));
  if (!siteDir || !outDir) throw new Error('usage: render_sketch.cjs <unpacked-site-dir> <out-dir> [--set id=value ...]');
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
    const tryTab = page.locator('[role="tab"]', { hasText: /try it/i }).first();
    if (await tryTab.count()) {
      await tryTab.click();
      await page.waitForSelector('iframe[src*="sketch"]', { timeout: 30000 });
      await page.waitForTimeout(5000); // the sketch iframe boots the real App Shell
    }
    const all = await pickers(page);
    const viewPicker = all.find((p) => /look at/i.test(p.label)) || all.find((p) => p.options.some(([v]) => v === 'whole'));
    if (!viewPicker) {
      const tabs = await page.$$('[role="tab"]');
      for (let i = 0; i < Math.max(1, tabs.length); i += 1) {
        if (tabs[i]) await tabs[i].click();
        await page.waitForTimeout(2000);
        const target = path.join(outDir, `tab-${i}.png`);
        await addScriptFallbackFonts(page);
        await page.screenshot({ path: target, fullPage: true });
        console.log(target);
      }
      return;
    }
    for (const p of all) {
      if (p.id && p !== viewPicker) console.log(`picker #${p.id} "${p.label}": ${p.options.map(([v]) => v).join(', ')}`);
    }
    for (const [id, value] of sets) {
      await page.selectOption(`#${id}`, value);
      await page.waitForTimeout(1500);
    }
    const prefix = sets.map(([, v]) => `${v}-`).join('');
    const frame = page.locator('iframe[src*="sketch"]').first();
    for (const [value, label] of viewPicker.options) {
      await page.selectOption(viewPicker.id ? `#${viewPicker.id}` : 'select', value);
      await page.waitForTimeout(1500);
      await addScriptFallbackFonts(page);
      const target = path.join(outDir, `${prefix}${value}.png`);
      await frame.screenshot({ path: target });
      console.log(`${label}: ${target}`);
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
