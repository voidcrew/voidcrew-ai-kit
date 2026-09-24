"""Audit directional object placement in a tg-derived TGM/DMM map.

The general check resolves each mapped /obj's inherited icon and icon_state,
then reads the DMI metadata. Objects whose selected state has visually distinct
direction frames should express orientation with a map ``dir`` override or a
direction-encoding subtype/default.

Known linear structures also receive geometry checks. These are hard errors
because their intended axis can be inferred from neighboring map tiles.

Usage:
    python check_directions.py path/to/map.dmm
    python check_directions.py path/to/new_map.dmm --strict

Default mode exits nonzero for definite errors and reports implicit directions
as warnings. ``--strict`` also makes implicit directional sprites fail, which is
appropriate for newly created maps. Existing maps can use default mode to avoid
turning an unrelated orientation backlog into the scope of a small edit.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import tomllib
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


DIRECTIONS = {
    "NORTH": 1,
    "SOUTH": 2,
    "EAST": 4,
    "WEST": 8,
    "NORTHEAST": 5,
    "NORTHWEST": 9,
    "SOUTHEAST": 6,
    "SOUTHWEST": 10,
}
DIR_NAMES = {value: name for name, value in DIRECTIONS.items()}
DMI_DIRECTION_ORDER = (2, 1, 4, 8, 6, 10, 5, 9)

TYPE_RE = re.compile(
    r"^(/[A-Za-z_][A-Za-z0-9_]*(?:/[A-Za-z_][A-Za-z0-9_]*)*)"
    r"\s*(?://.*)?$"
)
ASSIGN_RE = re.compile(
    r"^\s+(icon|icon_state|dir|parent_type)\s*=\s*(.+?)(?:\s+//.*)?$"
)
INCLUDE_RE = re.compile(
    r'^\s*#include\s+"([^"]+\.dm)"', re.IGNORECASE | re.MULTILINE
)
FILE_RE = re.compile(r"^'([^']+\.dmi)'$", re.IGNORECASE)
TYPEPATH_VALUE_RE = re.compile(
    r"^(/[A-Za-z_][A-Za-z0-9_]*(?:/[A-Za-z_][A-Za-z0-9_]*)*)$"
)


def find_repo_root(starts: Iterable[Path]) -> Path:
    for start in starts:
        current = start.resolve()
        if current.is_file():
            current = current.parent
        while True:
            if (current / "tools" / "mapmerge2").is_dir():
                return current
            if current.parent == current:
                break
            current = current.parent
    raise SystemExit("run from inside a tg-derived repo (needs tools/mapmerge2)")


def default_dme(repo: Path) -> Path:
    spaceman = repo / "SpacemanDMM.toml"
    if spaceman.is_file():
        try:
            configured = tomllib.loads(spaceman.read_text(encoding="utf-8")).get(
                "environment"
            )
            if configured:
                candidate = repo / configured
                if candidate.is_file():
                    return candidate
        except (OSError, tomllib.TOMLDecodeError):
            pass

    preferred = repo / "tgstation.dme"
    if preferred.is_file():
        return preferred
    candidates = sorted(repo.glob("*.dme"))
    if len(candidates) == 1:
        return candidates[0]
    raise SystemExit("could not choose a .dme; pass --dme explicitly")


def dm_source_files(repo: Path, dme_path: Path) -> list[Path]:
    try:
        text = dme_path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError as error:
        raise SystemExit(f"could not read environment {dme_path}: {error}") from error

    result: list[Path] = []
    seen: set[Path] = set()
    for match in INCLUDE_RE.finditer(text):
        relative = match.group(1).replace("\\", "/")
        candidate = (dme_path.parent / relative).resolve()
        if candidate.is_file() and candidate not in seen:
            result.append(candidate)
            seen.add(candidate)
    if not result:
        raise SystemExit(f"no .dm includes found in {dme_path}")
    return result


def parent_path(path: str) -> str | None:
    if path.count("/") <= 1:
        return None
    return path.rsplit("/", 1)[0]


def parse_typepath(raw: str | None) -> str | None:
    if raw is None:
        return None
    match = TYPEPATH_VALUE_RE.fullmatch(raw.strip())
    return match.group(1) if match else None


class TypeDatabase:
    """Small static resolver for map-time icon, icon_state, and dir values."""

    def __init__(self) -> None:
        self.variables: dict[str, dict[str, str]] = defaultdict(dict)

    @classmethod
    def from_sources(cls, sources: Iterable[Path]) -> "TypeDatabase":
        database = cls()
        for source in sources:
            current_type: str | None = None
            try:
                lines = source.read_text(
                    encoding="utf-8-sig", errors="replace"
                ).splitlines()
            except OSError:
                continue
            for line in lines:
                if line.startswith("/"):
                    match = TYPE_RE.fullmatch(line)
                    current_type = match.group(1) if match else None
                    if current_type is not None:
                        database.variables.setdefault(current_type, {})
                    continue
                if current_type is None:
                    continue
                assignment = ASSIGN_RE.match(line)
                if assignment:
                    database.variables[current_type][assignment.group(1)] = (
                        assignment.group(2).strip()
                    )
        return database

    def _nearest_declared(self, path: str | None) -> str | None:
        while path:
            if path in self.variables:
                return path
            path = parent_path(path)
        return None

    def lineage(self, path: str) -> Iterable[str]:
        cursor: str | None = path
        seen: set[str] = set()
        while cursor:
            declared = self._nearest_declared(cursor)
            if declared is None or declared in seen:
                return
            seen.add(declared)
            yield declared
            explicit_parent = parse_typepath(
                self.variables[declared].get("parent_type")
            )
            cursor = explicit_parent or parent_path(declared)

    def resolve(self, path: str, variable: str) -> tuple[str | None, str | None]:
        for declared in self.lineage(path):
            if variable in self.variables[declared]:
                return self.variables[declared][variable], declared
        return None, None


def parse_dm_string(raw: str | None) -> str | None:
    if raw is None:
        return None
    raw = raw.strip()
    if len(raw) < 2 or not (raw.startswith('"') and raw.endswith('"')):
        return None
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return raw[1:-1].replace(r'\"', '"').replace(r"\\", "\\")


def parse_icon_file(raw: str | None) -> str | None:
    if raw is None:
        return None
    match = FILE_RE.fullmatch(raw.strip())
    return match.group(1).replace("\\", "/") if match else None


def parse_direction(raw: str | None) -> int | None:
    if raw is None:
        return None
    expression = raw.strip().upper().replace(" ", "")
    while expression.startswith("(") and expression.endswith(")"):
        expression = expression[1:-1]
    try:
        return int(expression, 0)
    except ValueError:
        pass
    value = 0
    for part in expression.split("|"):
        if part in DIRECTIONS:
            value |= DIRECTIONS[part]
            continue
        try:
            value |= int(part, 0)
        except ValueError:
            return None
    return value


def direction_from_path(path: str) -> int | None:
    parts = [part.lower() for part in path.split("/") if part]
    for index, part in enumerate(parts[:-1]):
        if part == "directional":
            encoded = parts[index + 1].upper()
            if encoded in DIRECTIONS:
                return DIRECTIONS[encoded]
    if parts and parts[-1].upper() in DIRECTIONS:
        return DIRECTIONS[parts[-1].upper()]
    return None


@dataclass(frozen=True)
class IconDirectionInfo:
    state_name: str
    directions: int
    visually_distinct: bool


class IconCatalog:
    def __init__(self, repo: Path) -> None:
        self.repo = repo
        self._icons: dict[str, object | None] = {}

    def state_info(
        self, icon_relative: str, state_name: str | None
    ) -> IconDirectionInfo | None:
        from tools.dmi import Dmi

        if icon_relative not in self._icons:
            icon_path = self.repo / icon_relative
            try:
                self._icons[icon_relative] = Dmi.from_file(icon_path)
            except (OSError, AssertionError, KeyError, NotImplementedError):
                self._icons[icon_relative] = None
        dmi = self._icons[icon_relative]
        if dmi is None:
            return None

        try:
            state = dmi.default_state if state_name is None else dmi.get_state(state_name)
        except (IndexError, KeyError):
            return None
        if state.dirs <= 1:
            return IconDirectionInfo(state.name, state.dirs, False)

        signatures: list[tuple[bytes, ...]] = []
        for direction_index in range(state.dirs):
            frames = []
            for frame_index in range(state.framecount):
                image = state.frames[frame_index * state.dirs + direction_index]
                frames.append(hashlib.sha1(image.tobytes()).digest())
            signatures.append(tuple(frames))
        return IconDirectionInfo(
            state.name, state.dirs, len(set(signatures)) > 1
        )


@dataclass
class Placement:
    coord: tuple[int, int, int]
    key: str
    path: str
    atom: str
    variables: dict[str, str]
    direction: int | None
    direction_raw: str | None
    direction_is_intentional: bool
    icon: str | None
    icon_state: str | None
    dmi_directions: int | None
    visually_directional: bool


def has_type_direction_intent(source_type: str | None) -> bool:
    return source_type not in {None, "/atom", "/atom/movable", "/obj"}


def analyze_placements(map_data, type_db: TypeDatabase, icons: IconCatalog, dmmlib):
    placements: list[Placement] = []
    for coord, key_number in map_data.grid.items():
        key = dmmlib.num_to_key(key_number, map_data.key_length)
        for atom in map_data.dictionary[key_number]:
            if not atom.startswith("/obj"):
                continue
            path, variables = dmmlib.parse_map_atom(atom)

            icon_raw = variables.get("icon")
            if icon_raw is None:
                icon_raw, _ = type_db.resolve(path, "icon")
            icon = parse_icon_file(icon_raw)

            state_raw = variables.get("icon_state")
            if state_raw is None:
                state_raw, _ = type_db.resolve(path, "icon_state")
            icon_state = parse_dm_string(state_raw)

            state_info = icons.state_info(icon, icon_state) if icon else None
            visually_directional = bool(
                state_info
                and state_info.directions > 1
                and state_info.visually_distinct
            )

            direction_raw = variables.get("dir")
            map_direction = direction_raw is not None
            direction_source = "<map>" if map_direction else None
            if direction_raw is None:
                direction_raw, direction_source = type_db.resolve(path, "dir")
            encoded_direction = direction_from_path(path)
            direction = (
                parse_direction(variables["dir"])
                if map_direction
                else encoded_direction
                if encoded_direction is not None
                else parse_direction(direction_raw)
            )
            if direction is None and not map_direction and direction_raw is None:
                direction = DIRECTIONS["SOUTH"]  # BYOND /atom default

            intentional = (
                map_direction
                or encoded_direction is not None
                or has_type_direction_intent(direction_source)
            )
            placements.append(
                Placement(
                    coord=(coord[0], coord[1], coord[2]),
                    key=key,
                    path=path,
                    atom=atom,
                    variables=variables,
                    direction=direction,
                    direction_raw=variables.get("dir") if map_direction else direction_raw,
                    direction_is_intentional=intentional,
                    icon=icon,
                    icon_state=state_info.state_name if state_info else icon_state,
                    dmi_directions=state_info.directions if state_info else None,
                    visually_directional=visually_directional,
                )
            )
    return placements


def format_coords(coords: Iterable[tuple[int, int, int]], limit: int = 6) -> str:
    ordered = sorted(coords)
    shown = ", ".join(f"({x},{y},{z})" for x, y, z in ordered[:limit])
    if len(ordered) > limit:
        shown += f", +{len(ordered) - limit} more"
    return shown


def direction_name(direction: int | None, raw: str | None = None) -> str:
    if direction in DIR_NAMES:
        return DIR_NAMES[direction]
    if direction is not None:
        return str(direction)
    return raw or "unresolved"


def fence_axis_errors(placements: list[Placement]):
    prefix = "/obj/structure/fence"
    excluded_segments = {"corner", "post"}
    fences = [
        placement
        for placement in placements
        if (placement.path == prefix or placement.path.startswith(prefix + "/"))
        and not excluded_segments.intersection(placement.path.split("/"))
    ]
    occupied = {placement.coord for placement in fences}
    grouped: dict[tuple[str, str, str, str], list[tuple[int, int, int]]] = defaultdict(list)
    for placement in fences:
        x, y, z = placement.coord
        horizontal_neighbors = (x - 1, y, z) in occupied or (x + 1, y, z) in occupied
        vertical_neighbors = (x, y - 1, z) in occupied or (x, y + 1, z) in occupied
        if horizontal_neighbors == vertical_neighbors:
            continue  # isolated or junction: geometry does not prove one axis

        expected = "east-west" if horizontal_neighbors else "north-south"
        if placement.direction in {4, 8}:
            actual = "east-west"
        elif placement.direction in {1, 2}:
            actual = "north-south"
        else:
            actual = "non-cardinal"
        if actual != expected:
            grouped[
                (
                    placement.key,
                    placement.path,
                    expected,
                    direction_name(placement.direction, placement.direction_raw),
                )
            ].append(placement.coord)
    return grouped


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("map", type=Path, help="TGM/DMM map to audit")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="fail when a visually directional object relies on an implicit dir",
    )
    parser.add_argument("--dme", type=Path, help="environment file (auto-detected by default)")
    parser.add_argument("--z", type=int, help="audit only one z-level")
    args = parser.parse_args()

    map_path = args.map.resolve()
    repo = find_repo_root((Path.cwd(), map_path))
    sys.path.insert(0, str(repo))
    sys.path.insert(0, str(repo / "tools" / "mapmerge2"))
    import dmm as dmmlib

    dme_path = args.dme
    if dme_path is None:
        dme_path = default_dme(repo)
    elif not dme_path.is_absolute():
        dme_path = repo / dme_path
    dme_path = dme_path.resolve()

    try:
        map_data = dmmlib.DMM.from_file(map_path)
    except (OSError, ValueError, AssertionError) as error:
        raise SystemExit(f"could not parse map {map_path}: {error}") from error

    type_db = TypeDatabase.from_sources(dm_source_files(repo, dme_path))
    placements = analyze_placements(map_data, type_db, IconCatalog(repo), dmmlib)
    if args.z is not None:
        placements = [placement for placement in placements if placement.coord[2] == args.z]

    errors: list[str] = []
    warnings: list[str] = []

    invalid_groups: dict[tuple[str, str, str], list[tuple[int, int, int]]] = defaultdict(list)
    implicit_groups: dict[
        tuple[str, str, str | None, str | None, int | None],
        list[tuple[int, int, int]],
    ] = defaultdict(list)
    directional_count = 0
    for placement in placements:
        if not placement.visually_directional:
            continue
        directional_count += 1
        allowed = set(DMI_DIRECTION_ORDER[: placement.dmi_directions])
        if "dir" in placement.variables and placement.direction not in allowed:
            invalid_groups[
                (
                    placement.key,
                    placement.path,
                    direction_name(placement.direction, placement.direction_raw),
                )
            ].append(placement.coord)
        if not placement.direction_is_intentional:
            implicit_groups[
                (
                    placement.key,
                    placement.path,
                    placement.icon,
                    placement.icon_state,
                    placement.dmi_directions,
                )
            ].append(placement.coord)

    for (key, path, direction), coords in sorted(invalid_groups.items()):
        errors.append(
            f'key "{key}" {path} has invalid explicit dir {direction} at '
            f"{format_coords(coords)}"
        )

    for (key, path, expected, actual), coords in sorted(
        fence_axis_errors(placements).items()
    ):
        errors.append(
            f'key "{key}" {path} forms an {expected} fence run but uses dir '
            f"{actual} at {format_coords(coords)}"
        )

    for (key, path, icon, state, dirs), coords in sorted(implicit_groups.items()):
        warnings.append(
            f'key "{key}" {path} uses directional sprite '
            f"{icon!r}:{state!r} ({dirs} dirs) without mapped/type-encoded "
            f"orientation at {format_coords(coords)}"
        )

    try:
        display_map = map_path.relative_to(repo)
    except ValueError:
        display_map = map_path
    try:
        display_dme = dme_path.relative_to(repo)
    except ValueError:
        display_dme = dme_path
    print(f"direction audit: {display_map} (environment: {display_dme})")
    for problem in errors:
        print(f"ERROR: {problem}")
    for problem in warnings:
        print(f"WARNING: {problem}")
    print(
        f"summary: {len(placements)} object placements scanned; "
        f"{directional_count} use visually directional DMI states; "
        f"{len(errors)} errors; {len(warnings)} implicit-orientation groups"
    )
    print(
        "note: dynamic icon states and context-only facing still require source and "
        "render inspection"
    )

    return 1 if errors or (args.strict and warnings) else 0


if __name__ == "__main__":
    raise SystemExit(main())
