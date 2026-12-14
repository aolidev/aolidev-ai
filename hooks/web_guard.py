"""PreToolUse WebFetch/WebSearch: library docs come from Firecrawl through Composio."""
from common import decide, run


def main(data):
    decide(f"web_guard: {data.get('tool_name') or 'web tools'} is off. Use Firecrawl through Composio: "
           "COMPOSIO_SEARCH_TOOLS, then FIRECRAWL_SEARCH or FIRECRAWL_SCRAPE with COMPOSIO_MULTI_EXECUTE_TOOL.")


if __name__ == "__main__":
    run(main)
