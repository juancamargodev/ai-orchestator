"""
artifacts.py — Escribe los entregables de cada agente en disco.

output/
  01_requirements/
    requirements.md           ← RF con criterios Gherkin, RNF categorizados, fuera de alcance
  02_design/
    design.md                 ← Flujos por RF, pantallas detalladas, wireframes, prompt Figma
  03_architecture/
    architecture.md           ← Stack, C4, decisiones
    diagram.md                ← Diagrama Mermaid (del agente, no autogenerado)
    db_schema.md              ← Tablas, campos, relaciones
    api_contract.md           ← Endpoints con método, ruta, auth, request/response
  04_scrum/
    backlog.md
  05_spec/
    overview.md
    development.md
    testing.md
    openspec/
      project.md              ← Contexto global para OpenSpec
      specs/{domain}/spec.md  ← Una spec por dominio funcional
"""

import os
import json
from datetime import datetime
from contracts.state_contract import (
    RequirementsState, DesignState, ArchitectureState,
    ScrumState, SpecState, DevelopmentState, ReviewState, SDLCState, BootstrapState
)

OUTPUT_DIR = "output"


def _write(path: str, content: str):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"   📁 {path}")


def _ts():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


# ─────────────────────────────────────────────
# 01 REQUIREMENTS
# ─────────────────────────────────────────────
def write_requirements(req: RequirementsState, raw_functional=None,
                       raw_non_functional=None, out_of_scope=None):
    lines = [
        f"# 📋 Documento de Requerimientos",
        f"_Generado: {_ts()}_\n",
        "---\n",
        "## ✅ Requerimientos Funcionales\n",
    ]

    if raw_functional and isinstance(raw_functional[0], dict):
        for r in raw_functional:
            lines.append(f"### {r['id']}: {r['description']}\n")
            lines.append("**Criterios de Aceptación:**\n")
            for ac in r.get("acceptance_criteria", []):
                lines.append(f"> {ac}\n")
    else:
        for i, r in enumerate(req.functional, 1):
            lines.append(f"{i}. {r}")

    lines += ["\n---\n", "## ⚙️ Requerimientos No Funcionales\n"]

    if raw_non_functional and isinstance(raw_non_functional[0], dict):
        categories = {}
        for r in raw_non_functional:
            cat = r.get("category", "general").capitalize()
            categories.setdefault(cat, []).append(r)
        for cat, items in categories.items():
            lines.append(f"### {cat}")
            for r in items:
                lines.append(f"- **{r['id']}**: {r['description']}")
            lines.append("")
    else:
        for r in req.non_functional:
            lines.append(f"- {r}")

    lines += ["\n---\n", "## 🚧 Restricciones\n"]
    for r in req.constraints:
        lines.append(f"- {r}")

    lines += ["\n---\n", "## 💡 Supuestos\n"]
    for r in req.assumptions:
        lines.append(f"- {r}")

    if out_of_scope:
        lines += ["\n---\n", "## 🚫 Fuera de Alcance (Fase Actual)\n"]
        for item in out_of_scope:
            lines.append(f"- {item}")

    lines += [f"\n---\n**Estado:** {'✅ Válido' if req.valid else '❌ Inválido'}"]
    _write(f"{OUTPUT_DIR}/01_requirements/requirements.md", "\n".join(lines))


