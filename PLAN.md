# Unified Labeled Resume

`resume.json` is the single hand-edited source for every resume surface. It contains shared
identity data, named profiles, and explicitly labeled content. Profiles use exact matching:
`default` does not implicitly flow into `backend`, `devops`, or any other profile.

## Data contract

- `profiles` declares each label's slug, headline, summary, and output targets.
- Every link, skill group, job, education entry, certification, and project has `labels`.
- Experience and education highlights have their own labels for fine-grained tailoring.
- Shared records list every profile that should receive them.
- `resume.schema.json` documents the public shape; `scripts/resume/core.py` enforces cross-field
  rules such as declared labels and unique slugs.
- `data/themes.json` remains separate because it is RxResume presentation configuration.

The external contract for the business card is:

```text
https://raw.githubusercontent.com/carlosferreyra/carlosferreyra/main/resume.json
```

The business-card consumer should resolve the exact `business-card` label and must not assume that
`default` content is inherited.

## Consumer-contract decisions

1. **Keep `business-card` dedicated.** It is the external CLI consumer's exact profile and targets
   only `business-card`. Its content may overlap other profiles where the content is genuinely
   shared, but `cli` must not acquire labels solely for that consumer.
2. **Keep the inherited location.** `business-card` has no personal-information override, so it
   resolves to the shared location, Argentina. No USA override is justified by the catalog.
3. **Make section contracts explicit.** `resume.schema.json` defines every field consumed by the
   website, README, Typst, RxResume, and business card; `resume validate` runs that schema before
   resolving or generating outputs.
4. **Validate consumer-visible ambiguity.** Link IDs must be unique within each resolved profile,
   while unknown labels remain invalid everywhere, including nested highlights. A broad rule that
   maps every target to a matching profile label is intentionally not imposed: multiple profiles
   legitimately share `pdf` and `rxresume`, and `archive` intentionally targets nothing.

## Commands

```bash
uv run scripts/resume validate
uv run scripts/resume list
uv run scripts/resume resolve --profile backend
uv run scripts/resume readme
uv run scripts/resume pdf [--profile backend]
uv run scripts/resume rxresume [--profile backend] [--apply]
uv run scripts/resume build
uv run scripts/resume check
```

Resolved profiles and RxResume request bodies are ephemeral. Only `README.md` and profiles targeting
`pdf` are generated and committed. RxResume is dry-run by default; `--apply` is required to mutate
remote resumes.

## Consumer mapping

| Consumer | Selection |
| --- | --- |
| Website | `default` |
| README | `default` |
| Typst | Every profile targeting `pdf`, or explicit `--profile` |
| RxResume | Every profile targeting `rxresume`, or explicit `--profile` |
| Business card | `business-card` from the public raw JSON |

## Completion checklist

- [x] One canonical, labeled `resume.json` replaces baseline, stacks, combos, and `resumes.json`.
- [x] Shared validation and resolution power local commands and GitHub Actions.
- [x] README, Typst, RxResume, and Astro consume resolved canonical profiles.
- [x] Consumer-specific JSON files are not generated or committed.
- [x] CI validates before rendering and uses the same orchestration command as local builds.
- [ ] Refactor `carlosferreyra/business-card` to fetch the public contract and select its label.

## Website backlog

- [ ] Add an optional Calendly scheduling button to the website contact section. Keep email as the
  primary contact action, label the secondary action clearly (for example, “Book a 20-minute
  intro”), provide localized English and Spanish copy, and link to a scheduling page that creates a
  unique video-call URL rather than publishing a permanent meeting-room URL.
