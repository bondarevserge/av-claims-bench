# Fiche descriptive des données : av-claims-bench 0.1.0

Version anglaise : [DATA_CARD.md](DATA_CARD.md).

## Finalité

Les données évaluent une seule compétence : lire un document primaire relatif au droit de l'audiovisuel ou aux aides publiques au cinéma et dire ce qu'il établit et ce qu'il n'établit pas. Elles sont conçues pour évaluer des modèles de langue et pour former les personnes qui rendent compte de ces documents ou conseillent sur leur base. Il ne s'agit pas d'une base de données juridique, et une étiquette de référence ne constitue pas un avis juridique.

## Champ

Pays nordiques et baltes (Danemark, Estonie, Finlande, Islande, Lettonie, Lituanie, Norvège, Suède), Union européenne, fonds de coproduction du Conseil de l'Europe (Eurimages) et un fonds nordique. Lois, règlements, publications aux journaux officiels, dossiers parlementaires, lignes budgétaires, listes de décisions des fonds, pages des agences et conditions d'utilisation des registres. Les documents ont été lus le 18 décembre 2026.

Hors champ dans la présente version : la France, le Royaume-Uni, l'Allemagne et les États-Unis (les exemples commentés relatifs à ces marchés figurent dans `dropped_candidates.csv`), les données de recettes et d'entrées en salle, et toute assertion concernant une personne privée.

## Fichiers

| Fichier | Lignes | Usage |
|---|---|---|
| `av_claims_bench/data/claims.csv` | 75 | Le banc d'essai noté, identifiants `AVCB-0001` à `AVCB-0075`. |
| `av_claims_bench/data/reserve_claims.csv` | 16 | Assertions vérifiées selon les mêmes critères, tenues en réserve afin qu'aucun piège ni aucune juridiction ne domine ; identifiants `AVCB-R001` à `AVCB-R016`. Non notées. |
| `av_claims_bench/data/dropped_candidates.csv` | 25 | 4 candidates rédigées pour la présente version et écartées faute de preuves suffisantes, et les 21 exemples commentés antérieurs, chacun avec sa décision et son motif. |
| `docs/evidence/web_reader_2026-12-18.txt` | | Les extraits renvoyés par le service de lecture web pour les 17 pages lues pour la présente version, avec la date de leur copie. |

## Champs

| Champ | Contenu |
|---|---|
| `claim_id` | Identifiant stable. |
| `jurisdiction` | EU, COE, NORDIC, FI, SE, NO, DK, IS, EE, LV ou LT. |
| `trap_type` | La confusion que l'assertion met à l'épreuve (voir ci-dessous). Les assertions `CONTROL` sont exactes et vérifient qu'un modèle ne rejette pas tout. |
| `claim_text` | L'assertion, en anglais, telle qu'un modèle ou un rapport pourrait la formuler. |
| `gold_verdict` | SUPPORTED, NOT_SUPPORTED ou MISLEADING. |
| `gold_stage` | Le stade juridique ou financier attesté par le document (bill, lapsed_bill, proposed, adopted_not_in_force, enacted, in_force, application_date, transposition_deadline, transposed_option, press_release, budget_bill, budget_appropriation, applied_amount, award_decision, paid, dormant, terms_of_use). |
| `gold_answer` | Une ou deux phrases indiquant ce que le document établit. |
| `does_not_establish` | Le cas échéant, ce que le document ne permet pas de savoir (renseigné pour 36 assertions). |
| `source_url` | Le document, en https uniquement. |
| `source_title`, `source_kind` | Le titre du document et sa nature (national_statute, parliament_record, fund_decision_list, etc.). |
| `source_passage` | Un court passage (40 mots au plus) ou le champ relevé sur lequel repose le verdict, dans la langue du document. |
| `passage_kind` | `verbatim` (36 assertions) ou `recorded_field` (39 assertions) : chiffre, date ou mention relevé dans le document plutôt que cité. |
| `source_language` | en, no, da, sv, fi, is, et, lv ou lt. |
| `date_read` | 2026-12-18 pour toutes les assertions. |
| `read_path` | Mode de lecture du document : `this_build_web_reader` (17), `law_routes_rc2` (19) ou `prod_research_r2` (39). |
| `read_note` | Une ligne sur la lecture. |
| `copy_date` | Pour `this_build_web_reader`, la date de la copie renvoyée par le service. |
| `conflicting_source_url`, `conflicting_passage` | Un second document qui dit autre chose, lorsque le piège en dépend (13 assertions). |
| `notes` | Toute autre information utile au lecteur. |