# ─────────────────────────────────────────────
# 02 DESIGN
# ─────────────────────────────────────────────
def write_design(design: DesignState, raw_flows=None, raw_screens=None,
                 raw_wireframes=None, raw_decisions=None, figma_prompt=""):
    lines = [
        f"# 🎨 Documento de Diseño UX",
        f"_Generado: {_ts()}_\n",
        "---\n",
        "## 🔄 Flujos de Usuario\n",
    ]

    if raw_flows and isinstance(raw_flows[0], dict):
        for f in raw_flows:
            lines.append(f"### {f['id']} — {f['name']}")
            lines.append(f"_Referencia: {f.get('rf_ref', 'N/A')} | Happy path: {'✅' if f.get('happy_path') else '❌'}_\n")
            for i, step in enumerate(f.get("steps", []), 1):
                lines.append(f"{i}. {step}")
            if f.get("edge_cases"):
                lines.append("\n**Casos borde:**")
                for ec in f["edge_cases"]:
                    lines.append(f"- ⚠️ {ec}")
            lines.append("")
    else:
        for i, f in enumerate(design.flows, 1):
            lines.append(f"\n### Flujo {i}\n{f}")

    lines += ["\n---\n", "## 🖥️ Pantallas\n"]

    if raw_screens and isinstance(raw_screens[0], dict):
        for s in raw_screens:
            lines.append(f"### {s['id']} — {s['name']}")
            lines.append(f"_{s.get('purpose', '')}_\n")
            lines.append("**Componentes:**")
            for c in s.get("components", []):
                lines.append(f"- {c}")
            if s.get("states"):
                lines.append("\n**Estados:**")
                for st in s["states"]:
                    lines.append(f"- {st}")
            lines.append("")
    else:
        for s in design.states:
            lines.append(f"- {s}")

    lines += ["\n---\n", "## 📐 Wireframes\n"]

    if raw_wireframes and isinstance(raw_wireframes[0], dict):
        for w in raw_wireframes:
            lines.append(f"### {w.get('screen_ref', 'Pantalla')}")
            lines.append(f"**Layout:** {w.get('layout', '')}\n")
            if w.get("interactions"):
                lines.append("**Interacciones:**")
                for inter in w["interactions"]:
                    lines.append(f"- {inter}")
            lines.append("")
    else:
        for w in (design.wireframes or []):
            lines.append(f"- {w}")

    lines += ["\n---\n", "## 🧠 Decisiones de Diseño\n"]

    if raw_decisions and isinstance(raw_decisions[0], dict):
        for d in raw_decisions:
            lines.append(f"**Decisión:** {d.get('decision', '')}")
            lines.append(f"**Justificación:** {d.get('rationale', '')}")
            if d.get("alternatives_rejected"):
                lines.append("**Alternativas rechazadas:**")
                for alt in d["alternatives_rejected"]:
                    lines.append(f"- {alt}")
            lines.append("")
    else:
        for d in design.decisions:
            lines.append(f"- {d}")

    # Prompt Figma/Excalidraw
    lines += ["\n---\n", "## 🛠️ Prompt para Figma / Excalidraw / Pencil\n"]
    if figma_prompt:
        lines.append("```")
        lines.append(figma_prompt)
        lines.append("```")
    else:
        lines.append("```")
        lines.append("Crea wireframes para una aplicación web con las siguientes pantallas:")
        for s in (raw_screens or design.states or []):
            name = s["name"] if isinstance(s, dict) else s
            lines.append(f"- {name}")
        lines.append("\nFlujos principales:")
        for f in (raw_flows or design.flows or [])[:5]:
            name = f["name"] if isinstance(f, dict) else f
            lines.append(f"- {name}")
        lines.append("```")

    _write(f"{OUTPUT_DIR}/02_design/design.md", "\n".join(lines))


# ─────────────────────────────────────────────
# 03 ARCHITECTURE
# ─────────────────────────────────────────────
def write_architecture(arch: ArchitectureState, mermaid_diagram="",
                       db_schema=None, api_contract=None):

    # architecture.md — documento principal
    lines = [
        f"# 🏗️ Documento de Arquitectura",
        f"_Generado: {_ts()}_\n",
        "---\n",
        f"## Estilo Arquitectónico: `{arch.style}`\n",
        "## 📦 Stack Tecnológico\n",
    ]
    for k, v in arch.tech_stack.items():
        lines.append(f"- **{k.capitalize()}**: {v}")

    lines += ["\n---\n", "## 📐 Modelo C4\n",
              f"### Contexto\n{arch.c4.context}\n",
              f"### Contenedores\n{arch.c4.container}\n"]
    if arch.c4.component:
        lines.append(f"### Componentes\n{arch.c4.component}\n")

    lines += ["\n---\n", "## 🧠 Decisiones Técnicas\n"]
    for d in arch.decisions:
        lines.append(f"- {d}")

    _write(f"{OUTPUT_DIR}/03_architecture/architecture.md", "\n".join(lines))

    # diagram.md — Mermaid del agente (no autogenerado)
    if mermaid_diagram:
        diagram_content = "\n".join([
            f"# 📊 Diagrama de Arquitectura (Mermaid)",
            f"_Generado: {_ts()}_\n",
            "Visualizar en https://mermaid.live\n",
            "```mermaid",
            mermaid_diagram,
            "```"
        ])
    else:
        diagram_content = _build_fallback_mermaid(arch)
    _write(f"{OUTPUT_DIR}/03_architecture/diagram.md", diagram_content)

    # db_schema.md
    if db_schema:
        db_lines = [
            f"# 🗄️ Esquema de Base de Datos",
            f"_Generado: {_ts()}_\n",
            "---\n",
        ]
        for table in db_schema:
            db_lines.append(f"## Tabla: `{table['table']}`\n")
            db_lines.append("| Campo | Tipo | Restricciones |")
            db_lines.append("|-------|------|---------------|")
            for field in table.get("fields", []):
                db_lines.append(
                    f"| `{field['name']}` | {field['type']} | {field.get('constraints', '')} |"
                )
            if table.get("relations"):
                db_lines.append("\n**Relaciones:**")
                for rel in table["relations"]:
                    db_lines.append(f"- {rel}")
            db_lines.append("")
        _write(f"{OUTPUT_DIR}/03_architecture/db_schema.md", "\n".join(db_lines))

    # api_contract.md
    if api_contract:
        api_lines = [
            f"# 🔌 Contrato de API",
            f"_Generado: {_ts()}_\n",
            "---\n",
        ]
        for ep in api_contract:
            auth_icon = "🔒" if ep.get("auth_required") else "🔓"
            api_lines.append(
                f"## {auth_icon} `{ep['method']} {ep['endpoint']}`"
            )
            api_lines.append(f"_RF: {ep.get('rf_ref', 'N/A')} | Auth: {'Requerida' if ep.get('auth_required') else 'No requerida'}_\n")
            if ep.get("request_body"):
                api_lines.append("**Request body:**")
                api_lines.append("```json")
                api_lines.append(json.dumps(ep["request_body"], indent=2, ensure_ascii=False))
                api_lines.append("```")
            if ep.get("response_200"):
                api_lines.append("**Response 200:**")
                api_lines.append("```json")
                api_lines.append(json.dumps(ep["response_200"], indent=2, ensure_ascii=False))
                api_lines.append("```")
            if ep.get("errors"):
                api_lines.append("**Errores posibles:**")
                for err in ep["errors"]:
                    api_lines.append(f"- `{err}`")
            api_lines.append("")
        _write(f"{OUTPUT_DIR}/03_architecture/api_contract.md", "\n".join(api_lines))


