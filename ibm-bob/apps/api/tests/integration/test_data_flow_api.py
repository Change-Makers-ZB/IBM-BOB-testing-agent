"""
Integration tests for Phase 6 Data Flow API Endpoints.
"""

from __future__ import annotations

import uuid

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.data_flow import (
    DataDefinitionModel,
    DataFlowEdgeModel,
    DataFlowMetricModel,
    DataFlowSummaryModel,
    DataUseModel,
    VariableLifetimeModel,
)
from app.models.project import Project
from app.models.repository import Repository
from app.models.scan import Scan

pytestmark = pytest.mark.asyncio


class TestDataFlowAPI:
    async def test_data_flow_endpoints(self, client: AsyncClient, db_session: AsyncSession):
        # 1. Setup DB records
        project = Project(name="DataFlow API Project")
        db_session.add(project)
        await db_session.commit()

        repo = Repository(project_id=str(project.id), name="dataflow-repo", source_type="local")
        db_session.add(repo)
        await db_session.commit()

        scan = Scan(repository_id=repo.id, status="completed", current_stage="data_flow", progress=100)
        db_session.add(scan)
        await db_session.commit()

        scan_id = str(scan.id)
        cfg_id = "cfg_api_test"
        symbol_id = "sym_api_var"

        def_id_1 = str(uuid.uuid4())
        use_id_1 = str(uuid.uuid4())

        # Create definitions & uses
        d1 = DataDefinitionModel(
            id=def_id_1,
            scan_id=scan_id,
            cfg_id=cfg_id,
            block_id="b_entry",
            symbol_id=symbol_id,
            symbol_name="var_x",
            definition_type="ASSIGNMENT",
            source_line=10,
            source_column=4,
            metadata_json={"is_dead_definition": True},
        )
        u1 = DataUseModel(
            id=use_id_1,
            scan_id=scan_id,
            cfg_id=cfg_id,
            block_id="b_cond",
            symbol_id=symbol_id,
            symbol_name="var_x",
            use_type="CONDITION",
            source_line=12,
            source_column=8,
            metadata_json={"is_uninitialized": True},
        )
        edge = DataFlowEdgeModel(
            scan_id=scan_id,
            source_entity_id=def_id_1,
            target_entity_id=use_id_1,
            edge_type="ASSIGNMENT_FLOW",
            source_symbol_id=symbol_id,
            target_symbol_id=symbol_id,
            source_line=10,
            target_line=12,
            confidence="EXACT",
            status="RESOLVED",
        )
        metric = DataFlowMetricModel(
            scan_id=scan_id,
            total_definitions=1,
            total_uses=1,
            total_def_use_edges=1,
            total_use_def_edges=1,
            reaching_definition_count=1,
            live_variable_count=1,
            dead_definition_count=1,
            dead_store_count=0,
            uninitialized_use_count=1,
            parameter_flow_count=0,
            return_flow_count=0,
            field_flow_count=0,
            closure_flow_count=0,
            data_flow_complexity_index=5.0,
        )
        summary = DataFlowSummaryModel(
            scan_id=scan_id,
            symbol_id=symbol_id,
            function_name="api_func",
            parameters={"items": ["p1"]},
            return_dependencies={"items": ["ret"]},
            may_throw=False,
            data_flow_edges_count=1,
        )
        lt = VariableLifetimeModel(
            scan_id=scan_id,
            cfg_id=cfg_id,
            symbol_id=symbol_id,
            symbol_name="var_x",
            start_block_id="b_entry",
            end_block_id="b_cond",
            first_definition_line=10,
            last_use_line=12,
            is_live_at_exit=False,
        )

        db_session.add_all([d1, u1, edge, metric, summary, lt])
        await db_session.commit()

        # 2. Test GET /scans/{scan_id}/data-flow/summary
        res_summary = await client.get(f"/api/v1/scans/{scan_id}/data-flow/summary")
        assert res_summary.status_code == 200
        assert res_summary.json()["total_definitions"] == 1

        # 3. Test GET /scans/{scan_id}/data-flow/definitions
        res_defs = await client.get(f"/api/v1/scans/{scan_id}/data-flow/definitions")
        assert res_defs.status_code == 200
        assert res_defs.json()["total"] == 1
        assert res_defs.json()["items"][0]["symbol_name"] == "var_x"

        # 4. Test GET /scans/{scan_id}/data-flow/uses
        res_uses = await client.get(f"/api/v1/scans/{scan_id}/data-flow/uses")
        assert res_uses.status_code == 200
        assert res_uses.json()["total"] == 1

        # 5. Test GET /scans/{scan_id}/data-flow/edges
        res_edges = await client.get(f"/api/v1/scans/{scan_id}/data-flow/edges")
        assert res_edges.status_code == 200
        assert res_edges.json()["total"] == 1

        # 6. Test GET /scans/{scan_id}/data-flow/uninitialized
        res_uninit = await client.get(f"/api/v1/scans/{scan_id}/data-flow/uninitialized")
        assert res_uninit.status_code == 200
        assert res_uninit.json()["total"] == 1

        # 7. Test GET /scans/{scan_id}/data-flow/dead-definitions
        res_dead = await client.get(f"/api/v1/scans/{scan_id}/data-flow/dead-definitions")
        assert res_dead.status_code == 200
        assert res_dead.json()["total"] == 1

        # 8. Test GET /symbols/{symbol_id}/data-flow
        res_sym_df = await client.get(f"/api/v1/symbols/{symbol_id}/data-flow?scan_id={scan_id}")
        assert res_sym_df.status_code == 200
        data_sym = res_sym_df.json()
        assert len(data_sym["definitions"]) == 1
        assert len(data_sym["uses"]) == 1

        # 9. Test GET /symbols/{symbol_id}/lifetime
        res_lt = await client.get(f"/api/v1/symbols/{symbol_id}/lifetime?scan_id={scan_id}")
        assert res_lt.status_code == 200
        assert res_lt.json()["symbol_id"] == symbol_id

        # 10. Test GET /cfgs/{cfg_id}/data-flow
        res_cfg_df = await client.get(f"/api/v1/cfgs/{cfg_id}/data-flow?scan_id={scan_id}")
        assert res_cfg_df.status_code == 200
        data_cfg = res_cfg_df.json()
        assert len(data_cfg["definitions"]) == 1
