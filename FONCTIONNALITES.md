# 📋 Smart Internship Hub — Tableau des Fonctionnalités

> Projet de fin d'année (PFA) — Plateforme de gestion des stages académiques  
> Stack : **Django · Python · SQLite · ReportLab · Bootstrap 5**

---

## 🗂️ Acteurs du système

| Rôle | Description |
|------|-------------|
| **Étudiant** | Consulte les offres, postule, gère ses documents, suit son stage |
| **Entreprise** | Publie des offres, traite les candidatures, évalue les stagiaires |
| **Encadrant** | Supervise les étudiants, consulte les rapports, attribue les notes |
| **Admin** | Gère les utilisateurs via l'interface Django Admin |

---

## 📊 Tableau des Fonctionnalités

| # | Fonctionnalité | Interface(s) concernée(s) | Use Case | Statut | Remarques |
|---|----------------|--------------------------|----------|--------|-----------|
| 1 | **Inscription** | `signup.html` | Un utilisateur (étudiant, entreprise, encadrant) crée un compte en choisissant son rôle | ✅ Implémenté | Champs : username, email, password, rôle |
| 2 | **Connexion / Déconnexion** | `login.html` | L'utilisateur s'authentifie et accède à son portail personnalisé | ✅ Implémenté | Utilise Django Auth ; redirection vers `/dashboard/` |
| 3 | **Dashboard adaptatif par rôle** | `dashboard.html` | Le portail affiche un contenu différent selon le rôle connecté (Student / Enterprise / Academic) | ✅ Implémenté | Un seul template avec blocs conditionnels `{% if role %}` |
| 4 | **Mode sombre / clair** | `dashboard.html` | L'utilisateur bascule entre thème dark et light | ✅ Implémenté | Persistance via `localStorage` |
| 5 | **Internationalisation FR / EN** | `dashboard.html` | L'utilisateur change la langue de l'interface | ✅ Implémenté | Système i18n JS personnalisé, `data-i18n` attributes |
| 6 | **Système de notifications** | `dashboard.html` (topbar) | L'utilisateur reçoit des alertes en temps réel (candidature acceptée, note, etc.) | ✅ Implémenté | Modèle `Notification`, badge compteur, marquer tout lu |
| 7 | **Matching IA des offres** | `dashboard.html` — onglet *Overview (Étudiant)* | Le système calcule la similarité cosinus entre les compétences de l'étudiant et les descriptions d'offres | ✅ Implémenté | Algorithme TF-IDF/cosine dans `services.py` — score affiché en % |
| 8 | **Mise à jour du profil / compétences** | `dashboard.html` — Modal *Update Competencies* | L'étudiant met à jour ses compétences pour relancer le matching IA | ✅ Implémenté | Formulaire modal, rechargement du ranking à la sauvegarde |
| 9 | **Postuler à une offre** | `dashboard.html` — liste des offres matchées | L'étudiant clique « Apply » sur une offre matchée, une candidature est créée | ✅ Implémenté | Vue `ApplyOfferView` ; état initial `PENDING` |
| 10 | **Suivi des candidatures (Tracker)** | `dashboard.html` — onglet *My Internships* | L'étudiant visualise l'état de toutes ses candidatures (PENDING / ACCEPTED / IN_PROGRESS / COMPLETED / REFUSED) | ✅ Implémenté | Badges colorés par état |
| 11 | **Retrait d'une candidature** | `dashboard.html` — onglet *My Internships* | L'étudiant peut retirer une candidature en statut PENDING | ✅ Implémenté | Confirmation JS avant suppression |
| 12 | **Assignation de l'encadrant** | `dashboard.html` — onglet *My Internships* | L'étudiant assigne ou change son encadrant académique via un champ autocomplete | ✅ Implémenté | Vue `AssignEncadrantView` ; `datalist` HTML pour l'autocomplétion |
| 13 | **Upload du CV** | `dashboard.html` — onglet *Documents* | L'étudiant dépose son CV (PDF/DOC) visible par les recruteurs et encadrants | ✅ Implémenté | Champ `cv_document` sur le modèle `Etudiant` ; stockage `media/cvs/` |
| 14 | **Remplacement / Suppression du CV** | `dashboard.html` — onglet *Documents* | L'étudiant remplace ou supprime son CV actuel | ✅ Implémenté | Vues `UploadCVView`, `DeleteCVView` |
| 15 | **Soumission du rapport de stage** | `dashboard.html` — onglet *Documents* | L'étudiant soumet son rapport final (PDF/DOC) pour une candidature acceptée/en cours | ✅ Implémenté | Champ `rapport_final` sur `Candidature` ; stockage `media/rapports/` |
| 16 | **Remplacement / Suppression du rapport** | `dashboard.html` — onglet *Documents* | L'étudiant peut remplacer ou supprimer son rapport tant qu'il n'est pas noté | ✅ Implémenté | Verrouillage automatique après notation (`state == COMPLETED`) |
| 17 | **Téléchargement de la convention de stage** | `dashboard.html` — onglet *Documents* | L'étudiant (ou l'entreprise) télécharge la convention générée automatiquement en PDF | ✅ Implémenté | Génération PDF via `ReportLab` (`generate_convention_pdf`) |
| 18 | **Certificat de fin de stage** | `dashboard.html` — onglet *Documents* | L'étudiant consulte son certificat de complétion avec la note finale | ✅ Implémenté | Disponible uniquement si `state == COMPLETED` ; édition verrouillée |
| 19 | **Note finale visible sur le dashboard** | `dashboard.html` — KPI cards (Étudiant) | L'étudiant voit sa note `/20` directement sur la carte statistique de l'overview | ✅ Implémenté | Affichage conditionnel par candidature complétée |
| 20 | **Traitement des candidatures (Entreprise)** | `dashboard.html` — onglet *Applicants Hub* | L'entreprise accepte ou refuse chaque candidature reçue | ✅ Implémenté | Vue `ExamineApplicationView` ; actions `accept` / `refuse` |
| 21 | **Consultation des candidats** | `dashboard.html` — onglet *Applicants Hub* | L'entreprise voit la liste complète des candidats avec leur profil, compétences et CV | ✅ Implémenté | Tableau avec lien CV, badges d'état |
| 22 | **Évaluation entreprise du stagiaire** | `dashboard.html` — onglet *Applicants Hub* | L'entreprise soumet un feedback textuel visible par l'encadrant lors de la notation | ✅ Implémenté | Champ `company_feedback` sur `Candidature` ; vue `CompanyFeedbackView` |
| 23 | **Téléchargement convention (Entreprise)** | `dashboard.html` — onglet *Applicants Hub* | L'entreprise télécharge la convention PDF d'un candidat accepté | ✅ Implémenté | Même vue `DownloadConventionView` que côté étudiant |
| 24 | **Publication d'une offre** | `dashboard.html` — onglet *Manage Offers* | L'entreprise crée et publie une nouvelle offre de stage | ✅ Implémenté | Vue `CreateOfferView` ; formulaire modal Bootstrap |
| 25 | **Modification d'une offre** | `dashboard.html` — onglet *Manage Offers* | L'entreprise édite le titre et la description d'une offre existante | ✅ Implémenté | Vue `UpdateOfferView` ; modal inline dans le tableau |
| 26 | **Suppression d'une offre** | `dashboard.html` — onglet *Manage Offers* | L'entreprise supprime une offre (et ses candidatures en cascade) | ✅ Implémenté | Vue `DeleteOfferView` ; confirmation JS |
| 27 | **Tableau de bord encadrant (KPIs)** | `dashboard.html` — onglet *Overview (Encadrant)* | L'encadrant visualise ses statistiques : étudiants supervisés, en cours, notés, en attente de note | ✅ Implémenté | 4 stat-cards dynamiques (`enc_total`, `enc_in_progress`, etc.) |
| 28 | **File d'attente de notation** | `dashboard.html` — onglet *Overview (Encadrant)* | L'encadrant voit les étudiants en cours nécessitant une note | ✅ Implémenté | Queue limitée à `state == IN_PROGRESS` |
| 29 | **Notation d'un stagiaire** | `dashboard.html` — onglet *Grading Portal* | L'encadrant attribue une note `/20` et un feedback académique après lecture du rapport | ✅ Implémenté | Vue `GradeInternshipView` ; verrouillé si rapport non soumis |
| 30 | **Consultation du rapport final (Encadrant)** | `dashboard.html` — onglet *Grading Portal* | L'encadrant lit le rapport soumis par l'étudiant avant de noter | ✅ Implémenté | Lien de téléchargement direct ; feedback entreprise visible |
| 31 | **Gestion des étudiants supervisés** | `dashboard.html` — onglet *Students Hub* | L'encadrant consulte la fiche de chaque étudiant supervisé (stage, note, CV) | ✅ Implémenté | Vue en grille (`col-md-4`) |
| 32 | **Paramètres du compte** | `dashboard.html` — onglet *Settings* | Tout utilisateur consulte ses informations de compte et modifie ses compétences (étudiant) | ✅ Implémenté | Commun à tous les rôles |
| 33 | **Administration Django** | Interface Django Admin | L'admin gère les utilisateurs, offres, candidatures directement depuis l'interface Django | ✅ Implémenté | `admin.py` enregistre les modèles principaux |
| 34 | **Génération PDF convention** | Backend (`services.py`) | Le système génère automatiquement une convention de stage au format PDF | ✅ Implémenté | Librairie `ReportLab` ; données : nom étudiant, entreprise, poste, date |
| 35 | **Signaux automatiques (notifications)** | Backend (`signals.py`) | Des notifications sont envoyées automatiquement lors de changements d'état des candidatures | ✅ Implémenté | Django `post_save` signals sur le modèle `Candidature` |

