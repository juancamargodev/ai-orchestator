"""
artifacts.py — Escribe los entregables de cada agente en disco.
Estructura de carpetas:
  output/
    01_requirements/
      requirements.md
    02_design/
      design.md
    03_architecture/
      architecture.md
      diagrams.mmd        ← Mermaid
    04_scrum/
      backlog.md
    05_spec/
      overview.md
      architecture.md
      development.md
      testing.md
    06_dev/
      dev_log.md
    07_review/
      review.md
    08_sdlc/
      sdlc_report.md
"""

import os
from datetime import datetime
from contracts.state_contract import (
    RequirementsState, DesignState, ArchitectureState,
    ScrumState, SpecState, DevelopmentState, ReviewState, SDLCState
)

OUTPUT_DIR = "output"


def _write(path: str, content: str):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"   📁 Artefacto generado: {path}")


def _ts():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


# ─────────────────────────────────────────────
# 01 REQUIREMENTS
# ─────────────────────────────────────────────
def write_requirements(req: RequirementsState):
    lines = [
        f"# 📋 Documento de Requerimientos",
        f"_Generado: {_ts()}_\n",
        "## ✅ Requerimientos Funcionales",
    ]
    for i, r in enumerate(req.functional, 1):
        lines.append(f"{i}. {r}")

    lines += ["\n## ⚙️ Requerimientos No Funcionales"]
    for i, r in enumerate(req.non_functional, 1):
        lines.append(f"{i}. {r}")

    lines += ["\n## 🚧 Restricciones"]
    for r in req.constraints:
        lines.append(f"- {r}")

    lines += ["\n## 💡 Supuestos"]
    for r in req.assumptions:
        lines.append(f"- {r}")

    lines += [f"\n---\n**Estado:** {'✅ Válido' if req.valid else '❌ Inválido'}"]
    _write(f"{OUTPUT_DIR}/01_requirements/requirements.md", "\n".join(lines))


# ─────────────────────────────────────────────
# 02 DESIGN
# ─────────────────────────────────────────────
def write_design(design: DesignState):
    lines = [
        f"# 🎨 Documento de Diseño UX",
        f"_Generado: {_ts()}_\n",
        "## 🔄 Flujos de Usuario",
    ]
    for i, f in enumerate(design.flows, 1):
        lines.append(f"\n### Flujo {i}\n{f}")

    lines += ["\n## 🖥️ Estados / Pantallas"]
    for s in design.states:
        lines.append(f"- {s}")

    lines += ["\n## 📐 Wireframes (descripción)"]
    for w in (design.wireframes or []):
        lines.append(f"- {w}")

    lines += ["\n## 🧠 Decisiones de Diseño"]
    for d in design.decisions:
        lines.append(f"- {d}")

    # Prompt para herramienta de diseño
    lines += [
        "\n---",
        "## 🛠️ Prompt para Pencil / Figma / Excalidraw",
        "```",
        "Crea wireframes para una aplicación web con las siguientes pantallas:",
    ]
    for s in design.states:
        lines.append(f"- {s}")
    lines += [
        "",
        "Flujos principales:",
    ]
    for f in design.flows[:3]:
        lines.append(f"- {f}")
    lines.append("```")

    _write(f"{OUTPUT_DIR}/02_design/design.md", "\n".join(lines))


# ─────────────────────────────────────────────
# 03 ARCHITECTURE
# ─────────────────────────────────────────────
def write_architecture(arch: ArchitectureState):
    lines = [
        f"# 🏗️ Documento de Arquitectura",
        f"_Generado: {_ts()}_\n",
        f"## Estilo: `{arch.style}`\n",
        "## 📦 Stack Tecnológico",
    ]
    for k, v in arch.tech_stack.items():
        lines.append(f"- **{k}**: {v}")

    lines += ["\n## 📐 Modelo C4", f"**Contexto:** {arch.c4.context}\n",
              f"**Contenedor:** {arch.c4.container}\n"]
    if arch.c4.component:
        lines.append(f"**Componente:** {arch.c4.component}\n")

    lines += ["\n## 🧠 Decisiones Técnicas"]
    for d in arch.decisions:
        lines.append(f"- {d}")

    _write(f"{OUTPUT_DIR}/03_architecture/architecture.md", "\n".join(lines))

    # Diagrama Mermaid
    mermaid = _build_mermaid(arch)
    _write(f"{OUTPUT_DIR}/03_architecture/diagram.mmd", mermaid)

    # También en markdown para previsualización
    mmd_md = [
        f"# 📊 Diagrama de Arquitectura (Mermaid)",
        f"_Generado: {_ts()}_\n",
        "Pega este diagrama en https://mermaid.live para visualizarlo.\n",
        "```mermaid",
        mermaid,
        "```"
    ]
    _write(f"{OUTPUT_DIR}/03_architecture/diagram.md", "\n".join(mmd_md))