def _build_fallback_mermaid(arch: ArchitectureState) -> str:
    """Diagrama Mermaid de fallback con flujo correcto Usuario→Frontend→Backend→DB."""
    stack = arch.tech_stack
    fe = stack.get("frontend", "Frontend").split()[0]
    be = stack.get("backend", "Backend").split()[0]
    db = stack.get("database", "Database").split()[0]
    auth = stack.get("auth", "Auth").split()[0]

    diagram = "\n".join([
        f"# 📊 Diagrama de Arquitectura (Mermaid)",
        f"_Generado: {_ts()}_\n",
        "Visualizar en https://mermaid.live\n",
        "```mermaid",
        "graph TD",
        f'    User["👤 Usuario"]',
        f'    FE["{fe}"]',
        f'    BE["{be}"]',
        f'    DB[("{db}")]',
        f'    AUTH["🔐 {auth}"]',
        f"    User --> FE",
        f"    FE --> BE",
        f"    BE --> DB",
        f"    BE --> AUTH",
        "```"
    ])
    return diagram


# ─────────────────────────────────────────────
# 04 SCRUM
# ─────────────────────────────────────────────
def write_scrum(scrum: ScrumState):
    lines = [
        f"# 📌 Backlog del Proyecto",
        f"_Generado: {_ts()}_\n",
        "---\n",
        "## 🗂️ Épicas\n",
    ]
    for i, e in enumerate(scrum.epics, 1):
        lines.append(f"### Épica {i}: {e}")

    lines += ["\n---\n", "## 📖 User Stories\n"]
    for i, us in enumerate(scrum.user_stories, 1):
        lines.append(f"**US-{i:02d}:** {us}\n")

    lines += ["\n---\n", "## 📋 Backlog Priorizado\n"]
    for i, item in enumerate(scrum.backlog, 1):
        lines.append(f"{i}. {item}")

    lines += ["\n---\n", "## ✅ Criterios de Aceptación\n"]
    for i, ac in enumerate(scrum.acceptance_criteria, 1):
        lines.append(f"**AC-{i:02d}:** {ac}\n")

    lines += ["\n---\n", "## 🔧 Tareas Técnicas\n"]
    for t in scrum.tasks:
        lines.append(f"- [ ] {t}")

    _write(f"{OUTPUT_DIR}/04_scrum/backlog.md", "\n".join(lines))


