#!/bin/bash
# SUPERSEDED 2026-12-13 by research/README.md (manual weekly agent-run workflow).
# Retained for reference only — do not use; its DuckDuckGo HTML scraping has no
# date window, dedup, or relevance filtering. See research/sources.md for the
# tested replacement sources.
# Airship research routine - runs weekly/monthly
# This script performs periodic airship design progress research
# Based on RESEARCHAGENT.md recommendations for prioritized airship research

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TODO_FILE="$SCRIPT_DIR/OpenAirship_TODO.md"
LOG_FILE="$SCRIPT_DIR/airship_research.log"

# Free web search fallback using curl + DuckDuckGo HTML when web_search tool unavailable
free_web_search() {
    local query="$1"
    local result=""
    # Try DuckDuckGo HTML search (no API key needed)
    result=$(curl -s "https://html.duckduckgo.com/html/?q=$(echo "$query" | urlencode)" 2>/dev/null | grep -o 'a href="[^"]*"' | grep -o 'http[^"]*' | head -3)
    if [ -z "$result" ]; then
        # Try Bing search (public interface)
        result=$(curl -s "https://html.duckduckgo.com/html/?q=$(echo "$query" | urlencode)" 2>/dev/null | grep -o 'a href="[^"]*"' | grep -o 'http[^"]*' | head -3)
    fi
    echo "$result"
}

# Helper: simple URL encoding for curl
urlencode() {
    local length="${#1}"
    local encoded=""
    local i=0
    while [ "$i" -lt "$length" ]; do
        local c="${1:$i:1}"
        case "$c" in
            [a-zA-Z0-9.~-]) encoded="${encoded}${c}" ;;
            *) encoded="${encoded}%$(printf '%02X' "'$c")" ;;
        esac
        i=$((i + 1))
    done
    echo "$encoded"
}

# Research priorities from RESEARCHAGENT.md (AIAA journal recommendations)
# Priority 1-3: Core academic journals; 4-5: Specialist LTA; 6-10: Supplementary
RESEARCH_KEYWORDS=(
    "lighter-than-air systems LTA"
    "airship aerodynamics"
    "hybrid air vehicle"
    "solar-powered airship"
    "airship structural design"
    "airship flight dynamics"
    "cargo airship"
    "autonomous airship"
    "Multidisciplinary Design Optimization MDAO airship"
    "stratospheric airship HAPS"
)

echo "=== Weekly Airship Research Update ==="
date
echo "Project: Rummelsdorf/OpenAirship" >> "$LOG_FILE"
date >> "$LOG_FILE"

# Priority 1-3: Core academic journal searches (highest impact)
echo "[$(date)] Running priority 1-3: Core academic journal searches" >> "$LOG_FILE"
for keyword in "${RESEARCH_KEYWORDS[0]}" "${RESEARCH_KEYWORDS[1]}" "${RESEARCH_KEYWORDS[2]}"; do
    SEARCH=$(free_web_search "$keyword")
    if [ -z "$SEARCH" ]; then
        SEARCH="web_search unavailable (fallback also failed)"
    fi
    echo "Search: $keyword -> $SEARCH" >> "$LOG_FILE"
done

# Priority 4-5: Specialist LTA publications
echo "[$(date)] Running priority 4-5: Specialist LTA publications" >> "$LOG_FILE"
for keyword in "${RESEARCH_KEYWORDS[3]}" "${RESEARCH_KEYWORDS[4]}"; do
    SEARCH=$(free_web_search "$keyword")
    if [ -z "$SEARCH" ]; then
        SEARCH="web_search unavailable (fallback also failed)"
    fi
    echo "Search: $keyword -> $SEARCH" >> "$LOG_FILE"
done

# Priority 6-10: Supplementary research areas
echo "[$(date)] Running priority 6-10: Supplementary research areas" >> "$LOG_FILE"
for keyword in "${RESEARCH_KEYWORDS[5]}" "${RESEARCH_KEYWORDS[6]}" "${RESEARCH_KEYWORDS[7]}" "${RESEARCH_KEYWORDS[8]}" "${RESEARCH_KEYWORDS[9]}"; do
    SEARCH=$(free_web_search "$keyword")
    if [ -z "$SEARCH" ]; then
        SEARCH="web_search unavailable (fallback also failed)"
    fi
    echo "Search: $keyword -> $SEARCH" >> "$LOG_FILE"
done

# Verify TODO.md status
if [ -f "$TODO_FILE" ]; then
    echo "[$(date)] TODO file verified: $TODO_FILE" >> "$LOG_FILE"
else
    echo "[$(date)] WARNING: TODO file missing! $TODO_FILE" >> "$LOG_FILE"
fi

# Check for new Git changes in the openairship project
if [ -d "$SCRIPT_DIR/.git" ]; then
    GIT_STATUS=$(cd "$SCRIPT_DIR" && git status --short 2>/dev/null | head -5)
    echo "[$(date)] Git status: $GIT_STATUS" >> "$LOG_FILE"
fi

echo "=== Airship research update complete ==="
echo "Next run: next Friday after 1600 hours"