def _build_mermaid(arch: ArchitectureState) -> str:
    stack = arch.tech_stack
    lines = ["graph TD"]
    lines.append(f'    User["👤 Usuario"]')

    components = list(stack.items())
    prev = "User"
    for k, v in components:
        node_id = k.replace(" ", "_").upper()
        lines.append(f'    {node_id}["{k}: {v}"]')
        lines.append(f'    {prev} --> {node_id}')
        prev = node_id

    return "\n".join(lines)


# ─────────────────────────────────────────────
# 04 SCRUM
# ─────────────────────────────────────────────
def write_scrum(scrum: ScrumState):
    lines = [
        f"# 📌 Backlog del Proyecto",
        f"_Generado: {_ts()}_\n",
        "## 🗂️ Épicas",
    ]
    for i, e in enumerate(scrum.epics, 1):
        lines.append(f"\n### Épica {i}: {e}")

    lines += ["\n## 📖 User Stories"]
    for i, us in enumerate(scrum.user_stories, 1):
        lines.append(f"\n**US-{i:02d}:** {us}")

    lines += ["\n## 📋 Backlog Priorizado"]
    for i, item in enumerate(scrum.backlog, 1):
        lines.append(f"{i}. {item}")

    lines += ["\n## ✅ Criterios de Aceptación"]
    for i, ac in enumerate(scrum.acceptance_criteria, 1):
        lines.append(f"\n**AC-{i:02d}:** {ac}")

    lines += ["\n## 🔧 Tareas Técnicas"]
    for i, t in enumerate(scrum.tasks, 1):
        lines.append(f"- [ ] {t}")

    _write(f"{OUTPUT_DIR}/04_scrum/backlog.md", "\n".join(lines))


# ─────────────────────────────────────────────
# 05 SPEC
# ─────────────────────────────────────────────
def write_spec(spec: SpecState):
    # overview.md
    overview = [
        f"# 📄 SPEC — Overview",
        f"_Generado: {_ts()}_\n",
        "## Archivos del SPEC",
    ]
    for f in spec.open_spec_files:
        overview.append(f"- `{f}`")
    overview += ["\n## Acciones Prohibidas"]
    for a in spec.forbidden_actions:
        overview.append(f"- ❌ {a}")
    _write(f"{OUTPUT_DIR}/05_spec/overview.md", "\n".join(overview))

    # development.md
    dev_doc = [
        f"# 💻 SPEC — Reglas de Desarrollo",
        f"_Generado: {_ts()}_\n",
        "## 📏 Reglas de Código",
    ]
    for r in spec.coding_rules:
        dev_doc.append(f"- `{r}`")
    dev_doc += ["\n## 📁 Límites de Archivos"]
    for b in spec.file_boundaries:
        dev_doc.append(f"- {b}")
    _write(f"{OUTPUT_DIR}/05_spec/development.md", "\n".join(dev_doc))

    # testing.md
    test_doc = [
        f"# 🧪 SPEC — Expectativas de Testing",
        f"_Generado: {_ts()}_\n",
    ]
    for t in spec.test_expectations:
        test_doc.append(f"- {t}")
    _write(f"{OUTPUT_DIR}/05_spec/testing.md", "\n".join(test_doc))


# ─────────────────────────────────────────────
# 06 DEV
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


# ─────────────────────────────────────────────
# 07 REVIEW
# ─────────────────────────────────────────────
def write_review(review: ReviewState):
    status_icon = "✅ APPROVED" if str(review.status) == "ReviewStatus.APPROVED" or review.status == "APPROVED" else "❌ REJECTED"
    lines = [
        f"# 🔍 Reporte de Review",
        f"_Generado: {_ts()}_\n",
        f"## Estado: {status_icon}\n",
        "## Hallazgos",
    ]
    if review.findings:
        for f in review.findings:
            lines.append(f"- {f}")
    else:
        lines.append("_Sin hallazgos_")
    if review.required_changes:
        lines += ["\n## Cambios Requeridos"]
        for c in review.required_changes:
            lines.append(f"- {c}")
    _write(f"{OUTPUT_DIR}/07_review/review.md", "\n".join(lines))


# ─────────────────────────────────────────────
# 08 SDLC
# ─────────────────────────────────────────────
def write_sdlc(sdlc: SDLCState):
    status_icon = "✅ OK" if str(sdlc.status) == "ComplianceStatus.OK" or sdlc.status == "OK" else "🚫 BLOCKED"
    lines = [
        f"# 🛡️ Reporte SDLC",
        f"_Generado: {_ts()}_\n",
        f"## Estado de Compliance: {status_icon}\n",
        "## ✅ Aprobaciones",
    ]
    for a in (sdlc.approvals or []):
        lines.append(f"- {a}")
    if sdlc.violations:
        lines += ["\n## ❌ Violaciones"]
        for v in sdlc.violations:
            lines.append(f"- {v}")
    _write(f"{OUTPUT_DIR}/08_sdlc/sdlc_report.md", "\n".join(lines))