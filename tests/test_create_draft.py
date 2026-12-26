"""An agent starts a video over MCP: create_project, then draft_storyboard (CLAUDE_TASKS #5)."""

import asyncio
import json
import shutil
from pathlib import Path
from typing import Any

import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError

from studio_api.mcp_server import create_server
from studio_api.models import ProjectState
from studio_api.service import Service

FIXTURE = Path(__file__).parent / "fixtures" / "tally-demo" / "storyboard.json"
# Stands in for scripts/studio.mjs: "new" makes the folder, "research" a source, "draft" the fixture.
FAKE_STUDIO = f"""
import fs from "node:fs";
import path from "node:path";
const a = process.argv.slice(2);
const root = process.env.STUDIO_PROJECTS_DIR;
const opt = (k) => (a.includes(k) ? a[a.indexOf(k) + 1] : "");
if (a[0] === "new") {{
  const slug = opt("--name") || opt("--product").split("https://").pop().split(".")[0];
  fs.mkdirSync(path.join(root, slug), {{ recursive: true }});
  const p = {{ slug, seconds: opt("--seconds") }};
  fs.writeFileSync(path.join(root, slug, "project.json"), JSON.stringify(p));
  console.log(`Created project "${{slug}}" in ${{path.join(root, slug)}}`);
}} else if (a[0] === "research") {{
  if (process.env.FAKE_NO_RESEARCH) {{ console.error("page unreachable"); process.exit(5); }}
  fs.mkdirSync(path.join(root, a[1], "research"), {{ recursive: true }});
}} else if (a[0] === "brand" && a.includes("--once")) {{
  fs.writeFileSync(path.join(root, a[1], "brand.done"), "");
}} else if (a[0] === "draft") {{
  fs.copyFileSync({json.dumps(str(FIXTURE))}, path.join(root, a[1], "storyboard.json"));
}} else process.exit(9);
"""

pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="the stages run in node")


@pytest.fixture
def service(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Service:
    fake = tmp_path / "fake-studio.mjs"
    fake.write_text(FAKE_STUDIO, "utf8")
    monkeypatch.setattr("studio_api.service.STUDIO", fake)
    (tmp_path / "projects").mkdir()
    return Service(tmp_path / "projects")


def run(service: Service, steps: Any) -> Any:
    async def go() -> Any:
        async with Client(create_server(service)) as client:
            return await steps(client)

    return asyncio.run(go())


def test_an_agent_creates_and_drafts_a_project_on_the_record(service: Service) -> None:
    async def steps(c: Client) -> Any:
        made = await c.call_tool(
            "create_project", {"info": "Free for 50 receipts.", "name": "tally", "seconds": 30}
        )
        drafted = await c.call_tool("draft_storyboard", {"slug": "tally"})
        return made.structured_content, drafted.structured_content

    made, drafted = run(service, steps)
    assert (service.root / "tally" / "brand.done").exists(), (
        "the brand kit runs before the draft, as in start"
    )
    assert made["slug"] == "tally" and drafted["state"] == ProjectState.DRAFTING
    log = [(e.command, e.actor, e.payload.get("stage")) for e in service.store.events("tally")]
    assert log == [("edit_draft", "agent", "create"), ("edit_draft", "agent", "draft")]
    assert service.store.events("tally")[-1].payload["hash"] == drafted["hash"]


def test_bad_input_and_a_second_draft_are_refused(service: Service) -> None:
    with pytest.raises(Exception, match="product_url or info"):
        service.create_project("", " ", "", "agent", "mcp")
    with pytest.raises(Exception, match="http"):
        service.create_project("file:///etc/passwd", "", "", "agent", "mcp")
    with pytest.raises(Exception, match="name must be"):
        service.create_project("", "facts", "", "agent", "mcp", name="My_App")
    with pytest.raises(Exception, match="6 to 180"):
        service.create_project("", "facts", "", "agent", "mcp", seconds=500)
    service.create_project("", "facts", "", "agent", "mcp", name="tally")
    service.draft("tally", "agent", "mcp")

    async def again(c: Client) -> Any:
        return await c.call_tool("draft_storyboard", {"slug": "tally"})

    with pytest.raises(ToolError, match="already has a storyboard"):
        run(service, again)


def test_a_failed_research_leaves_no_storyboard_and_frees_the_project(
    service: Service, monkeypatch: pytest.MonkeyPatch
) -> None:
    service.create_project("", "facts", "", "agent", "mcp", name="tally")
    monkeypatch.setenv("FAKE_NO_RESEARCH", "1")
    with pytest.raises(Exception, match="research failed"):
        service.draft("tally", "agent", "mcp")
    folder = service.root / "tally"
    assert not (folder / "storyboard.json").exists() and not (folder / ".stage-running").exists()
    monkeypatch.delenv("FAKE_NO_RESEARCH")
    assert service.draft("tally", "agent", "mcp").hash  # retried once the page answers


def test_flag_like_facts_and_a_capital_url_are_accepted(service: Service) -> None:
    made = service.create_project(" HTTPS://acme.example ", "--- Pricing ---", "", "agent", "mcp")
    assert made.slug == "acme", "the scheme is lower-cased, so the CLI's slug drops it"
