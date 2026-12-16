#!/usr/bin/env python3
"""Fix all model files to use proper imports and fix class inheritance"""
import re
from pathlib import Path

def fix_model_file(file_path: Path):
    content = file_path.read_text()

    # Fix imports
    content = re.sub(
        r'from app\.core\.database import Base, datetime\n',
        'from app.core.database import Base\n',
        content
    )

    # Fix duplicate imports - remove duplicate sqlalchemy imports
    content = re.sub(
        r'from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, JSON, ForeignKey, Numeric, Index\nfrom sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, JSON, ForeignKey, Numeric, Index, func\n',
        'from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, JSON, ForeignKey, Numeric, Index, func\n',
        content
    )

    # Fix duplicate sqlalchemy.orm imports
    content = re.sub(
        r'from sqlalchemy\.orm import relationship\nfrom sqlalchemy\.orm import relationship\n',
        'from sqlalchemy.orm import relationship\n',
        content
    )

    # Fix import uuid appearing twice
    content = re.sub(
        r'import uuid\nimport uuid\n',
        'import uuid\n',
        content
    )

    # Fix class inheritance (Base, func) -> Base
    content = re.sub(
        r'class (\w+)\(Base, func\):',
        r'class \1(Base):',
        content
    )

    # Fix class inheritance (Base, datetime) -> Base
    content = re.sub(
        r'class (\w+)\(Base, datetime\):',
        r'class \1(Base):',
        content
    )

    # Fix foreign key columns - add String(36)
    # Pattern: Column(String, ForeignKey(...)) -> Column(String(36), ForeignKey(...))
    content = re.sub(
        r'Column\(String, ForeignKey\("([^"]+)"\)\)',
        r'Column(String(36), ForeignKey("\1"))',
        content
    )

    # Fix foreign key columns with nullable
    content = re.sub(
        r'Column\(String, ForeignKey\("([^"]+)"\), nullable=False\)',
        r'Column(String(36), ForeignKey("\1"), nullable=False)',
        content
    )

    content = re.sub(
        r'Column\(String, ForeignKey\("([^"]+)"\), nullable=True\)',
        r'Column(String(36), ForeignKey("\1"), nullable=True)',
        content
    )

    # Fix other String columns that should have lengths
    # For name, code, status, type columns
    content = re.sub(
        r'Column\(String, nullable=False\)  #',
        r'Column(String(100), nullable=False)  #',
        content
    )
    content = re.sub(
        r'Column\(String, nullable=True\)  #',
        r'Column(String(100), nullable=True)  #',
        content
    )
    content = re.sub(
        r'Column\(String, default="([^"]+)"\)  #',
        r'Column(String(50), default="\1")  #',
        content
    )
    content = re.sub(
        r'Column\(String, default="([^"]+")\)',
        r'Column(String(50), default="\1")',
        content
    )
    content = re.sub(
        r'Column\(String, unique=True, nullable=False\)',
        r'Column(String(100), unique=True, nullable=False)',
        content
    )

    # Fix String without length on name, status, type, category columns
    content = re.sub(
        r'name = Column\(String\)',
        r'name = Column(String(100))',
        content
    )
    content = re.sub(
        r'status = Column\(String\)',
        r'status = Column(String(20))',
        content
    )
    content = re.sub(
        r'type = Column\(String\)',
        r'type = Column(String(50))',
        content
    )
    content = re.sub(
        r'category = Column\(String\)',
        r'category = Column(String(50))',
        content
    )
    content = re.sub(
        r'code = Column\(String\)',
        r'code = Column(String(100))',
        content
    )
    content = re.sub(
        r'description = Column\(Text\)  #',
        r'description = Column(Text)  #',
        content
    )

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