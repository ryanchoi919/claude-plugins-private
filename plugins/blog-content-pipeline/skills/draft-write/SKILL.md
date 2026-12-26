---
name: draft-write
description: Step 7 of the content pipeline — write the full post draft in the project's voice, using its custom components and formatting rules, then get fourth-gate approval. Use right after asset-metadata.
---

# Draft Writer & Humanizer

Seventh step of the content pipeline, and the **fourth approval gate**. Produces the actual post body. Runs before `image-generate` on purpose: the actual asset generation is grounded in this finished text, not the outline.

**Gate override:** if `CONSTITUTION.md` has an **Approval Gates** section and `draft` is not listed there, do not stop at this step's approval. Continue to the next step and include this step's output in the report at the next listed gate. When earlier gates were skipped, report the plan (target reader, keyword, title options, outline) together with the draft, so the user can reject the direction as well as the text. If they reject the direction, go back to `idea-refine`. Without that section, the approval below always applies.

## Steps

1. Write the full draft at the project's content path (e.g. `content/posts/{category}/{slug}/index.md` — adjust to whatever the constitution's Formatting Rules specify), following the approved outline, metadata, and asset placements exactly.
2. If the constitution's Formatting Rules define a multi-language mapping format (e.g., native text + romanization + translation), apply it to every instance of the taught language content, each element on its own line, exactly as specified — no exceptions and no shortcuts.
3. Insert image placeholders exactly where planned in `asset-metadata`, whenever a section runs long (roughly 7-10+ lines) without a visual break, or wherever an asset was approved:
   - **Placement, in priority order:**
     1. **Default — end of section.** Place the image after that section's body text has fully finished, right before the next H2. No sentence should follow the image within that section.
     2. **Exception A — lead-in summary.** Only when a visual works better shown up front (e.g. it previews or summarizes what the section is about to explain), place it immediately after the H2/H3 heading, before any body text.
     3. **Exception B — mid-paragraph, last resort.** If it truly cannot wait until the section ends, there must be substantive content both before and after it — never leave just one or two trailing sentences after the image before the paragraph/section ends.
   - Standalone markdown image syntax only — never inside a callout/admonition block.
   - Format: `![<type icon/label>: <filename> (<what it shows / prompt concept>)](<filename>)`
4. Use the constitution's custom components/shortcodes exactly as specified (name, arguments, casing) — do not invent new ones and do not skip required ones (e.g. a category badge, a phrase/vocab card, a source citation block, a lead-magnet CTA at the end).
5. Follow the constitution's admonition/callout syntax exactly, including any forbidden syntax that would break the build. Pay special attention to any documented gotcha (e.g. a required trailing character on collapsible FAQ blocks, no bold text in callout titles).
6. **Callouts supplement, they never carry the argument.** A callout (tip, quote, note, etc.) is a bonus attached to an already-complete point — not a container you park the actual explanation in. Don't write the anti-pattern where a body sentence merely announces the callout's content ("~는 이렇게 명시하고 있습니다") and the callout itself does the real explaining; finish the point in body prose first, then use the callout only for supplementary material on top of it (an exact quote, a reference tip, an aside). Self-check before moving on: cover the callout and reread the section — if the surrounding prose no longer makes a complete argument, move the missing explanation into the body and demote the callout back to a supplement.
7. **Humanize the tone**: reread the full draft and strip any dry, explainer-AI phrasing ("This system is...", "There is a rule that..."), then run it against this punctuation/wording checklist — these are AI writing habits that survive a tone-only pass because they're mechanical, not phrasing choices, and one tends to re-appear as another if only the first one is caught:
   - **Em dash (—)**: for CJK-language content (Korean, Japanese, Chinese) ban it outright — rewrite as two sentences or a native connective. For other languages, cap it at 0-1 for the whole post.
   - **Connective colons that join a setup and its payoff** (e.g. "~일까요: 아니요, ~입니다", "the answer: X"): if this construction isn't natural punctuation in the target language (it isn't in Korean), rewrite it as two sentences or a real connective — swapping an em dash for one of these is the same habit wearing a different mark, not a fix.
   - **"단순한 X를 넘어 Y" / "not just X, but Y"-style contrast**: a stock transition — keep it only where the contrast is doing real work, not as a reflex link between paragraphs.
   - **Mechanical triads**: three-item lists used for rhythm rather than because there are exactly three things to say. A genuine ordered sequence of steps is not this.
   - **Uniform sentence rhythm**: if every sentence in a paragraph runs the same length and shape, break the pattern.
   - **Cliché closers** ("결론적으로", "in conclusion", "at the end of the day") and **sincerity adverbs** ("진심으로", "genuinely", "truly") used as a crutch rather than because they carry information.
   - **AI-favored vocabulary**: check `CONSTITUTION.md`'s Voice & Tone section first — if it already defines its own banned-word list, that list is authoritative and overrides the default below. Otherwise default to flagging: ko — 혁신적인, 완벽한, 게임체인저; en — delve, seamless, leverage, unlock, elevate, robust, game-changer.

   - **Korean-language content**: also run the draft against `references/korean-ai-tells.md` (translationese, repeated "A가 아니라 B" contrasts, comma after connective endings, cleft/closing formulas, uniform rhythm — curated from im-not-ai's taxonomy). The constitution's own rules still win on conflict. Fix only the flagged spans: keep facts, numbers, quotes, and the claim's strength (don't turn "~할 수 있다" into a flat assertion), and don't introduce new metaphors or wrap-up formulas while fixing.

   Rewrite in the exact persona from the constitution's Voice & Tone section — the goal is that a reader can tell a specific kind of person wrote this, not a generic assistant.
8. If the constitution defines a minimum length/depth or an internal-linking requirement, meet it in this draft rather than leaving it for `seo-vet` to catch — pad-free depth (a genuinely new angle per section, not the same point restated) and real links to existing published content, not placeholders.
9. Give the draft an actual ending, not just a stop. If the constitution bans cliché wrap-up phrasing, honor that by avoiding the phrasing — not by dropping the closing thought. The last paragraph should still do one of: answer the question/scene the piece opened with, hand the reader a concrete next step, or resolve the open choice the piece was building toward.
10. Report the completed draft (or a tight summary of it, if very long) to the user and **wait for explicit approval**. Do not proceed to `seo-vet` until approved — if changes are requested, revise and re-present.
