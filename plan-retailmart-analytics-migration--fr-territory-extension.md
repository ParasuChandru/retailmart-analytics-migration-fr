# Plan: RetailMart Analytics Migration — FR Territory Extension

## Phase 1: Project Scaffolding
- [-] **1.1** — Create project directory structure (configs, pipelines, docs, tests) `[S]`
- [x] **1.2** — Scaffold base DLT pipeline definitions for all 3 bronze→silver→gold jobs `[M]`
- [x] **1.3** — Create FR territory override DLT pipelines (territory override pattern) `[M]`
- [x] **1.4** — Generate audit reference table DLT `[S]`

## Phase 2: Terraform / Infrastructure-as-Code
- [x] **2.1** — Create Unity Catalog metastore / catalog / schema resources `[M]`
- [x] **2.2** — Create Delta Live Tables pipeline resources (base + FR override) `[M]`
- [x] **2.3** — Create ADLS Gen2 folder/ACL configuration `[S]`

## Phase 3: Documentation & Artifacts
- [x] **3.1** — Data lineage and mapping document `[L]`
- [x] **3.2** — Market-specific rules: FR VAT/tax/origin filters `[L]`
- [x] **3.3** — User stories with acceptance criteria `[M]`
- [x] **3.4** — Test case suite `[L]`

## Phase 4: Git & GitHub
- [-] **4.1** — Initialize git repo, create GitHub repo, commit & push `[M]`
