// Upload files into a GitHub PR/issue comment box, scrape their user-attachments URLs, abandon the draft.
// Nothing is posted — the assets persist on GitHub's CDN once uploaded; embed the URLs in a comment via `gh api`.
// Usage: playwright-run gh-upload.mjs <session.json> <pr-or-issue-url> <file> [file...]
const pw = await import(process.env.PLAYWRIGHT);
const { chromium } = pw.default ?? pw;
const [session, url, ...files] = process.argv.slice(2);
if (!session || !url || !files.length) {
  console.error("usage: gh-upload.mjs <session.json> <pr-or-issue-url> <file> [file...]");
  process.exit(1);
}

const browser = await chromium.launch();
const ctx = await browser.newContext({ storageState: session });
const page = await ctx.newPage();
await page.goto(url, { waitUntil: "domcontentloaded", timeout: 60000 });

// An expired session loads the page logged out, with no comment box; say so instead of timing out below.
const login = await page.locator('meta[name="user-login"]').getAttribute("content").catch(() => null);
if (!login) {
  console.error("Not logged in: the session has expired. Run gh-login.mjs again.");
  await browser.close();
  process.exit(1);
}

// The new pages (2026-12) name the box by its placeholder: "Leave a comment" on a PR, "Use Markdown to
// format your comment" on an issue. They add a file input only after a click on "Paste, drop, or click to
// add files". The classic page has #new_comment_field and a file input at load.
const ta = page
  .locator(
    ':is(textarea[placeholder="Leave a comment"], textarea[placeholder="Use Markdown to format your comment"], ' +
      '#new_comment_field, textarea[name="comment[body]"]) >> visible=true'
  )
  .last();
await ta.waitFor({ timeout: 60000 });
await ta.scrollIntoViewIfNeeded().catch(() => {});
await ta.click();
const addFiles = page.getByText(/Paste, drop, or click to add files/i).last();

async function attach(f) {
  if (await addFiles.isVisible().catch(() => false)) {
    const [chooser] = await Promise.all([page.waitForEvent("filechooser", { timeout: 20000 }), addFiles.click()]);
    await chooser.setFiles(f);
  } else {
    await page.locator("input[type=file]").last().setInputFiles(f);
  }
}

const re = /https:\/\/github\.com\/user-attachments\/assets\/[\w-]+/;
const out = {};
for (const f of files) {
  const before = await ta.inputValue();
  await attach(f);
  let got = null;
  for (let i = 0; i < 60; i++) {
    await page.waitForTimeout(1000);
    const added = (await ta.inputValue()).slice(before.length);
    const m = added.match(re);
    if (m && !added.includes("Uploading")) { got = m[0]; break; }
  }
  out[f] = got;
  console.log(`${f}\t${got || "FAILED"}`);
}
await ta.fill(""); // abandon draft — nothing is posted; uploaded assets stay live
await browser.close();
console.log("JSON " + JSON.stringify(out));
