---
name: comic-handoff
description: Turn an approved article into a comic brief and hand it to the project's comic plugin (webtoon-desk), so the comic teaches exactly what the article teaches. Use for "이 글로 웹툰 만들어줘", "글을 웹툰으로 넘겨줘", or when write-post reaches the comic step in a project whose constitution has a Comic section.
---

# Comic Handoff

The article comes first. This step extracts what it teaches, and the comic plugin builds the story from that.

Read the **Comic** section of `CONSTITUTION.md` for the plugin, output folder, default panel count and the document with the art commands. If the section is missing or says "Not used", this step does not run inside `write-post`; if the user asked for it directly, ask for those details.

## Steps

1. **Confirm the article is approved.** If it is still being revised, stop: a changed article makes the brief stale.

2. **Write `comic-brief.md`** in the article's working folder:
   - Article path and approval date
   - Expression, romanization, and natural English meaning
   - When it is used: who says it to whom, in what situation, at what speech level
   - When it sounds wrong
   - The learner mistake the article explains
   - Example sentences, copied exactly
   - Panel count and where the comic sits in the article
   - Needs review: anything the comic needs that the article does not say

   Take every item from the article. Do not fill gaps from memory; list them under "Needs review".

3. **Hand off.** Invoke `webtoon-desk:webtoon-desk` with the path to `comic-brief.md`, and state that this is an article handoff. It produces story seeds, a story and a script, then stops at the **script** gate.
   - Not installed: keep `comic-brief.md`, tell the user which plugin is missing, and continue to `seo-vet` with the comic marked pending. The article is complete without it.

4. **If the story needs the article to change**, stop and explain why. Update the article, get it approved again, and rewrite the brief. Never let the two drift apart.

5. **Image cost gate.** After script approval, `webtoon-desk:webtoon-scene` writes the prompts and reports the number of images, unit price, total and commands. Wait for approval of that amount. Then generate and post-process with the commands in the art document. View every image before showing it, and check it against that document. Ask again before spending more than the approved total.
   - Not approved, or no key available: leave the prompts in place and mark the comic pending.

6. Give `seo-vet` the paths to the article, `comic-brief.md`, script and finished panels.
