# Règle de critère (énoncée par l'utilisateur le 28/12/2026)

> « On s'en fout que ça coûte du capital. L'important est qu'il y a un bénéfice
> et qu'il est prenable par nous si on voulait. On ne le fera pas, mais c'est
> la seule chose qui importe. »

## Critère UNIQUE de validation d'un finding
- **Exploit possible par un acteur non privilégié** (n'importe qui) + **profit prélevable**
  (par nous, si on voulait).
- Le **capital requis n'est PAS un critère** : flash loans, fonds propres, gros montants,
  plusieurs tx — tout est valide. Ne jamais rejeter un finding parce qu'il « faut des fonds ».
- On ne juge pas la moralité / on ne demande pas si on va le faire : on cherche juste
  « y a-t-il un profit prenable, oui ou non ».

## Conséquences pour le triage
- Seuls motifs de KILL valables : pas de chemin non privilégié, pas de gain monétaire
  (DoS/griefing pur), état/précondition non atteignable on-chain.
- « Impossible sans capital » ou « nécessite un flash loan » → **PAS un motif de KILL**.
- Les classes avec capital (oracle/spot-price manipulation, flash loans) restent à 100%
  dans le scope.
