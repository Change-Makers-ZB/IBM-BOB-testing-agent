"""Golden test suite for Phase 3 symbol resolution baseline structure."""

import pytest
from app.analysis.ast.normalization.entity_extractor import RawEntity
from app.analysis.symbol.resolution_engine import SymbolResolutionEngine


def test_golden_symbol_resolution_python():
    engine = SymbolResolutionEngine()

    files_payload = [
        {
            "file_id": "file_a",
            "relative_path": "services/payment.py",
            "language": "python",
            "ast_nodes": [],
            "entities": [
                RawEntity("class", "PaymentService", "services.payment.PaymentService", 0, 100, 1, 0, 10, 0),
                RawEntity("method", "process_order", "services.payment.PaymentService.process_order", 20, 80, 2, 4, 8, 4),
            ],
        },
        {
            "file_id": "file_b",
            "relative_path": "app.py",
            "language": "python",
            "ast_nodes": [],
            "entities": [
                RawEntity("import", "PaymentService", "PaymentService", 0, 30, 1, 0, 1, 30, metadata={"statement": "from services.payment import PaymentService"}),
                RawEntity("function", "main", "app.main", 40, 90, 3, 0, 8, 0),
            ],
        },
    ]

    result = engine.analyze_scan(scan_id="scan_golden_1", files_payload=files_payload)

    assert len(result.modules) == 2
    assert len(result.symbols) == 4
    assert len(result.dependencies) == 1
    assert result.dependencies[0].resolution_status == "resolved"
    assert result.dependencies[0].imported_symbol == "PaymentService"
