---
name: keyword-research
description: Optional opening step of the content pipeline — build a keyword list, attach real search volume from a Keyword Planner export, check the SERP for the strongest candidates, and get topic approval. Use for "키워드 분석", "검색량 확인", "글감을 검색량으로 골라줘", or when write-post runs in a project whose constitution has a Keyword Research section.
---

# Keyword Research

Picks what to write from evidence. It ends at the **topic** approval gate and hands the approved keyword to `trend-retrieve`.

Read the **Keyword Research** section of `CONSTITUTION.md` for the target country and language, ledger path, and query patterns. If the section is missing and the user asked for keyword research directly, ask for the country and language and offer to add the section. Inside `write-post`, a missing section means this step does not run.

## Steps

1. **Seeds.** If the user gave a topic, research only that topic's query variants. Otherwise take 5-10 expressions from the constitution's pillars and the ledger. Apply the constitution's query patterns, and include spelling and romanization variants readers really type. Compare against existing posts and planned articles: drop duplicates, and flag near-duplicates.

2. **Candidates.** Run once per topic, so each row is tied to its expression:
   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/keyword_volume.py" suggest --seed "<query>" "<query>" \
     --geo <US> --lang <en> --expression "<expression>" --ledger <ledger path>
   ```
   Autocomplete shows that people type a query. It says nothing about how many do. If `errors` is not empty, say so and continue with the seeds.

3. **Search volume.** Print the ledger's `unknown` queries one per line, ready to paste into Keyword Planner → "Get search volume and forecasts". State the country and language to select, then import the CSV the user downloads:
   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/keyword_volume.py" import-planner --csv <file> \
     --geo <US> --lang <en> --ledger <ledger path>
   ```
   - The export does not name its country, so confirm which one the user selected before importing.
   - Pass on every warning. On an error the ledger is unchanged; report the message.
   - No CSV available: continue. Those volumes stay **unknown**.

4. **SERP check** for the best 5 candidates at most. Run `WebSearch` for each query and open the top results that matter. Record the date, the kinds of sites present, whether a small independent blog appears, whether the results answer the question directly, and what they leave out. Call this "web search results", not Google rankings: the order can differ from what a reader sees.

5. **Present** one table: expression, main query, volume (with source, country and date), SERP in one line, verdict, reason. Verdicts:
   - **Recommend**: matches the audience, and the SERP has room for this site.
   - **Hold**: promising, but one named fact is missing or timing is wrong.
   - **Drop**: wrong intent, already covered, or no realistic opening.

   Do not merge the evidence into a single score. An unknown volume does not disqualify a candidate, but the reason must then rest on the SERP and say the volume is unknown.

6. **Topic gate.** Wait for the user to pick. Then create the article's working folder from the constitution and save `keyword.md` there: chosen query, variants to cover, volume rows, SERP notes and the reason. Continue to `trend-retrieve` with the pick as the seed topic. If the user asked only for keyword analysis, stop after saving.

## Never

- Fill a missing volume with a guess, a Google Trends index (0-100), or a number from an unnamed website.
- Present a range as one number, or volumes from different countries side by side without labels.
