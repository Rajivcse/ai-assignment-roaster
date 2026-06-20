import logging
import re
from httpx import AsyncClient
from app.config import settings

logger = logging.getLogger(__name__)

CODE_EXTENSIONS = {".py", ".js", ".ts", ".jsx", ".tsx", ".java", ".cpp", ".c", ".go", ".rs", ".rb", ".php"}
GITHUB_URL_RE = re.compile(r"github\.com/([^/]+)/([^/]+)")


def parse_github_url(url: str) -> tuple[str, str]:
    match = GITHUB_URL_RE.search(url)
    if not match:
        raise ValueError(f"Cannot parse GitHub URL: {url}")
    repo = match.group(2).rstrip("/")
    if repo.endswith(".git"):
        repo = repo[:-4]
    return match.group(1), repo


async def fetch_repo_contents(github_url: str) -> str:
    owner, repo = parse_github_url(github_url)
    headers = {"Accept": "application/vnd.github+json"}
    if settings.GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {settings.GITHUB_TOKEN}"

    async with AsyncClient(timeout=30) as client:
        tree_resp = await client.get(
            f"https://api.github.com/repos/{owner}/{repo}/git/trees/HEAD?recursive=1",
            headers=headers,
        )
        if tree_resp.status_code != 200:
            raise ValueError(f"GitHub API error {tree_resp.status_code}: repo may not exist or be private")

        tree = tree_resp.json().get("tree", [])
        code_files = [
            f for f in tree
            if f["type"] == "blob" and any(f["path"].endswith(ext) for ext in CODE_EXTENSIONS)
        ][: settings.MAX_REPO_FILES]

        if not code_files:
            return f"# Repository: {owner}/{repo}\n\nNo code files found."

        collected: list[str] = [f"# Repository: {owner}/{repo}\n"]
        total_size = 0

        for file_info in code_files:
            if total_size >= settings.MAX_REPO_SIZE_KB * 1024:
                break
            content_resp = await client.get(
                f"https://api.github.com/repos/{owner}/{repo}/contents/{file_info['path']}",
                headers=headers,
            )
            if content_resp.status_code != 200:
                continue
            import base64
            file_data = content_resp.json()
            raw_content = base64.b64decode(file_data.get("content", "")).decode("utf-8", errors="replace")
            total_size += len(raw_content.encode())
            collected.append(f"\n## File: {file_info['path']}\n```\n{raw_content}\n```")

        return "\n".join(collected)
