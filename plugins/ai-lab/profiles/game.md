---
name: game
label: Game
user_word: player
item_word: playable slice
max_files: 8
size_guide: "one mechanic, level, screen or system that can be played or seen working on its own, with its tests or playtest notes"
builder_roles: [gameplay-builder, content-builder]
verification_types: [unit-test, automated-play-test, performance-check, playtest, manual-check]
---

# Profile: Game

Video games of any size: web, mobile, PC or console; premium, free-to-play or ad-supported; single or multiplayer.

## Shape prompts
Sources of assumptions, answered from the description, the repository or a lookup. Never asked as a list: only the questions of `rules/interaction.md` §3 reach the owner.
- What is the core loop the player repeats, in one sentence? What makes it fun in the first 5 minutes?
- Which platforms and stores at launch? Which engine or framework?
- How does it make money: paid, in-app purchases, ads, subscriptions, none?
- Who is the player (age range included — it changes store and legal rules)?
- How long is a session, and how much content does the first version need?
- What is the cheapest playable test of the core loop?

## Checklist
Every line is covered in the brief (a quality requirement, a constraint, a risk) or marked "not relevant — <reason>". The challenger answers each line by its number, as `<type> <n>` (`rules/interaction.md` §5.5).
1. Store rules per platform: age rating, content rules, in-app purchase rules, review times.
2. Rules on paid random rewards where they apply, and rules for players who are children (data, ads, purchases).
3. Frame rate and load-time targets on the weakest supported device; memory and download size.
4. Saves: where they live, corruption and loss, sync across devices.
5. Licences of the engine, plugins, fonts, music, art and any AI-generated asset, for commercial release.
6. Multiplayer: cheating, latency, server cost per player, what happens offline.
7. Player data and analytics: what is collected, consent, retention.
8. Running cost: servers, store fees, revenue share, ad network terms.
9. Accessibility: remappable controls, subtitles, colour-blind options, difficulty.

## Plan sections
Core loop and systems · Content list (levels, assets) and how it is produced · Engine, plugins and licences · Save and progression data · Monetisation flow · Performance budget per platform · Build and store submission.

## Builder roles
- `gameplay-builder` — items whose files are game code, systems, input, UI, saves or networking.
- `content-builder` — items whose files are levels, assets, data tables, audio or localisation.

## Done additions
- The slice runs in a build on the target platform, not only in the editor.
- Performance measured on the weakest supported device against the target.
- Every new asset has a recorded source and licence allowing commercial release.
- Saves written by the previous build still load.

## Known pitfalls
- Building content before the core loop is proven fun.
- Testing only in the editor, then failing on the real device or store build.
- Asset or plugin licences that forbid commercial release or require attribution.
- Store review rejections discovered a week before launch.
