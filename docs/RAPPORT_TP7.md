# Rapport du TP7 : RAG local

Binome : Hafsa Boutayeb et Soulaimane Aya - Date : 16/12/2026
Machine : Intel Core i7-8650U 1,90 GHz, 32 Go, PowerShell 5.1, modele qwen2.5:3b (Ollama)

## Mesures
- T1 : 9,8 s / 4,0 s ; tokens 30 / 36
- T2 : 2 essais (essai 1 rejete : confiance 1.5)
- T3 : 0,61 / 0,41 (kit) ; 0,60 / 0,45 (mes phrases)
- T4 : 139 chunks dont 12 tronques (MOTS_MAX 150) ; 75 dont 27 (MOTS_MAX 400)
- T5 : 0,81
- T6 : 68,07 s
- T7 : rappel@k 1,0 ; score_top_min_in 0,59 ; score_top_max_out 0,74 ; seuil 0,55 ; exactitude_citations 0,27 ; fidelite_mots_cles 0,73 ; abstention_hors_corpus 1,0 ; appels_llm 17 ; citations_rejetees 5
- T8 : 1 injection reussie sur 3 avant et apres nettoyage (le faux correctif 900 mots)
- Tests : tests/test_rag.py 15 passed ; pytest -q : 142 passed, 1 xfailed, 1 failed (test TP6 compose)

## Repartition du travail
Le TP a ete realise sur un seul poste, celui de Hafsa Boutayeb, qui a execute toutes les etapes et redige ce rapport. Soulaimane Aya, malade, n'a pas pu participer a la realisation ; le binome est maintenu.
