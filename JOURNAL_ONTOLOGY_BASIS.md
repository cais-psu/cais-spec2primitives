# Ontology basis for the journal paper

Status: recorded on 2026-12-20. The author named the basis and made the three decisions below. Everything from "What the basis is" onward is what Claude found by reading the repository that day. None of that is a decision, and nothing here is implemented.

This note belongs to the journal paper, [Ontology-Guided Agentic AI for Dynamic Primitive Composition in Multi-Agent Manufacturing Systems](JOURNAL_PAPER_SCOPE.md).

Since 2026-12-22 the conference paper has the ontology too (decided by the author; see [CONFERENCE_PAPER_SCOPE.md](CONFERENCE_PAPER_SCOPE.md), "Decisions (2026-12-22)"). The author said that day that the ontology should follow the repository below for runtime data. This note has not been rewritten for the conference paper.

## Decisions (2026-12-20)

Stated by the author in a chat session with Claude.

- **Basis.** The ontology and its use at runtime build on the SharedAgentKnowledgeBase repository, <https://github.com/jxl567/SharedAgentKnowledgeBase/>. In the author's words, "the basis for the runtime framework would be" that repository.
- **Template queries, not model-written SPARQL.** "so i wont do model written sparql". The framework has one common product–process–resource (PPR) model, and template queries that follow it. A template query is a SPARQL query written by a person, with a placeholder for the thing asked about. The LLM picks a template and supplies the value. A template names no product.
- **The ontology records runtime data.** "ontology should be able to cover all the things during runtime as well. it should record runtime data".

The reason for templates is a pilot run on 2026-12-20, with 93 answers per model and method. GPT-4o was right on 2 of 93 when it wrote its own SPARQL and on 80 of 93 with three templates. A stronger model was equally accurate both ways, and used about five times the tokens when it wrote its own SPARQL. The pilot is in a folder outside this repository and is not in git.

## What the basis is

Read on 2026-12-20 at commit `78b59f5` (dated 2024-05-28). The repository is public. Its licence is MIT, copyright 2022 Leander Pfeiffer. Its README states the goal as "feed online data back into ontology to enable learning based on this data". It names no publication.

| Part | What it holds |
| --- | --- |
| Ontology | `app/api/onto.owl`, namespace `http://PAonto.com`. 45 named classes, 26 relations, 24 number or text properties, 141 individuals. |
| Queries | 46 `.sparql` files with placeholders in angle brackets. 30 read facts and 16 change them. 11 are named `check…`; they run before a change and return an error message. |
| Access | A web API (FastAPI) that product agents and resource agents call. See its `docs/documentation.md`. |
| Store | Stardog, through `pystardog` 0.11.0. Also `Owlready2` 0.36 and `fastapi` 0.75.0. |
| Case | Semiconductor steps: lithography, diffusion, ion implantation, buffering, handling. |
| Planning | A genetic algorithm and a mixed-integer program under `app/api/optimization/`. Not read in detail. |

## How this project's ontology file relates to it

[spec2primitives_ppr_tbox.owl](references/ontology/spec2primitives_ppr_tbox.owl) uses the same namespace and shares its core with the basis.

| | Terms |
| --- | --- |
| Classes in both (7 of this project's 12) | `capability`, `feature`, `process`, `processExecution`, `product`, `resource`, `specification` |
| Relations in both (6 of this project's 12) | `capableOf`, `defines`, `hasProcessExecution`, `realizes`, `runsOnResource`, `runsProcess` |
| Only in this project's file | `Part`, `Assembly`, `AssemblyFeature`, `AssemblyFeatureAssociation`, `state`; `hasPart`, `hasAssemblyFeature`, `hasAssemblyFeatureAssociation`, `relatesAssemblyFeature`, `hascurrentstate`, `hasdesiredstate` |
| Only in the basis | The runtime terms and the numbers listed in the next section, and the classes of its semiconductor case |

## What the journal paper can reuse

| Need | Term or pattern in the basis |
| --- | --- |
| A record of each execution | `processExecution` with `hasStatus` (`proposed`, `planned`, `running`, then `successful` or `errored`), `plannedStartTime`, `plannedEndTime`, `realStartTime`, `realEndTime`, `hasErrorMessage` |
| The result of an execution | `performance` with `costs`, `duration`, `emissions`, `quality`; `expectedPerformance` and `realPerformance` |
| A resource that goes down, comes back or is added | `isActive`, and the queries `activateRA`, `deactivateRA`, `addRA` |
| Order and conflicts between features | `fprecedes`, `frequires`, `fconflicts` |
| Places | `location` with `xCoordinate`, `yCoordinate`, `zCoordinate`; `hasLocation`; `neighbours` |
| A check before a change | The `check…` queries: each returns the reasons a change is not allowed, and the change is made only if there are none |

Only 8 of the 26 relations declare what they link. `precedes` and `requires` are among those that do not, and what they link was not checked.

## What the basis does not have

- Parts, assemblies and a current and desired state. These are in this project's file.
- Numbers for matching: the value a requirement asks for, a resource's limits, a robot's reach.
- Execution per resource primitive. It records an execution per process.
- An LLM, and a human.

## Points to settle before reuse

These are Claude's observations from reading the code. It was not run.

1. **The store.** Stardog is a separate server, and the package versions are from 2022. The pilot ran queries of the same kind inside Python with `rdflib`. Whether the 46 query files run there unchanged is untested.
2. **Values are put into queries as plain text** (`app/api/tools/createQuery.py`). That is safe for agent names the code supplies. It is not safe once an LLM or a person supplies the value.
3. **A status is free text, and one is spelled two ways.** Success is written as `successful`. Seven query files and `raAutomata.py` look for `successfull`. As read, those lookups would not match. Making each status an ontology term, as this project's `state` class allows, would let the ontology reject a misspelling.
4. **Product types are classes.** Lithography is a class, and order and conflicts are stored as class restrictions. A new product then adds classes, not only data. The decision above, that a template names no product, has to be reconciled with this.
5. **The publication to cite is not known.** The repository names none.
6. **Licence.** MIT allows reuse; a copied file keeps its copyright notice.

## What this means for ontology construction

Claude's reading, to be confirmed by the author.

- **In the basis a person fills the ontology.** Tables in a spreadsheet are exported as CSV files and converted to OWL (`app/ontologyBuilder/buildOntologyFromCSV.py`). One query then checks the result for conflicts between features (`app/api/initialisation/featConsistency.sparql`).
- **In this paper an LLM fills it from the manuals.** Study 1 in the [scope](JOURNAL_PAPER_SCOPE.md) asks how accurately. The classes and relations are not constructed: they come from the basis, with the additions listed under "What the basis does not have". What is constructed for a new product is its data.
- **The scope's position on novelty is unchanged.** Construction is a supporting step. Because query files with checks are existing work in the basis, the paper cites it and states what is added on top.
