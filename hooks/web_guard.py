"""PreToolUse WebFetch/WebSearch: library docs come from Firecrawl."""
from common import decide, run


def main(data):
    decide(f"web_guard: {data.get('tool_name') or 'web tools'} is off. Use Firecrawl: the installed firecrawl skills, "
           "or the firecrawl_search and firecrawl_scrape tools (ToolSearch). See skill aolidev-ai:firecrawl-docs.")


if __name__ == "__main__":
    run(main)