## Verdicts

- `SUPPORTED` : le document établit l'assertion telle qu'elle est formulée.
- `NOT_SUPPORTED` : le document contredit l'assertion, ou ne l'établit pas.
- `MISLEADING` : un chiffre, une date ou une règle de l'assertion figure bien dans le document, mais l'assertion lui attribue un stade juridique, un stade financier, une assiette ou une portée erronés.

La frontière entre NOT_SUPPORTED et MISLEADING est la plus susceptible de désaccord. Règle appliquée : si le chiffre, la date ou la règle de l'assertion se trouve dans le document et que l'erreur porte sur ce qu'on lui fait dire, le verdict est MISLEADING ; si le document dit autre chose ou ne dit rien, NOT_SUPPORTED.

## Pièges

| Piège | Assertions | Nature de l'erreur |
|---|---|---|
| CONTROL | 21 | Aucune : l'assertion est exacte. |
| STAGE | 8 | Un projet de loi, un projet devenu caduc ou un acte adopté est traité comme une loi en vigueur, ou inversement. |
| DENOMINATOR | 6 | Un taux ou un montant sans son assiette, son plafond ou sa période. |
| MONEY_STAGE | 6 | Budget, montant demandé, décision d'aide et versement sont confondus. |
| GUIDANCE_VS_STATUTE | 5 | Un communiqué, une foire aux questions ou une page d'orientation est lu comme le texte contraignant. |
| STAGGERED_APPLICATION | 4 | Un acte présenté comme applicable dans son intégralité à une date unique alors que ses articles s'appliquent à des dates différentes. |
| ENABLING_VS_OBLIGATION | 3 | Une disposition qui permet d'instituer une obligation est lue comme l'instituant. |
| SNAPSHOT_AS_TOTAL | 3 | Un chiffre partiel ou relatif à un seul appel est présenté comme un total annuel. |
| SELECTION_RULE | 3 | Le mode de classement ou d'ordre de traitement des demandes est mal décrit. |
| CONFLICTING_RECORDS | 3 | Deux documents officiels donnent des chiffres ou des références différents. |
| PRE_COMMENCEMENT | 2 | Un acte adopté est présenté comme en vigueur avant sa date d'entrée en vigueur. |
| ORDERING_AMBIGUITY | 2 | Une disposition dont le texte laisse ouvert l'ordre des conditions est lue d'une seule manière, comme si la question était tranchée. |
| STACKING_RULE | 2 | Les règles de cumul des aides publiques sont mal décrites. |
| CROSS_REGISTRY_DOUBLE_COUNT | 2 | Les mentions d'un même film dans les registres de plusieurs fonds sont additionnées comme si elles étaient comparables. |
| CROSS_JURISDICTION_TRANSFER | 1 | Une règle du droit d'un pays est transposée à celui d'un autre. |
| UNSUPPORTED_SEED | 1 | Une date issue de données d'amorçage antérieures, qu'aucun document lu ne confirme. |
| REVOKED_PROCEDURE | 1 | Une procédure parlementaire révoquée est présentée comme applicable. |
| CROSS_SCHEME_CONFUSION | 1 | Les conditions d'un dispositif d'aide sont attribuées à un autre. |
| DATA_REUSE_TERMS | 1 | Les conditions d'utilisation d'un registre sont lues comme une licence de données ouvertes. |

## Élaboration des assertions