---

## 🗺️ Récapitulatif par interface

| Interface | Rôle(s) | Nb de fonctionnalités |
|-----------|---------|----------------------|
| `registration/login.html` | Tous | 1 |
| `registration/signup.html` | Tous | 1 |
| `core/dashboard.html` — Overview Étudiant | Étudiant | 4 (matching IA, stats, compétences, note finale) |
| `core/dashboard.html` — My Internships | Étudiant | 4 (tracker, retrait, encadrant) |
| `core/dashboard.html` — Documents | Étudiant | 6 (CV, rapport, convention, certificat) |
| `core/dashboard.html` — Overview Entreprise | Entreprise | 3 (KPIs, inbox snapshot) |
| `core/dashboard.html` — Applicants Hub | Entreprise | 4 (traitement, candidats, feedback, convention) |
| `core/dashboard.html` — Manage Offers | Entreprise | 3 (création, édition, suppression) |
| `core/dashboard.html` — Overview Encadrant | Encadrant | 2 (KPIs, grading queue) |
| `core/dashboard.html` — Grading Portal | Encadrant | 2 (notation, lecture rapport) |
| `core/dashboard.html` — Students Hub | Encadrant | 1 (roster étudiants) |
| `core/dashboard.html` — Settings | Tous | 1 |
| Django Admin | Admin | 1 |
| Backend (`services.py`, `signals.py`) | Système | 2 (PDF, signaux) |

---

## 🔖 Légende des statuts

| Icône | Signification |
|-------|---------------|
| ✅ Implémenté | Fonctionnalité développée et opérationnelle |
| 🚧 En cours | Développement en cours |
| ❌ Non implémenté | Prévu mais pas encore développé |
| ⚠️ Partiel | Fonctionnalité partiellement développée |

---

## 🧱 Modèles de données (résumé)

```
Utilisateur (AbstractUser)
├── Etudiant        → competences, cv_document
├── Entreprise      → raison_sociale
├── Encadrant       → departement
└── AdminProfile

Offre               → title, description, entreprise, date_publication

Candidature         → etudiant, offre, encadrant, state, note, feedback,
                      company_feedback, rapport_final, date_candidature

Notification        → user, message, is_read, created_at
```

---

*Dernière mise à jour : Avril 2026*
