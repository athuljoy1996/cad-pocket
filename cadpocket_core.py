"""Offline parametric CSG model and OpenSCAD serializer for CAD Pocket."""
from __future__ import annotations

import copy
import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass
class Part:
    name: str
    kind: str
    params: dict[str, float]
    operation: str = "union"
    position: tuple[float, float, float] = (0.0, 0.0, 0.0)
    rotation: tuple[float, float, float] = (0.0, 0.0, 0.0)
    enabled: bool = True


class Model:
    """Small, editable feature tree. Each feature is a primitive plus a CSG operation."""

    KINDS = {"box", "cylinder", "gear"}
    OPERATIONS = {"union", "difference", "intersection"}

    def __init__(self, name: str = "Untitled design"):
        self.name = name
        self.parts: list[Part] = []
        self._undo: list[dict[str, Any]] = []
        self._redo: list[dict[str, Any]] = []

    def _snapshot(self) -> dict[str, Any]:
        return {"name": self.name, "parts": copy.deepcopy(self.parts)}

    def _save(self) -> None:
        self._undo.append(self._snapshot())
        self._redo.clear()

    def _restore(self, state: dict[str, Any]) -> None:
        self.name = state["name"]
        self.parts = copy.deepcopy(state["parts"])

    def undo(self) -> bool:
        if not self._undo:
            return False
        self._redo.append(self._snapshot())
        self._restore(self._undo.pop())
        return True

    def redo(self) -> bool:
        if not self._redo:
            return False
        self._undo.append(self._snapshot())
        self._restore(self._redo.pop())
        return True

    def add(self, kind: str, params: dict[str, float], operation: str = "union",
            name: str | None = None) -> Part:
        if kind not in self.KINDS:
            raise ValueError(f"Unsupported shape: {kind}")
        if operation not in self.OPERATIONS:
            raise ValueError(f"Unsupported operation: {operation}")
        clean = {str(k): float(v) for k, v in params.items()}
        if any(not math.isfinite(v) or v <= 0 for v in clean.values()):
            raise ValueError("Dimensions must be positive finite numbers.")
        required = {
            "box": {"width", "depth", "height"},
            "cylinder": {"radius", "height"},
            "gear": {"teeth", "module", "thickness", "bore"},
        }[kind]
        if not required.issubset(clean):
            raise ValueError(f"{kind} needs: {', '.join(sorted(required))}")
        if kind == "gear" and (int(clean["teeth"]) < 4 or clean["bore"] >= clean["teeth"] * clean["module"]):
            raise ValueError("Gear needs at least 4 teeth and a bore smaller than its pitch diameter.")
        self._save()
        part = Part(name or f"{kind.title()} {len(self.parts) + 1}", kind, clean, operation)
        self.parts.append(part)
        return part

    def remove(self, index: int) -> None:
        self._save()
        del self.parts[index]
        if self.parts:
            self.parts[0].operation = "union"

    def move(self, index: int, dx: float = 0, dy: float = 0, dz: float = 0,
             rx: float = 0, ry: float = 0, rz: float = 0) -> None:
        self._save()
        p = self.parts[index]
        p.position = tuple(a + b for a, b in zip(p.position, (dx, dy, dz)))
        p.rotation = tuple(a + b for a, b in zip(p.rotation, (rx, ry, rz)))

    def toggle(self, index: int) -> None:
        self._save()
        self.parts[index].enabled = not self.parts[index].enabled

    def to_dict(self) -> dict[str, Any]:
        return {"schema": 1, "name": self.name, "parts": [asdict(p) for p in self.parts]}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Model":
        if data.get("schema") != 1 or not isinstance(data.get("parts"), list):
            raise ValueError("Unsupported or invalid CAD Pocket project.")
        model = cls(str(data.get("name") or "Imported design"))
        for raw in data["parts"]:
            p = Part(
                name=str(raw["name"]), kind=str(raw["kind"]),
                params={str(k): float(v) for k, v in raw["params"].items()},
                operation=str(raw.get("operation", "union")),
                position=tuple(float(v) for v in raw.get("position", (0, 0, 0))),
                rotation=tuple(float(v) for v in raw.get("rotation", (0, 0, 0))),
                enabled=bool(raw.get("enabled", True)),
            )
            if p.kind not in cls.KINDS or p.operation not in cls.OPERATIONS:
                raise ValueError("Project contains an unsupported feature.")
            model.parts.append(p)
        if model.parts:
            model.parts[0].operation = "union"
        return model

    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(self.to_dict(), indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: str | Path) -> "Model":
        return cls.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))

    @staticmethod
    def _shape(p: Part) -> str:
        a = p.params
        if p.kind == "box":
            return f"cube([{a['width']}, {a['depth']}, {a['height']}], center=true);"
        if p.kind == "cylinder":
            return f"cylinder(h={a['height']}, r={a['radius']}, center=true, $fn=96);"
        teeth, module = int(a["teeth"]), a["module"]
        outer = (teeth + 2) * module / 2
        inner = max(0.1, (teeth - 2.5) * module / 2)
        gear = (f"linear_extrude(height={a['thickness']}, center=true) "
                f"gear2d({teeth}, {outer}, {inner});")
        if a.get("bore", 0) > 0:
            gear = (f"difference() {{ {gear} "
                    f"cylinder(h={a['thickness'] + 0.2}, r={a['bore'] / 2}, "
                    "center=true, $fn=64); }")
        return gear

    def to_scad(self) -> str:
        lines = [
            f"// CAD Pocket project: {self.name}",
            "// Generated offline. Edit the feature tree in CAD Pocket.",
            "$fn = 64;",
            "module gear2d(teeth, outer_r, root_r) {",
            "  union() {",
            "    circle(r=root_r);",
            "    for (i = [0:teeth-1]) rotate(i*360/teeth)",
            "      translate([root_r, -outer_r*0.22]) square([outer_r-root_r, outer_r*0.44]);",
            "  }",
            "}",
        ]
        active = [p for p in self.parts if p.enabled]
        if not active:
            return "\n".join(lines + ["// No active features."])
        def part_code(p: Part) -> str:
            x, y, z = p.position
            rx, ry, rz = p.rotation
            return (f"translate([{x}, {y}, {z}]) rotate([{rx}, {ry}, {rz}]) "
                    f"{p.kind}_feature();")
        for i, p in enumerate(active):
            lines.append(f"module {p.kind}_feature() {{ {self._shape(p)} }}")
        result = part_code(active[0])
        for p in active[1:]:
            body = f"{result}\n  {part_code(p)}"
            result = f"{p.operation}() {{\n  {body}\n}}"
        lines.append(f"\n// Feature tree contains {len(active)} active feature(s).")
        lines.append(result)
        return "\n".join(lines)
