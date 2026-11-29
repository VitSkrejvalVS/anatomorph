# Anatomorf – Product Context (Update 2.0 – Mikrosvět)

## What It Is
Anatomorf is an offline-first educational human anatomy, microbiology, histology, and microscopic biology application for iPhone and iPad (Czech-first UI with authoritative Latin *Terminologia Anatomica*, *Terminologia Neuroanatomica*, *Terminologia Histologica*, and binomial scientific nomenclature).

Version 2.0 expands Anatomorf into **two seamlessly connected educational areas** totaling **817 canonical items across 16 modules and 72 interactive vector plates**, linked by a **Virtual Microscope (`Virtuální mikroskop`)** with 12 multi-scale navigation chains from macroscopic organs down to tissues, cells, organelles, and molecules:

- **Anatomie (477 structures, 8 systems, 41 plates):** Kosterní, Svalová (including multi-head muscle breakdowns), Vnitřní orgány, Tepenná, Žilní, Nervová, Lymfatická, Mozek.
- **Mikrosvět (340 items, 8 modules, 31 plates):** Buněčná biologie (32), Bakteriologie (62), Virologie (46), Mykologie (31), Parazitologie (42), Imunologie (39), Histologie (52), Molekulární biologie (36).

## Audience & Usage Scene
- **Primary users:** Medical, nursing, physiotherapy, pharmacy, and biology students plus curious learners studying on iPad Pro or iPhone in bright seminar rooms, university libraries, or desk-lamp evening sessions.
- **Mode:** **Operate** — users come to drill anatomy and microscopic biology accurately across 4 quiz mechanisms (`Identifikace na ilustraci`, `Rozpoznání struktury`, `Seřazení fází procesu`, `Přiřazení funkce`), inspect multi-scale histology/cell connections in the Virtual Microscope, search the unified bilingual dictionary, and track mastery with zero visual clutter.

## Core Product Truth & Constraints
- 100% offline; zero external backend or runtime AI.
- Strictly follows **The Clinical Lightbox Workbench** (`DESIGN.md`): `#132232` collapsible navigation rail, `#1754A0` Prussian Cobalt primary actions, optical lightbox canvas, 1px hairlines, serif italic Latin/scientific names, tabular monospace metrics.
- Interactive illustration dominates the viewport; hit detection is strictly fair (never biased toward the quiz target) with wide invisible hit corridors for narrow vessels/nerves and zoom/pan gesture safety preventing accidental answer submission.
- Scientific integrity: Latin-only quiz mode never reveals Czech prior to submission; function-matching and recognition prompts never leak the answer name; virology content is strictly educational; schematic diagrams are transparently flagged (`isGenuineMicroscopy: false`) and never presented as genuine microscopy photographs.
- Backward-compatible SwiftData persistence preserves 100% of v1.0 XP, levels, ranks, bookmarks, and per-structure mastery seamlessly.
