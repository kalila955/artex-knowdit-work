# Nuit 27 déc. 2026 — Knowdit « meilleur chasseur »

Budget : clé Alibaba token-plan (token-plan-3, base https://token-plan.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1).
Modèle utilisé : `deepseek-v4-pro` (présent dans le registre llmy -> fenêtre 128k connue).
ATTENTION : `deepseek-v4.1-flash-1214` est inconnu du registre llmy (max_input=0) -> link/gen-specs cassent.
Le lien de la clé : credential_pool['alibaba-token-plan'][2].

## Timeline

- 01:33 clé Alibaba vérifiée (chat OK, 1.1 s).
- 01:35-01:57 `knowdit learn link` sur les 75 findings en état partiel (batch 69+6) avec deepseek-v4-pro :
  succès, 75 finding_link_status, 3 liens ajoutés, 10 M tokens in (98.5 % cache), 50 k out, ~0.14 $ facturé.
- 01:59 lancé `learn c4` sur les 23 petits contests restants (≤200 KB source) : ids_small2.txt, concurrence 3,
  log learn_batch2.log, timeout 6 h.
- 02:05 lancé review-findings sur alcor (dédup des 4 valid_finding en canoniques) -> scan-alcor/review.

## État KG (knowdit.db)

- Avant batch : 4 contests (upside, liquid-ron, thorwallet, canto), 95 sémantiques, 75 findings, 325 liens.

## Étapes suivantes (à faire)

1. Attendre learn_batch2 (23 petits contests) — vérifier quota (429 => stop).
2. (Option) learn medium (22 contests 200-500 KB) si le quota tient.
3. Relancer autoloop sur AlcorVault avec le KG enrichi (plus de liens), et/ou sur une autre cible live.
4. review-findings pour dédupliquer, puis vérif manuelle / PoC fork (prove).
5. Rapport final.

## 05:10 — SOLUTION fenêtre flash : proxy local

`flash_proxy.py` (FastAPI, port 8799) : llmy croit parler à `deepseek-v4-flash`
(registre, fenêtre 655k) ; le proxy réécrit `model` → `deepseek-v4.1-flash-1214`
et clampe max_tokens à 32768. Env knowdit :
  OPENAI_API_URL=http://127.0.0.1:8799/v1  OPENAI_API_MODEL=deepseek-v4-flash  OPENAI_API_KEY=proxy  OPENAI_BILLING_CAP=1000
Démarrer : `cd ~/bb-work/knowdit && { PORT=8799 python3 flash_proxy.py > flash_proxy.stdout 2>&1 & } ;`
Effet : budget chunks 130897 (au lieu de ~2000), 1 chunk par contest, thorwallet en 2 min (~118k in / 19k out).
Batch 6 (19 contests) lancé 05:10 avec ce proxy (concurrency 4, merge-concurrency 4).
