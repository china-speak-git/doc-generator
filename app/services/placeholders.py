from pathlib import Path

from docxtpl import DocxTemplate


def extract_placeholders(path: Path) -> list[str]:
    """Return names of all {{ placeholders }} found in a .docx template."""
    template = DocxTemplate(str(path))
    return sorted(template.get_undeclared_template_variables())
