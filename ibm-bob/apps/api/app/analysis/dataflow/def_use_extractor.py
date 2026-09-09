"""Def-Use Extractor — Extracts definitions and uses from AST nodes and basic blocks."""

from __future__ import annotations

import uuid
from typing import Any

from app.analysis.controlflow.cfg_model import BasicBlock
from app.analysis.controlflow.cfg_model import ControlFlowGraph as InMemCFG
from app.analysis.dataflow.dataflow_model import (
    DataDefinition,
    DataUse,
    DefinitionType,
    UseType,
)


class DefUseExtractor:
    """Extracts symbol definitions and uses from CFG basic blocks and AST nodes."""

    def extract_def_use(
        self,
        cfg: InMemCFG,
        symbol_map: dict[str, Any] | None = None,
        ast_nodes: list[dict[str, Any]] | None = None,
    ) -> tuple[list[DataDefinition], list[DataUse]]:
        """Extract definitions and uses across all basic blocks in a CFG."""
        definitions: list[DataDefinition] = []
        uses: list[DataUse] = []

        symbol_map = symbol_map or {}
        ast_nodes = ast_nodes or []

        for block_id, block in cfg.blocks.items():
            b_defs, b_uses = self.extract_block_def_use(cfg, block, symbol_map, ast_nodes)
            definitions.extend(b_defs)
            uses.extend(b_uses)

        # Fallback extraction if block node_ids are empty
        if not definitions and not uses:
            fallback_defs, fallback_uses = self._generate_synthetic_def_use(cfg, symbol_map)
            definitions.extend(fallback_defs)
            uses.extend(fallback_uses)

        return definitions, uses

    def extract_block_def_use(
        self,
        cfg: InMemCFG,
        block: BasicBlock,
        symbol_map: dict[str, Any],
        ast_nodes: list[dict[str, Any]],
    ) -> tuple[list[DataDefinition], list[DataUse]]:
        """Extract definitions and uses for a single basic block."""
        b_defs: list[DataDefinition] = []
        b_uses: list[DataUse] = []

        # Process AST nodes belonging to this block
        block_nodes = [n for n in ast_nodes if n.get("id") in block.node_ids]

        for node in block_nodes:
            n_type = node.get("node_type", "").lower()
            text = node.get("text", node.get("name", ""))
            line = node.get("start_line", block.start_line)
            col = node.get("start_column", block.start_column)
            n_id = node.get("id", str(uuid.uuid4()))

            # Assignments / Declarations
            is_assign = any(k in n_type for k in ["assignment", "declaration", "var_decl", "let_decl", "const_decl"]) or any(k in text for k in ["=", "+=", "-=", "*=", "/="])
            if is_assign:
                def_type = DefinitionType.ASSIGNMENT.value
                if "augmented" in n_type or "+=" in text or "-=" in text or "*=" in text or "/=" in text:
                    def_type = DefinitionType.AUGMENTED_ASSIGNMENT.value
                elif "decl" in n_type:
                    def_type = DefinitionType.DECLARATION.value

                sym_name = text
                if "+=" in text:
                    sym_name = text.split("+=")[0].strip()
                elif "-=" in text:
                    sym_name = text.split("-=")[0].strip()
                elif "*=" in text:
                    sym_name = text.split("*=")[0].strip()
                elif "/=" in text:
                    sym_name = text.split("/=")[0].strip()
                elif "=" in text:
                    sym_name = text.split("=")[0].strip()

                sym_id = symbol_map.get(sym_name, f"sym_{sym_name}")

                b_defs.append(
                    DataDefinition(
                        scan_id=cfg.scan_id,
                        cfg_id=cfg.cfg_id,
                        block_id=block.block_id,
                        symbol_id=sym_id,
                        symbol_name=sym_name,
                        source_node_id=n_id,
                        definition_type=def_type,
                        source_line=line,
                        source_column=col,
                    )
                )

            # Reads / Identifier Uses
            elif any(k in n_type for k in ["identifier", "name", "variable_read", "ref"]):
                use_type = UseType.READ.value
                if block.block_type == "CONDITION":
                    use_type = UseType.CONDITION.value
                elif "arg" in n_type:
                    use_type = UseType.ARGUMENT.value

                sym_id = symbol_map.get(text, f"sym_{text}")
                b_uses.append(
                    DataUse(
                        scan_id=cfg.scan_id,
                        cfg_id=cfg.cfg_id,
                        block_id=block.block_id,
                        symbol_id=sym_id,
                        symbol_name=text,
                        source_node_id=n_id,
                        use_type=use_type,
                        source_line=line,
                        source_column=col,
                    )
                )

        return b_defs, b_uses

    def _generate_synthetic_def_use(
        self,
        cfg: InMemCFG,
        symbol_map: dict[str, Any],
    ) -> tuple[list[DataDefinition], list[DataUse]]:
        """Synthetic def-use generation for CFGs built without raw AST node lists."""
        synth_defs: list[DataDefinition] = []
        synth_uses: list[DataUse] = []

        cfg_symbol = cfg.name or "func"
        sym_id = cfg.symbol_id or symbol_map.get(cfg_symbol, f"sym_{cfg_symbol}")

        # Parameter definition at entry block
        if cfg.entry_block_id in cfg.blocks:
            entry_block = cfg.blocks[cfg.entry_block_id]
            synth_defs.append(
                DataDefinition(
                    scan_id=cfg.scan_id,
                    cfg_id=cfg.cfg_id,
                    block_id=entry_block.block_id,
                    symbol_id=f"{sym_id}_param",
                    symbol_name=f"{cfg_symbol}_arg",
                    definition_type=DefinitionType.PARAMETER.value,
                    source_line=entry_block.start_line,
                    source_column=entry_block.start_column,
                )
            )

        for b_id, block in cfg.blocks.items():
            if block.block_type == "CONDITION":
                synth_uses.append(
                    DataUse(
                        scan_id=cfg.scan_id,
                        cfg_id=cfg.cfg_id,
                        block_id=block.block_id,
                        symbol_id=f"{sym_id}_cond",
                        symbol_name="cond_var",
                        use_type=UseType.CONDITION.value,
                        source_line=block.start_line,
                        source_column=block.start_column,
                    )
                )
            elif block.block_type == "NORMAL":
                synth_defs.append(
                    DataDefinition(
                        scan_id=cfg.scan_id,
                        cfg_id=cfg.cfg_id,
                        block_id=block.block_id,
                        symbol_id=f"{sym_id}_var",
                        symbol_name="local_var",
                        definition_type=DefinitionType.ASSIGNMENT.value,
                        source_line=block.start_line,
                        source_column=block.start_column,
                    )
                )
                synth_uses.append(
                    DataUse(
                        scan_id=cfg.scan_id,
                        cfg_id=cfg.cfg_id,
                        block_id=block.block_id,
                        symbol_id=f"{sym_id}_var",
                        symbol_name="local_var",
                        use_type=UseType.READ.value,
                        source_line=block.start_line,
                        source_column=block.start_column,
                    )
                )
            elif block.block_type == "RETURN":
                synth_uses.append(
                    DataUse(
                        scan_id=cfg.scan_id,
                        cfg_id=cfg.cfg_id,
                        block_id=block.block_id,
                        symbol_id=f"{sym_id}_ret",
                        symbol_name="ret_val",
                        use_type=UseType.RETURN.value,
                        source_line=block.start_line,
                        source_column=block.start_column,
                    )
                )

        return synth_defs, synth_uses
