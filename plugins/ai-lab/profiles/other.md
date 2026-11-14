---
name: other
label: Other
user_word: user
item_word: item
max_files: 6
size_guide: "one behaviour that can be shown working on its own, with its tests, in one builder session"
builder_roles: [builder]
verification_types: [unit-test, integration-test, manual-check]
---

# Profile: Other

Anything that is not a SaaS, a game, a digital product or an automation: a command-line tool, a library, a browser extension, a desktop or mobile app without accounts, a website, an internal script. If the project mixes types, pick this one only when no other type fits even partly.

## Shape prompts
Sources of assumptions, answered from the description, the repository or a lookup. Never asked as a list: only the questions of `rules/interaction.md` §3 reach the owner.
- Who uses it, for what, and what do they use today?
- Where does it run (device, operating system, browser, server)?
- How is it distributed: a store, a package registry, a download, internal only?
- What does the first useful version do, in one sentence?
- Is it paid, free, or internal? Who maintains it after release?

## Checklist
Every line is covered in the brief (a quality requirement, a constraint, a risk) or marked "not relevant — <reason>". The challenger answers each line by its number, as `<type> <n>` (`rules/interaction.md` §5.5).
1. Licences of dependencies, and the project's own licence.
2. Personal data handled, if any: what, why, how long.
3. Where it runs: supported platforms and versions.
4. Security: secrets, input from untrusted sources, permissions it needs.
5. Distribution rules of the chosen store or registry.
6. Performance targets for the main action.
7. Running and maintenance cost, including the owner's time.
8. Failure behaviour: what the user sees and how they recover.

## Plan sections
Components and how they connect · Data and storage · External services and their limits · Distribution and updates · How each kind of behaviour is tested.

## Builder roles
- `builder` — every item.

## Done additions
- The behaviour works in the way it is distributed (installed package, built app), not only from source.
- No secret in code or logs.

## Known pitfalls
- Works on the builder's machine only: an untested platform, an unpinned dependency.
- No update path once the first version is out.
