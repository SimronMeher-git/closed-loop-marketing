"""Browser acceptance checks and screenshots. Start the local server first."""
import argparse
import re
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from playwright.sync_api import expect, sync_playwright

parser = argparse.ArgumentParser()
parser.add_argument("--url", default="http://127.0.0.1:8080")
parser.add_argument("--chromium", default=None, help="Optional path to system Chromium")
parser.add_argument("--screenshots", type=Path)
args = parser.parse_args()

def checkpoint(key, description):
    print(f"{key} PASS — {description}", flush=True)

def fields(scope, values):
    for label, value in values.items():
        scope.get_by_label(label, exact=True).fill(str(value))

def snap(page, name):
    if args.screenshots:
        args.screenshots.mkdir(parents=True, exist_ok=True)
        page.evaluate("window.scrollTo(0, 0)")
        page.screenshot(path=args.screenshots / (name + ".png"), animations="disabled")

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=args.chromium)
    page = browser.new_page(viewport={"width": 1440, "height": 1080}, device_scale_factor=1)
    page.set_default_timeout(7000)
    errors = []
    requested_urls = []
    page.on("request", lambda request: requested_urls.append(request.url))
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("response", lambda response: errors.append(f"{response.status}: {response.url}") if response.status >= 400 else None)
    banner = page.locator("#banner")

    def go(name):
        page.get_by_role("link", name=name, exact=True).click()
        expect(page.get_by_role("link", name=name, exact=True)).to_have_attribute("aria-current", "page")

    def section(name):
        return page.locator("section.panel").filter(has=page.get_by_role("heading", name=name, exact=True))

    def click(label, scope=page):
        scope.get_by_role("button", name=label, exact=True).click()

    def row(label):
        return page.get_by_role("row").filter(has=page.get_by_role("cell", name=label, exact=True))

    def campaign_row(title):
        return section("Campaign register").get_by_role("row").filter(
            has=page.get_by_role("cell", name=title, exact=True)
        )

    def task_row(title):
        return section("Task register").locator("tbody tr").filter(
            has=page.locator("td:nth-child(2)").get_by_text(title, exact=True)
        )

    page.goto(args.url)
    expect(page.get_by_role("heading", name="Launch performance")).to_be_visible()
    expect(page.get_by_text("Discovery Reels exceeded its target CPA")).to_be_visible()
    expect(page.get_by_text("₹19,40,000", exact=True)).to_be_visible()
    snap(page, "01-performance")

    go("Campaigns & resources")
    brief = section("Create campaign brief")
    fields(brief, {"Campaign name": "Search Retargeting", "Brief / objective": "Recover high-intent shoppers.", "Target CPA (₹)": "350", "Average order value (₹)": "900"})
    brief.get_by_label("Channel").select_option("Paid Search")
    click("Create campaign", brief)
    expect(row("Search Retargeting")).to_contain_text("Draft")

    go("Budget & scenarios")
    allocation = section("Request an allocation")
    allocation.get_by_label("Campaign").select_option(label="Search Retargeting")
    allocation.get_by_label("Month").select_option("2027-03")
    allocation.get_by_label("Allocation (₹)").fill("800001")
    click("Submit budget request", allocation)
    expect(banner).to_contain_text("exceeds the remaining approved portfolio ceiling")
    checkpoint("U02", "Over-ceiling budget request rejected")
    allocation.get_by_label("Allocation (₹)").fill("300000")
    click("Submit budget request", allocation)
    click("Approve budget", section("Budget approval queue"))
    expect(page.locator(".stat").filter(has_text="Revised allocation").locator("strong")).to_have_text("₹70,00,000")
    expect(page.locator(".stat").filter(has_text="Unallocated funds")).to_contain_text("₹5,00,000")
    plan_row = row("Search Retargeting").filter(has_text="Paid Search")
    expect(plan_row).to_contain_text("₹3,00,000")
    base = plan_row.locator("td").last.inner_text()
    page.get_by_label("Forecast scenario").select_option("Optimistic")
    assert plan_row.locator("td").last.inner_text() != base
    expect(page.locator(".stat").filter(has_text="Revised allocation").locator("strong")).to_have_text("₹70,00,000")
    page.get_by_label("Forecast scenario").select_option("Base")
    checkpoint("U01", "Created and approved ₹3 lakh campaign budget; scenario recalculated the forecast")
    snap(page, "02-planning")

    go("Campaigns & resources")
    expect(row("Search Retargeting")).to_contain_text("₹3,00,000")
    assign = section("Assign a task")
    assign.get_by_label("Funded campaign").select_option(label="Search Retargeting")
    assign.get_by_label("Owner").select_option(label="Meera · Growth")
    fields(assign, {"Task title": "Build retargeting audiences", "Due date": "2027-03-11", "Planned hours": 47})
    click("Assign task", assign)
    expect(banner).to_contain_text("does not have enough capacity")
    checkpoint("U04", "Capacity conflict rejected")
    assign.get_by_label("Planned hours").fill("8")
    click("Assign task", assign)
    expect(section("Resource capacity · planned / available")).to_contain_text("26 / 64 h")
    assign.get_by_label("Funded campaign").select_option(label="Search Retargeting")
    assign.get_by_label("Owner").select_option(label="Meera · Growth")
    fields(assign, {"Task title": "QA retargeting ads", "Due date": "2027-03-14", "Planned hours": 5})
    assign.get_by_label("Predecessor").select_option(label="Build retargeting audiences")
    click("Assign task", assign)
    click("Mark done", task_row("QA retargeting ads"))
    expect(banner).to_contain_text("Complete the predecessor first")
    click("Mark done", task_row("Build retargeting audiences"))
    click("Mark done", task_row("QA retargeting ads"))
    expect(task_row("QA retargeting ads")).to_contain_text("Done")
    expect(section("Resource capacity · planned / available")).to_contain_text("31 / 64 h")
    click("Start campaign", section("Campaign register").get_by_role("row").filter(has_text="Search Retargeting"))
    expect(section("Campaign register").get_by_role("row").filter(has_text="Search Retargeting")).to_contain_text("Active")
    checkpoint("U03", "Assigned two tasks, enforced predecessor completion, confirmed calendar and capacity")
    expect(section("Campaign calendar")).to_contain_text("QA retargeting ads")
    snap(page, "03-campaigns")

    go("Asset library")
    page.get_by_label("Search by name, tag, owner or campaign").fill("reels")
    expect(page.locator(".asset-card")).to_have_count(1)
    page.get_by_label("Folder", exact=True).select_option("Launch / Web")
    expect(page.locator(".asset-card")).to_have_count(0)
    page.get_by_label("Folder", exact=True).select_option("")
    card = page.locator(".asset-card")
    fields(card, {"Creative review feedback":"Revise the package crop."})
    click("Reject creative", card)
    expect(card).to_contain_text("Rejected")
    card.get_by_text("Register a new version", exact=True).click()
    fields(card, {"Version note":"Revised pack crop"})
    click("Save version", card)
    expect(card).to_contain_text("Version 2")
    click("Submit creative for review", card)

    go("Landing page")
    editor = section("Content editor")
    fields(editor, {"Headline":"Discover Moss & Lime"})
    editor.get_by_label("DAM creative").select_option("social-card")
    click("Save draft", editor)
    click("Submit page for review", editor)
    click("Approve page", editor)
    expect(banner).to_contain_text("current approved asset version")
    expect(editor.get_by_role("button", name="Publish page")).to_have_count(0)
    checkpoint("U06", "Blocked unapproved asset and hid publish action until content approval")

    go("Asset library")
    expect(card).to_contain_text("Review")
    fields(card, {"Creative review feedback":"Pack crop approved."})
    click("Approve creative", card)
    expect(card).to_contain_text("Approved")
    card.get_by_text("Versions & review notes", exact=True).click()
    expect(card).to_contain_text("Revise the package crop.")
    expect(card).to_contain_text("Pack crop approved.")
    link = card.get_by_role("link", name="Square rendition").get_attribute("href")
    assert page.request.get(urljoin(page.url, link)).ok
    checkpoint("U05", "Searched by tag, filtered folder, rejected and revised a creative, approved v2 and verified rendition")
    go("Landing page")
    click("Approve page", editor)
    click("Publish page", editor)
    expect(page.get_by_label("Preview mode")).to_have_value("Published")
    expect(page.get_by_role("heading", name="Discover Moss & Lime")).to_be_visible()
    expect(editor).to_contain_text("Published")
    expect(section("Landing page preview")).to_contain_text("Preview campaign · Discovery Reels · asset v2")
    snap(page, "05-published")
    fields(editor, {"Headline":"An unpublished revision"})
    click("Save draft", editor)
    page.get_by_label("Preview mode").select_option("Published")
    expect(page.get_by_role("heading", name="Discover Moss & Lime")).to_be_visible()
    go("Asset library")
    expect(card).to_contain_text("Published usage · Landing page v2 · Discovery Reels")
    page.get_by_label("Search by name, tag, owner or campaign").fill("")
    snap(page, "04-assets")
    go("Campaigns & resources")
    expect(campaign_row("Discovery Reels")).to_contain_text("Discovery creative")
    expect(campaign_row("Discovery Reels")).to_contain_text("Landing page")
    checkpoint("U15", "Campaign register, DAM history and published snapshot showed the same version lineage")
    checkpoint("U07", "Published approved content, pinned v2 and preserved the previous snapshot while editing a draft")

    go("Performance")
    actual = section("Record campaign actuals")
    actual.get_by_label("Campaign / month").select_option(label="Search Retargeting · Mar 2027")
    fields(actual, {"Actual spend (₹)":300001, "Impressions":150000, "Clicks":5000, "Conversions":400, "Attributed revenue (₹)":360000})
    click("Save actuals", actual)
    expect(banner).to_contain_text("exceeds the approved line budget")
    fields(actual, {"Actual spend (₹)":100000, "Clicks":100})
    click("Save actuals", actual)
    expect(banner).to_contain_text("funnel requires")
    checkpoint("U09", "Rejected actual spend above budget and inconsistent funnel")
    fields(actual, {"Clicks":5000})
    click("Save actuals", actual)
    expect(banner).to_have_text("Actuals saved.")
    expect(row("Search Retargeting")).to_contain_text("400 / 857")
    expect(row("Search Retargeting")).to_contain_text("3.60×")
    expect(page.get_by_text("₹20,40,000", exact=True)).to_be_visible()
    checkpoint("U08", "Recorded actuals and verified 400 / 857 conversions, 3.60× ROAS and portfolio spend")

    transfer = section("Reallocate budget")
    fields(transfer, {"Transfer amount (₹)":900001,"Decision rationale":"Discovery CPA exceeded target. Fund March search."})
    click("Propose transfer", transfer)
    expect(banner).to_contain_text("source budget remaining")
    checkpoint("U11", "Transfer beyond unspent budget blocked")
    transfer.get_by_label("Source allocation").select_option("H2")
    transfer.get_by_label("Destination allocation").select_option("S2")
    fields(transfer, {"Transfer amount (₹)":1000000})
    click("Propose transfer", transfer)
    expect(banner).to_contain_text("would leave campaign tasks unfunded")
    checkpoint("U13", "Full funding removal rejected for a month with an existing scheduled task")
    transfer.get_by_label("Source allocation").select_option("S2")
    transfer.get_by_label("Destination allocation").select_option("H2")
    fields(transfer, {"Transfer amount (₹)":200000})
    click("Propose transfer", transfer)
    expect(banner).to_have_text("Transfer submitted for review.")
    search_march = row("High-Intent Search").filter(has_text="Mar 2027")
    expect(search_march).to_contain_text("₹10,00,000")
    forecast_stat = page.locator(".stat").filter(has_text="Forecast revenue").locator("strong")
    previous_forecast = int(re.sub(r"[^0-9]", "", forecast_stat.inner_text()))
    click("Approve transfer", section("Budget transfer register"))
    expect(search_march.locator("td").nth(2)).to_have_text("₹10,00,000")
    expect(search_march.locator("td").nth(3)).to_have_text("₹12,00,000")
    expect(search_march.locator("td").nth(4)).to_have_text("—")
    assert int(re.sub(r"[^0-9]", "", forecast_stat.inner_text())) - previous_forecast == 220550
    expect(page.get_by_text("₹20,40,000", exact=True)).to_be_visible()
    go("Budget & scenarios")
    expect(page.locator(".stat").filter(has_text="Revised allocation").locator("strong")).to_have_text("₹70,00,000")
    expect(section("Budget transfer register")).to_contain_text("Approved")
    march_plan = section("Approved plan").get_by_role("row").filter(has_text="High-Intent Search").filter(has_text="Mar 2027")
    expect(march_plan.locator("td").nth(3)).to_have_text("₹10,00,000")
    expect(march_plan.locator("td").nth(4)).to_have_text("₹12,00,000")
    expect(march_plan.locator("td").nth(6)).to_have_text("₹2,00,000")
    page.reload()
    expect(march_plan.locator("td").nth(3)).to_have_text("₹10,00,000")
    expect(march_plan.locator("td").nth(4)).to_have_text("₹12,00,000")
    checkpoint("U14", "Original approval, revised allocation and actuals stayed distinct after transfer and reload")
    if args.screenshots:
        section("Budget transfer register").screenshot(path=args.screenshots / "07-approved-transfer.png", animations="disabled")
    go("Campaigns & resources")
    expect(campaign_row("High-Intent Search")).to_contain_text("₹29,00,000")
    expect(campaign_row("Discovery Reels")).to_contain_text("₹25,00,000")
    page.reload()
    expect(campaign_row("High-Intent Search")).to_contain_text("₹29,00,000")
    checkpoint("U10", "Transferred ₹2 lakh, preserved approved total and spend, gained ₹2,20,550 forecast revenue, and verified campaign/reload consistency")

    page.set_viewport_size({"width":390,"height":844})
    go("Performance")
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth"), "Page overflows on mobile"
    go("Landing page")
    expect(page.get_by_role("heading",name="Landing page",exact=True)).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth"), "Editor overflows on mobile"
    snap(page, "06-mobile")
    page.set_viewport_size({"width":1440,"height":1080})
    page.once("dialog", lambda dialog: dialog.accept())
    click("Reset demo")
    expect(page.get_by_text("₹19,40,000", exact=True)).to_be_visible()
    go("Campaigns & resources")
    expect(row("Search Retargeting")).to_have_count(0)
    assert not errors, f"Unexpected browser errors: {errors}"
    checkpoint("U12", "Verified mobile layout and navigation, reset local changes and observed no browser errors")
    mount = urlsplit(page.url).path
    served_modules = set()
    for request in requested_urls:
        parts = urlsplit(request)
        assert parts.netloc == urlsplit(page.url).netloc and parts.path.startswith(mount), request
        if parts.path.endswith(".js"):
            served_modules.add(parts.path.removeprefix(mount))
    assert served_modules == {"src/app.js", "src/model.js", "src/seed.js"}, served_modules
    response = page.request.get(urljoin(page.url, "src/app.js"))
    assert response.ok and "javascript" in response.headers["content-type"]
    checkpoint("U16", f"Verified same-origin modules, MIME and resources inside {mount}")
    print(f"Chromium {browser.version}", flush=True)
    browser.close()
