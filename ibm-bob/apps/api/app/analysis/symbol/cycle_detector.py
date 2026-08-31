"""DependencyCycleDetector — detects circular module dependencies using DFS/Tarjan algorithm."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class ModuleCycle:
    """Dataclass representing a detected dependency cycle."""
    cycle_id: str
    modules: list[str]
    cycle_length: int
    severity: str = "warning"


class DependencyCycleDetector:
    """Detects circular dependency cycles in a module graph."""

    def detect_cycles(self, adjacency_list: dict[str, list[str]]) -> list[ModuleCycle]:
        """Detect circular cycles in a directed graph of modules.

        adjacency_list: maps source_module_id -> list[target_module_id]
        """
        cycles: list[ModuleCycle] = []
        visited: set[str] = set()
        rec_stack: set[str] = set()
        path: list[str] = []
        seen_cycles: set[tuple[str, ...]] = set()

        def dfs(node: str) -> None:
            visited.add(node)
            rec_stack.add(node)
            path.append(node)

            for neighbor in adjacency_list.get(node, []):
                if neighbor not in visited:
                    dfs(neighbor)
                elif neighbor in rec_stack:
                    # Cycle detected
                    try:
                        cycle_start_idx = path.index(neighbor)
                        raw_cycle = path[cycle_start_idx:]
                        # Normalize cycle tuple to avoid duplicates
                        min_idx = raw_cycle.index(min(raw_cycle))
                        norm_cycle = tuple(raw_cycle[min_idx:] + raw_cycle[:min_idx])

                        if norm_cycle not in seen_cycles:
                            seen_cycles.add(norm_cycle)
                            c_id = f"cycle_{len(cycles) + 1}"
                            cycles.append(ModuleCycle(
                                cycle_id=c_id,
                                modules=list(norm_cycle),
                                cycle_length=len(norm_cycle),
                                severity="warning" if len(norm_cycle) > 2 else "error",
                            ))
                    except ValueError:
                        pass

            path.pop()
            rec_stack.remove(node)

        for module_id in list(adjacency_list.keys()):
            if module_id not in visited:
                dfs(module_id)

        return cycles