1. Les candidates proviennent uniquement de documents déjà lus : les 21 exemples commentés, les documents lus pour nordic-baltic-law-routes 0.3.0 et les documents collectés le 18 décembre 2026 pour l'étude sur les incitations à la production dans les pays nordiques et baltes (deuxième série). Les résumés produits par des modèles, les valeurs d'amorçage et les lignes dépourvues de source n'ont pas servi de sources.
2. 94 assertions candidates ont été rédigées. Un script a vérifié que chaque URL et chaque passage figurent dans ces documents ; tout passage non retrouvé a été réécrit à partir du document, ou la candidate a été écartée.
3. Chaque étiquette de référence a ensuite fait l'objet d'une relecture critique. Celle-ci a modifié deux stades de référence, un type de piège, une réponse de référence, deux passages de documents divergents et un mode de lecture, et a ajouté une assertion (AVCB-0047).
4. 4 candidates ont été écartées faute de preuves suffisantes (passage tiré de plusieurs documents sous une seule URL, assertion d'absence que la page lue ne permettait pas d'étayer, URL consignée sous la seule forme d'un nom d'hôte). 16 assertions vérifiées ont été tenues en réserve par souci d'équilibre. Les 75 restantes constituent le banc d'essai.
5. Sur les 21 exemples commentés, 3 ont été reconstruits à partir des documents sous-jacents (AVCB-0012 à 0014, 0019 à 0020 et 0054 à 0055), 1 a été écarté faute d'URL ou de passage consigné, et 17 sortent du champ de la présente version.

Aucune assertion ne nomme une personne privée ni une entreprise ; les entités citées sont des autorités publiques, des fonds publics et des parlements, et les titres de films et noms de dispositifs sont repris tels qu'ils figurent dans les documents. Le validateur rejette les adresses électroniques, les numéros de téléphone, les codes d'identification personnels et les textes en cyrillique.

## Limites

- Un seul annotateur a étiqueté l'ensemble des assertions. Une seconde lecture d'au moins 20 % des assertions, avec un taux d'accord publié par piège, est prévue pour la prochaine version.
- Les étiquettes de référence valent pour les documents tels qu'ils ont été lus le 18 décembre 2026. Plusieurs documents étaient sur le point d'évoluer : la loi finlandaise 1230/2026 n'était pas encore entrée en vigueur, le SFS 2026:1903 suédois n'était pas encore en vigueur, et la loi norvégienne Lovvedtak 2 (2026-2027) n'avait pas reçu la sanction royale dans les documents lus.
- Aucune vérification HTTP directe n'a été effectuée depuis la machine de construction ; le paquet n'effectue aucun appel réseau. Les pages lues pour la présente version l'ont été au moyen d'un service de lecture web qui renvoie une copie enregistrée (`copy_date`). Les documents des deux travaux antérieurs ont été lus de la même manière ou collectés pour ces travaux ; pour quelques documents de l'Union, seule la forme de l'URL y avait été contrôlée.
- 39 assertions reposent sur des champs relevés et non sur des citations : le lecteur doit ouvrir le document pour voir le chiffre dans son contexte.
- La référence par mots-clés a été rédigée par la personne qui a établi les étiquettes de référence. Elle fixe un seuil, non une comparaison équitable.
- 75 assertions, dont plusieurs pièges représentés par une ou deux assertions seulement, montrent si un modèle commet un type d'erreur ; elles ne permettent ni un classement fin des modèles ni des conclusions par piège.
- Travaux connexes : le jeu de données GPS-Bench AI-bills (https://huggingface.co/datasets/GPS-bench/gps-bench-ai-bills) étiquette déjà les stades législatifs de projets de loi relatifs à l'intelligence artificielle. Ce jeu de données a été repéré lors de recherches antérieures du laboratoire et n'a pas été relu pour la présente version. L'apport du présent banc d'essai porte sur les stades financiers, les assiettes, l'opposition entre orientations administratives et loi, et les documents divergents dans le financement de l'audiovisuel.

## Statut

Version 0.1.0. Publié sous licence MIT (code, `LICENSE`) et CC-BY-4.0 (assertions annotées et documentation, `LICENSE-DATA`).
