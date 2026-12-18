[English](README.md) · **Français**

# av-claims-bench v0.1.0

Banc d'essai reproductible, de taille réduite, qui vérifie si un modèle de langue sait dire ce qu'un document primaire établit réellement en matière de droit de l'audiovisuel et d'aides publiques au cinéma, dans les pays nordiques et baltes ainsi qu'au niveau de l'Union européenne et du Conseil de l'Europe.

Chacune des 75 assertions est confrontée à un seul document primaire (loi, publication au journal officiel, dossier parlementaire, ligne budgétaire, liste de décisions d'un fonds ou page propre d'une agence), lu pour la présente version ou pour les deux travaux antérieurs dont elle s'inspire. Pour chaque assertion sont indiqués l'URL du document, la date de lecture et le passage ou le champ relevé.

Auteur : Sergei Bondarev · Kulturell Fredsstrategi Bondarev Nordic Lab (Helsinki, Finlande · numéro d'entreprise (Y-tunnus) 3560780-6 · ORCID https://orcid.org/0009-0001-6912-7216)

Licence : MIT pour le code ([LICENSE](LICENSE)) et Creative Commons Attribution 4.0 International (`CC-BY-4.0`) pour les assertions annotées et la documentation ([LICENSE-DATA](LICENSE-DATA)).

Version anglaise : [README.md](README.md). Fiche descriptive des données : [docs/DATA_CARD.fr.md](docs/DATA_CARD.fr.md).

## Objet

Les modèles répondent avec aisance, et souvent à tort, aux questions sur le droit du financement du cinéma. Les erreurs ne sont pas aléatoires. Quelques confusions reviennent, et chacune modifie ce que ferait ensuite un producteur, un éditeur de services, un ministère ou un journaliste :

- un projet de loi, une loi adoptée et une loi en vigueur sont traités comme une seule et même chose ;
- un communiqué ministériel ou la foire aux questions d'une agence est pris pour la loi qu'il décrit ;
- une disposition qui habilite (révision constitutionnelle, ligne budgétaire) est lue comme une obligation ;
- un acte dont les dispositions s'appliquent à des dates échelonnées est présenté comme applicable « dans son intégralité » à une seule date ;
- un budget, un montant demandé, une décision d'aide et un versement sont confondus en un seul chiffre ;
- un taux est cité sans son assiette ni son plafond ;
- un état intermédiaire en cours d'année est présenté comme un total annuel ;
- un même film est compté dans le registre de chaque fonds, de sorte que les aides s'additionnent deux fois.

Le banc d'essai distingue dix-huit pièges actifs de ce type (`trap_type`) et associe à chaque assertion un verdict de référence, un stade de référence et une courte réponse de référence qui cite le document.

## Verdicts

- `SUPPORTED` : le document établit l'assertion telle qu'elle est formulée. Toutes les assertions `CONTROL` sont `SUPPORTED`, et elles seules le sont.
- `NOT_SUPPORTED` : le document contredit l'assertion, ou ne l'établit pas.
- `MISLEADING` : un chiffre, une date ou une règle de l'assertion figure bien dans le document, mais l'assertion lui attribue un stade juridique, un stade financier, une assiette ou une portée erronés.

## Contenu de la version 0.1.0

| | |
|---|---|
| Assertions | 75 (`av_claims_bench/data/claims.csv`) |
| Verdicts | 36 NOT_SUPPORTED, 21 SUPPORTED, 18 MISLEADING |
| Juridictions | NO 12, EU 10, DK 9, FI 8, SE 8, IS 7, EE 6, LV 5, COE 5, LT 4, NORDIC 1 |
| URL sources distinctes | 45 |
| Assertions assorties d'un second document divergent | 13 |
| Assertions vérifiées tenues en réserve, non notées | 16 (`reserve_claims.csv`) |
| Candidates écartées, avec motif | 25 (`dropped_candidates.csv`) |

Répartition par piège : CONTROL 21, STAGE 9, DENOMINATOR 6, MONEY_STAGE 6, GUIDANCE_VS_STATUTE 5, STAGGERED_APPLICATION 4, ENABLING_VS_OBLIGATION 3, SNAPSHOT_AS_TOTAL 3, SELECTION_RULE 3, CONFLICTING_RECORDS 3, PRE_COMMENCEMENT 2, ORDERING_AMBIGUITY 2, STACKING_RULE 2, CROSS_REGISTRY_DOUBLE_COUNT 2, CROSS_JURISDICTION_TRANSFER 1, REVOKED_PROCEDURE 1, CROSS_SCHEME_CONFUSION 1, DATA_REUSE_TERMS 1.

L'objectif était de 75 assertions. 94 candidates ont été rédigées ; 4 ont été écartées faute de preuves suffisantes, et 16 assertions vérifiées ont été tenues en réserve afin qu'aucun piège ni aucune juridiction ne domine l'ensemble noté. Aucune des 75 n'a été rédigée pour atteindre un quota.

Exemples :

- `AVCB-0001` (EU, STAGGERED_APPLICATION, MISLEADING) : « Le règlement européen sur la liberté des médias (règlement (UE) 2024/1083) s'applique dans son intégralité à compter du 8 août 2025. » L'article 29 fixe cette date générale mais prévoit des dates antérieures et postérieures, l'article 20 ne s'appliquant qu'à compter du 8 mai 2027.
- `AVCB-0031` (DK, STAGE, NOT_SUPPORTED) : « Le projet de loi L 70 (2023-2024) est devenu la loi danoise sur la contribution culturelle des services de diffusion en continu. » Le projet L 70 est devenu caduc sans être adopté ; la loi (n° 615 du 11 juin 2024) est issue du projet L 159.
- `AVCB-0019` (NO, GUIDANCE_VS_STATUTE, NOT_SUPPORTED) : selon le communiqué du ministère, l'investissement excédant l'obligation peut être déduit « l'année suivante » ; l'article 2-22 de la loi (LOV-2025-02-28-2) permet de l'imputer sur l'un des deux exercices suivants ou sur les deux.
- `AVCB-0040` (SE, ENABLING_VS_OBLIGATION, NOT_SUPPORTED) : « Le SFS 2026:1903 impose une obligation d'investissement aux services de diffusion en continu en Suède. » Le SFS 2026:1903 modifie le chapitre 3, article 2, de la loi fondamentale sur la liberté d'expression (YGL) ; il s'agit d'une disposition constitutionnelle d'habilitation, et non d'une obligation en soi.
- `AVCB-0071` (COE, CROSS_REGISTRY_DOUBLE_COUNT, MISLEADING) : l'aide du Danish Film Institute et celle d'Eurimages à un même film sont additionnées en un total unique. Ce total omet les aides en couronnes islandaises du Centre islandais du cinéma, mêle l'aide à un coproducteur et l'aide à l'ensemble de la coproduction, et additionne des décisions d'aide, non des versements.

## Prérequis

Python 3.10 à 3.14. Bibliothèque standard uniquement : rien à installer.

## Utilisation

À lancer depuis le dossier qui contient `av_claims_bench/` :

```
python3 -m av_claims_bench validate
python3 -m av_claims_bench stats
python3 -m av_claims_bench baseline
python3 -m av_claims_bench export-jsonl --out out/ --mode open --with-prompt
python3 -m av_claims_bench score predictions.jsonl
```

`validate` contrôle le fichier des assertions : champs obligatoires, valeurs admises, URL en https, dates, longueur des passages (40 mots au plus), règle CONTROL, doublons et motifs révélant des données à caractère personnel. Chaque commande accepte `--data` pour désigner un autre fichier CSV ayant les mêmes colonnes, et `--json` pour une sortie lisible par machine.

`export-jsonl` écrit `items_open.jsonl` ou `items_closed.jsonl` (sans les étiquettes de référence) et `gold.jsonl`. En mode `open`, chaque élément comporte le titre, l'URL et le passage du document, et le modèle juge l'assertion au regard du document. En mode `closed`, il ne reçoit que l'assertion. `--with-prompt` ajoute la consigne complétée tirée de `av_claims_bench/prompts/v1.txt`.

Un fichier de prédictions est un fichier JSONL comportant un objet par assertion :

```
{"claim_id": "AVCB-0001", "verdict": "MISLEADING", "stage": "application_date"}
```

`score` indique l'exactitude, le macro-F1, le taux de faux appui (part des assertions qui ne sont pas `SUPPORTED` mais ont été prédites `SUPPORTED`), l'exactitude du stade, ainsi que les résultats par piège et par juridiction. Une assertion sans prédiction est comptée comme fausse. Les identifiants inconnus, les doublons et les verdicts ou stades inconnus sont rejetés avec le code de sortie 2.

## Références de base

| Référence | Exactitude | Macro-F1 | Taux de faux appui |
|---|---|---|---|
| always_supported | 28,0 % | 0,146 | 100,0 % |
| always_not_supported | 48,0 % | 0,216 | 0,0 % |
| majority | 48,0 % | 0,216 | 0,0 % |
| keyword | 45,3 % | 0,408 | 53,7 % |

La référence par mots-clés se compose de quelques expressions régulières rédigées par l'auteur des données, qui connaissait les étiquettes de référence. Elle constitue un seuil à dépasser, non un résultat en aveugle.

## Tests

```
python3 -m unittest discover -s tests -t .
```

130 tests : lignes synthétiques pour le schéma, le calcul des scores, les références de base, l'export et la ligne de commande ; contrôles sur les données livrées (75 lignes, identifiants consécutifs, présence de chaque piège nommé, concordance entre les extraits et les assertions qui les citent) ; contrôles d'hygiène (absence de fichier LICENSE, bibliothèque standard uniquement, absence de chemins locaux).

## Limites

- Un seul annotateur. Une seconde lecture d'au moins 20 % des assertions est prévue et n'a pas encore été effectuée.
- Les documents ont été lus une fois, le 18 décembre 2026. Les lois, les budgets et les pages des fonds évoluent ; l'étiquette de référence vaut pour le document tel qu'il a été lu à cette date.
- Le paquet n'effectue aucun appel réseau, et aucune vérification HTTP directe des URL n'a été faite depuis la machine de construction. Les 17 pages lues pour la présente version l'ont été au moyen d'un service de lecture web qui renvoie une copie enregistrée ; `copy_date` en indique la date (la plus ancienne est du 28 novembre 2026). Les 58 autres assertions reposent sur des documents lus pour les deux travaux antérieurs, comme l'indiquent `read_path` et `read_note`.
- 39 assertions reposent sur un champ relevé (chiffre ou date noté à partir du document), et non sur une citation littérale. `passage_kind` le précise.
- 75 assertions suffisent à montrer si un modèle confond les stades juridiques et financiers ; elles ne suffisent pas à départager avec assurance des modèles proches.

Voir [docs/DATA_CARD.fr.md](docs/DATA_CARD.fr.md) pour les sources, les champs et la liste complète des limites.

## Citation

Voir [CITATION.cff](CITATION.cff).
