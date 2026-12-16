#!/usr/bin/env python3
"""Fix all model files to use uuid.uuid4() and proper imports"""
import re
from pathlib import Path

def fix_model_file(file_path: Path):
    content = file_path.read_text()

    # Fix imports - replace "from app.core.database import Base, datetime, timezone" with proper imports
    content = re.sub(
        r'from app\.core\.database import Base, datetime, timezone',
        'from datetime import datetime, timezone\nfrom sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, JSON, ForeignKey, Numeric, Index, func\nfrom sqlalchemy.orm import relationship\nfrom app.core.database import Base',
        content
    )

    # Fix imports - add func if not present but other sqlalchemy imports are
    if 'from sqlalchemy import' in content and 'func' not in content:
        content = re.sub(
            r'(from sqlalchemy import [^)]+)',
            r'\1, func',
            content
        )

    # Fix uuid4() to uuid.uuid4()
    content = content.replace('str(uuid4())', 'str(uuid.uuid4())')

    # Fix Column(String, primary_key=True, default=lambda: str(uuid.uuid4()), unique=True)
    # to Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    content = re.sub(
        r'Column\(String, primary_key=True, default=lambda: str\(uuid\.uuid4\(\)\), unique=True\)',
        r'Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))',
        content
    )

    # Fix Column(String, ...) to Column(String(36), ...) for id columns
    content = re.sub(
        r'Column\(String, (?:primary_key=True, )?default=lambda: str\(uuid\.uuid4\(\)\)\)',
        r'Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))',
        content
    )

    # Fix DateTime columns to use server_default=func.now()
    content = re.sub(
        r'Column\(DateTime, default=lambda: datetime\.now\(timezone\.utc\)\)',
        r'Column(DateTime(timezone=True), server_default=func.now())',
        content
    )

    content = re.sub(
        r'Column\(DateTime, default=lambda: datetime\.now\(timezone\.utc\), onupdate=lambda: datetime\.now\(timezone\.utc\)\)',
        r'Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())',
        content
    )

    # Fix Column(String, ...) to Column(String(length), ...) for FK columns
    # This is harder to do with regex, let's do targeted replacements

    # Fix imports - remove duplicate imports
    lines = content.split('\n')
    seen_imports = set()
    new_lines = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith('from sqlalchemy import') or stripped.startswith('from sqlalchemy.orm import') or stripped.startswith('from datetime import') or stripped.startswith('import uuid'):
            if stripped in seen_imports:
                continue
            seen_imports.add(stripped)
        new_lines.append(line)
    content = '\n'.join(new_lines)

    file_path.write_text(content)
    print(f"Fixed: {file_path}")

# List of model files to fix
model_files = [
    "app/modules/crops/models.py",
    "app/modules/livestock/models.py",
    "app/modules/livestock/models_health.py",
    "app/modules/livestock/models_production.py",
    "app/modules/inventory/models.py",
    "app/modules/finance/models.py",
    "app/modules/plots/models.py",
    "app/modules/subscriptions/models.py",
    "app/modules/employees/models.py",
    "app/modules/ai/models.py",
    "app/modules/tasks/models.py",
    "app/modules/admin/models.py",
    "app/modules/procurement/models.py",
    "app/modules/reports/models.py",
]

for model_file in model_files:
    path = Path(model_file)
    if path.exists():
        fix_model_file(path)
    else:
        print(f"Not found: {model_file}")