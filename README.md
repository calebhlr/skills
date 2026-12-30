# caleb-skills

As skills de terceiros que eu uso, num marketplace só. Uma GitHub Action copia cada skill do repositório original todo dia e faz o commit quando algo muda, então o marketplace fica sempre na versão mais recente de cada autor.

## Instalar

**No app (claude.ai, desktop, celular):** Customize > Plugins > Add > Add marketplace > `calebhlr/skills`. Depois ligue os plugins que quiser. Marketplaces adicionados pelo claude.ai atualizam sozinhos.

**No Claude Code:**

```
/plugin marketplace add calebhlr/skills
/plugin install metodo@caleb-skills
```

Para receber as atualizações sozinho, abra `/plugin` > Marketplaces > caleb-skills e ligue o auto-update.

## Plugins

Cada skill é um plugin próprio, então dá pra ligar uma por uma. A categoria aparece como `category` no marketplace.

| Categoria | Plugins |
|---|---|
| metodo | grill-me, grill-with-docs, handoff, writing-plans, verification-before-completion, systematic-debugging, karpathy-guidelines |
| fabrica-de-skills | writing-for-agents, writing-skills, skillforge, book-to-skill, find-skills, write-a-skill\*, designing-workflow-skills\* |
| copy-e-marketing | humanizer, copywriting, copy-editing, product-marketing, offers, pricing, cro, cold-email, prospecting, sales-enablement, customer-research, competitors, content-strategy, ai-seo |
| instagram | ig-audit, ig-caption, ig-carousel, ig-comment, ig-dm, ig-human, ig-plan, ig-profile, ig-reel, ig-reply, ig-repurpose, ig-story, ig-viral |
| video | hyperframes, captions-overlay, ffmpeg-skill, rea-video |
| design | emil-design-eng, web-design-guidelines, logo-design, canvas-design, theme-factory |
| codigo | webapp-testing, mcp-builder, web-artifacts-builder, referencia-api, rederive |
| video (+) | video-shotcraft, viral-hook-launch, watch, explainer-video e opentv (plugins inteiros) |
| design (+) | deslop-ui, icon-design, motion-design |
| oalanicolas | deep-strategic-planning, ai-first-company-diagnostic, opus-5-5-converter, generate-article, contexto-300k (plugin inteiro) |
| motion | reanimate, motionmaxxing, cinetic-studio, cinetic, anidoodle (plugin inteiro) |
| codigo (+) | browser-use, security-audit, modern-web-guidance, archify, archify-pr |
| produto | pm-product-discovery, pm-product-strategy, pm-execution, pm-market-research, pm-go-to-market, pm-marketing-growth, pm-data-analytics, pm-ai-shipping, pm-toolkit (plugins inteiros do phuryn/pm-skills) |
| plugin inteiro | impeccable, paid-ads (ads, ads-dna, ads-meta e mais 30), code-improver (skill-improver, só no Claude Code) |

\* Congeladas: o autor apagou a skill do repositório, então ela fica fixa na última versão publicada.

Estes entram como referência direta ao repositório do autor, sem cópia, e funcionam no Claude Code: **mem** (claude-mem), **career-ops**, **remotion**, **taste-skill**, **doc-coauthoring**, **gstack**.

## Como funciona

- `sources.json` lista cada skill: repositório, pasta e, nas congeladas, o commit.
- `scripts/sync.py` baixa os repositórios, copia as pastas para `plugins/` junto com a licença do autor e gera `.claude-plugin/marketplace.json`.
- `.github/workflows/sync.yml` roda o script todo dia às 06:17 (Brasília) e quando `sources.json` muda.

Para adicionar ou tirar uma skill, edite `sources.json` e faça o commit. A Action refaz o resto.

Cada skill continua sendo do seu autor, com a licença dele dentro da pasta.

A **rea** (engenharia reversa) fica fora: o pacote tem 234 MB, acima do limite do claude.ai. Instale direto do autor no Claude Code: `/plugin marketplace add morluto/rea` e `/plugin install rea@rea`.