# ─────────────────────────────────────────────
# 05 SPEC + OpenSpec
# ─────────────────────────────────────────────
def write_spec(spec: SpecState, project_md="", openspec_specs=None, bootstrap=None):

    # overview.md
    overview = [
        f"# 📄 SPEC — Overview",
        f"_Generado: {_ts()}_\n",
        "---\n",
        "## Archivos del SPEC\n",
    ]
    for f in spec.open_spec_files:
        overview.append(f"- `{f}`")
    overview += ["\n---\n", "## Acciones Prohibidas\n"]
    for a in spec.forbidden_actions:
        overview.append(f"- ❌ {a}")
    if bootstrap:
        overview += [
            "\n---\n",
            "## 🚀 Bootstrap\n",
            f"- **Repo:** `{bootstrap.repo_name}`",
            f"- **Stack:** {bootstrap.stack_proposal}",
            "\n**Scripts:**",
        ]
        for s in bootstrap.scripts:
            overview.append(f"- `{s}`")
    _write(f"{OUTPUT_DIR}/05_spec/overview.md", "\n".join(overview))

    # development.md
    dev_doc = [
        f"# 💻 SPEC — Reglas de Desarrollo",
        f"_Generado: {_ts()}_\n",
        "---\n",
        "## 📏 Reglas de Código\n",
    ]
    for r in spec.coding_rules:
        dev_doc.append(f"- `{r}`")
    dev_doc += ["\n---\n", "## 📁 Límites de Archivos\n"]
    for b in spec.file_boundaries:
        icon = "✅" if b.startswith("allowed") else "❌"
        dev_doc.append(f"{icon} `{b}`")
    _write(f"{OUTPUT_DIR}/05_spec/development.md", "\n".join(dev_doc))

    # testing.md
    test_doc = [
        f"# 🧪 SPEC — Expectativas de Testing",
        f"_Generado: {_ts()}_\n",
        "---\n",
    ]
    for t in spec.test_expectations:
        test_doc.append(f"- {t}")
    _write(f"{OUTPUT_DIR}/05_spec/testing.md", "\n".join(test_doc))

    # openspec/project.md
    if project_md:
        _write(f"{OUTPUT_DIR}/05_spec/openspec/project.md", project_md)

    # openspec/specs/{domain}/spec.md
    if openspec_specs:
        for spec_item in openspec_specs:
            domain = spec_item.get("domain", "general")
            # Soporta tanto string (content) como lista de líneas (content_lines)
            if "content_lines" in spec_item:
                spec_content = "\n".join(spec_item["content_lines"])
            else:
                spec_content = spec_item.get("content", "")
            if spec_content:
                _write(
                    f"{OUTPUT_DIR}/05_spec/openspec/specs/{domain}/spec.md",
                    spec_content
                )


# ─────────────────────────────────────────────
# 06-08 DEV / REVIEW / SDLC
# ─────────────────────────────────────────────
def write_dev(dev: DevelopmentState):
    lines = [
        f"# 💻 Log de Desarrollo",
        f"_Generado: {_ts()}_\n",
        f"## Tarea: {dev.current_task}\n",
        "## Commits",
    ]
    for c in dev.commits:
        lines.append(f"- `{c}`")
    lines += ["\n## Archivos Modificados"]
    for f in dev.changed_files:
        lines.append(f"- `{f}`")
    if dev.block_reason:
        lines += [f"\n## ⚠️ Bloqueo\n{dev.block_reason}"]
    lines += [f"\n---\n**Listo para review:** {'✅' if dev.ready_for_review else '❌'}"]
    _write(f"{OUTPUT_DIR}/06_dev/dev_log.md", "\n".join(lines))


def write_review(review: ReviewState):
    status_icon = "✅ APPROVED" if str(review.status) in ("ReviewStatus.APPROVED", "APPROVED") else "❌ REJECTED"
    lines = [f"# 🔍 Reporte de Review", f"_Generado: {_ts()}_\n",
             f"## Estado: {status_icon}\n", "## Hallazgos"]
    for f in (review.findings or ["_Sin hallazgos_"]):
        lines.append(f"- {f}")
    if review.required_changes:
        lines += ["\n## Cambios Requeridos"]
        for c in review.required_changes:
            lines.append(f"- {c}")
    _write(f"{OUTPUT_DIR}/07_review/review.md", "\n".join(lines))


def write_sdlc(sdlc: SDLCState):
    status_icon = "✅ OK" if str(sdlc.status) in ("ComplianceStatus.OK", "OK") else "🚫 BLOCKED"
    lines = [f"# 🛡️ Reporte SDLC", f"_Generado: {_ts()}_\n",
             f"## Estado: {status_icon}\n", "## ✅ Aprobaciones"]
    for a in (sdlc.approvals or []):
        lines.append(f"- {a}")
    if sdlc.violations:
        lines += ["\n## ❌ Violaciones"]
        for v in sdlc.violations:
            lines.append(f"- {v}")
    _write(f"{OUTPUT_DIR}/08_sdlc/sdlc_report.md", "\n".join(lines))