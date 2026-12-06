# Pôster A0 CardioNexus — Arquitetura e Entrega

> Subpasta versionada para o pôster científico (formato A0), consumindo a mesma fonte única de verdade visual ([`design/tokens.json`](../design/tokens.json)) e os mesmos dados agregados pós-supressão (`outputs/agregados/*.csv`).

## 1. Contrato com o Design System (v0.2)
- **Tokens:** lê `typography.size_pt_poster_a0` (`title: 96`, `section: 48`, `finding: 36`, `body: 28`, `mono_label: 22`, `note: 18`), `brand`, `roles`, `categorical` e `shape`.
- **Três vozes:** `Montserrat` (títulos e números-herói), `Inter` (texto corrido) e `IBM Plex Mono` (códigos, unidades e rodapé).
- **Supressão:** exibe apenas células agregadas com `n >= 10` e supressão complementar.

## 2. Publicação como Subpasta (`outputs/site/poster/`)
- Assim como `dashboard/` é publicado em `outputs/site/dashboard/` (ou raiz), o pôster exportado (HTML/PDF/PNG de alta resolução) será disponibilizado em `outputs/site/poster/` para acesso direto via link nas entregas do evento.
