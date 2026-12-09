from pathlib import Path

from docxtpl import DocxTemplate


def render_document(template_path: Path, values: dict[str, str], out_path: Path) -> None:
    """Fill a .docx template with values and save the result."""
    template = DocxTemplate(str(template_path))
    template.render(values, autoescape=True)
    template.save(str(out_path))
