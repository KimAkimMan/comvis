"""Pembersihan, anotasi, split berkelompok, dan ekspor YOLO milik Hakim.

Path manifest relatif terhadap root proyek. data.yaml portabel, sedangkan
load_handoff() membuat YAML absolut sementara pada runtime. Tidak ada unduhan
bobot, training, atau modifikasi dataset/ dan outputs/eda/.
"""

from __future__ import annotations

import csv
import hashlib
import importlib.metadata
import json
import math
import os
import platform
import random
import shutil
import tempfile
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path, PurePosixPath
from typing import Any

import PIL
import yaml
from PIL import Image, ImageOps

CLASS_NAMES = ("leopard", "jaguar", "cheetah")
FOLDERS = {"AFRICAN LEOPARD": "leopard", "JAGUAR": "jaguar", "CHEETAH": "cheetah"}
SPLITS = ("train", "val", "test")
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}
PACKAGE_DIR = Path(__file__).resolve().parent
OUTPUT_REL = Path("outputs/preprocessing")
DATASET_REL = Path("dataset_yolo")
OWNER = "preprocessing_hakim_v1"
LIMITATIONS = [
    "Anotasi visual awal oleh asisten, belum diperiksa manusia atau ahli taksonomi.",
    "Batas kotak dan objek tertutup/bertumpuk masih dapat memerlukan penyempurnaan.",
    "Label folder dipertahankan selain koreksi eksplisit. Kesalahan kelas lain dapat tersisa.",
    "Pengelompokan foto terkait bersifat konservatif, tanpa metadata fotografer/sumber asli.",
    "Resolusi sumber 224 x 224 membatasi detail. Resize 640 tidak menambah informasi.",
]


@dataclass(frozen=True)
class Settings:
    seed: int = 42
    ratios: tuple[float, float, float] = (0.70, 0.15, 0.15)
    imgsz: int = 640

    def __post_init__(self):
        if len(self.ratios) != 3 or any(not math.isfinite(x) or x <= 0 for x in self.ratios):
            raise ValueError("Rasio train/val/test harus tiga angka positif dan hingga.")
        if not math.isclose(sum(self.ratios), 1.0, abs_tol=1e-9):
            raise ValueError("Jumlah rasio split harus 1.")
        if isinstance(self.seed, bool) or not isinstance(self.seed, int):
            raise ValueError("Seed harus integer.")
        if isinstance(self.imgsz, bool) or not isinstance(self.imgsz, int) or self.imgsz <= 0 or self.imgsz % 32:
            raise ValueError("imgsz harus integer positif kelipatan 32.")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def digest_json(value: Any) -> str:
    encoded = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def project_path(root: Path, relative: str | Path) -> Path:
    """Tolak path absolut, traversal, backslash, serta symlink keluar root."""
    root = Path(root).resolve()
    text = str(relative)
    posix = PurePosixPath(text)
    if not text or chr(92) in text or ":" in text or posix.is_absolute() or ".." in posix.parts:
        raise ValueError(f"Path proyek tidak aman {text!r}")
    path = (root / Path(*posix.parts)).resolve()
    if not path.is_relative_to(root) or path == root:
        raise ValueError(f"Path keluar root proyek {text!r}")
    return path


def read_csv(path: Path) -> list[dict[str, str]]:
    with Path(path).open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or len(reader.fieldnames) != len(set(reader.fieldnames)):
            raise ValueError(f"Header CSV hilang/duplikat pada {path}")
        rows = list(reader)
        if any(None in row or any(v is None for v in row.values()) for row in rows):
            raise ValueError(f"Jumlah kolom CSV tidak konsisten pada {path}")
        return rows


def atomic_text(path: Path, text: str):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix=".hakim_", dir=path.parent)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def write_json(path: Path, value: Any):
    atomic_text(path, json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n")


def write_csv(path: Path, rows: list[dict], fields: list[str]):
    import io

    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    atomic_text(path, buffer.getvalue())


def environment_versions() -> dict:
    versions = {"python": platform.python_version(), "Pillow": PIL.__version__, "PyYAML": yaml.__version__}
    for package in ("ultralytics", "torch", "numpy", "ipykernel"):
        try:
            versions[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            versions[package] = None
    return versions


def load_inputs(root: Path, annotations_path: Path | None = None, groups_path: Path | None = None) -> dict:
    root = Path(root).resolve()
    inventory_path = root / "outputs/eda/image_inventory.csv"
    findings_path = root / "outputs/eda/temuan_eda.csv"
    pairs_path = root / "outputs/eda/duplicate_pairs.csv"
    annotations_path = Path(annotations_path or root / "preprocessing_hakim/annotations.json").resolve()
    groups_path = Path(groups_path or root / "preprocessing_hakim/related_groups.json").resolve()
    for path in (inventory_path, findings_path, pairs_path, annotations_path, groups_path):
        if not path.is_file():
            raise FileNotFoundError(f"Input preprocessing belum tersedia {path}")
    inventory, findings, pairs = (read_csv(p) for p in (inventory_path, findings_path, pairs_path))
    required = {"filepath", "class_name", "sha256", "readable"}
    if not inventory or not required.issubset(inventory[0]):
        raise ValueError(f"Inventaris harus memiliki kolom {sorted(required)}")
    paths = [r["filepath"] for r in inventory]
    if len(paths) != len(set(paths)):
        raise ValueError("Inventaris memuat filepath duplikat.")
    for row in inventory:
        path = project_path(root, row["filepath"])
        parts = PurePosixPath(row["filepath"]).parts
        if len(parts) != 3 or parts[0] != "dataset" or FOLDERS.get(parts[1]) != row["class_name"]:
            raise ValueError(f"Folder/kelas sumber tidak cocok {row['filepath']}")
        if not path.is_file():
            raise FileNotFoundError(path)
    disk_paths = {p.relative_to(root).as_posix() for p in (root / "dataset").rglob("*")
                  if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS}
    if disk_paths != set(paths):
        raise ValueError("Isi dataset berbeda dari inventaris EDA. Perbarui inventaris sebelum memproses data baru.")
    for row in findings:
        if not {"filepath", "issue_type", "description", "recommendation"}.issubset(row) or row["filepath"] not in disk_paths:
            raise ValueError("Temuan EDA memuat kolom/path tidak dikenal.")
    for row in pairs:
        if not {"filepath_a", "filepath_b"}.issubset(row) or any(row[k] not in disk_paths for k in ("filepath_a", "filepath_b")):
            raise ValueError("Pasangan EDA memuat kolom/path tidak dikenal.")
    annotations = json.loads(annotations_path.read_text(encoding="utf-8"))
    groups = json.loads(groups_path.read_text(encoding="utf-8"))
    if annotations.get("schema_version") != 1 or groups.get("schema_version") != 1:
        raise ValueError("Versi skema anotasi/grup tidak didukung.")
    if set(annotations.get("images", {})) != disk_paths:
        missing = sorted(disk_paths - set(annotations.get("images", {})))
        raise ValueError(f"Cakupan anotasi berbeda dari inventaris. Belum ditinjau {missing[:5]}")
    expected_pairs = {tuple(sorted((r["filepath_a"], r["filepath_b"]))) for r in pairs}
    reviewed_pairs = {tuple(sorted(g)) for g in groups.get("eda_groups", [])}
    if expected_pairs != reviewed_pairs:
        raise ValueError("Daftar pasangan EDA berubah. Catat tinjauan pasangan baru dalam related_groups.json.")
    return {
        "root": root, "inventory": inventory, "findings": findings, "pairs": pairs,
        "annotations": annotations, "groups": groups,
        "input_paths": {key: path.relative_to(root).as_posix() for key, path in
                        (("inventory", inventory_path), ("findings", findings_path),
                         ("pairs", pairs_path), ("annotations", annotations_path), ("groups", groups_path))},
        "input_hashes": {"inventory": sha256_file(inventory_path), "findings": sha256_file(findings_path),
                         "pairs": sha256_file(pairs_path), "annotations": sha256_file(annotations_path),
                         "groups": sha256_file(groups_path)},
    }


def validate_objects(objects: list, width: int, height: int, verified_negative: bool = False) -> list[dict]:
    if not isinstance(objects, list):
        raise ValueError("Objects harus berupa list.")
    if not objects and not verified_negative:
        raise ValueError("Anotasi kosong belum boleh dianggap gambar negatif.")
    seen, result = set(), []
    for item in objects:
        if not isinstance(item, dict):
            raise ValueError("Setiap objek harus berupa dictionary.")
        label, box = item.get("class_id"), item.get("xyxy")
        if isinstance(label, bool) or not isinstance(label, int) or label not in range(len(CLASS_NAMES)):
            raise ValueError(f"class_id tidak valid {label!r}")
        if not isinstance(box, list) or len(box) != 4 or any(
            isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) for v in box
        ):
            raise ValueError(f"Kotak harus berisi empat angka hingga {box!r}")
        x1, y1, x2, y2 = map(float, box)
        if not (0 <= x1 < x2 <= width and 0 <= y1 < y2 <= height):
            raise ValueError(f"Kotak keluar gambar/luas nol {box!r} pada ukuran {(width, height)}")
        key = (label, x1, y1, x2, y2)
        if key in seen:
            raise ValueError("Baris kotak identik muncul dua kali.")
        seen.add(key)
        result.append({"class_id": label, "xyxy": [x1, y1, x2, y2]})
    return result


def select_records(inputs: dict) -> tuple[list[dict], list[dict]]:
    root, annotations = inputs["root"], inputs["annotations"]
    issues = defaultdict(list)
    for finding in inputs["findings"]:
        issues[finding["filepath"]].append(finding["issue_type"])
    records, cleaning, exact = [], [], {}
    for row in sorted(inputs["inventory"], key=lambda r: r["filepath"]):
        relative = row["filepath"]
        path = project_path(root, relative)
        review = annotations["images"][relative]
        digest = sha256_file(path)
        if digest != row["sha256"] or digest != review.get("source_sha256"):
            raise ValueError(f"Hash sumber berubah sejak EDA/anotasi {relative}")
        if review.get("source_class") != row["class_name"]:
            raise ValueError(f"Kelas sumber anotasi tidak cocok {relative}")
        decision = review.get("decision")
        if decision not in {"keep", "exclude", "negative"} or not review.get("reason", "").strip():
            raise ValueError(f"Keputusan/alasan tinjauan belum lengkap {relative}")
        base = {"filepath": relative, "action": decision, "original_class": row["class_name"],
                "final_class": "", "reason": review["reason"],
                "issue_types": "|".join(sorted(set(issues[relative]))), "duplicate_of": "",
                "annotation_method": annotations.get("method", "unknown"),
                "human_reviewed": bool(review.get("human_reviewed", annotations.get("human_reviewed", False)))}
        try:
            with Image.open(path) as image:
                image.verify()
            with Image.open(path) as source:
                orientation = source.getexif().get(274, 1)
                original_mode, original_format = source.mode, source.format
                image = ImageOps.exif_transpose(source).convert("RGB")
                image.load()
                width, height = image.size
                pixel_hash = hashlib.sha256(f"RGB:{width}x{height}:".encode() + image.tobytes()).hexdigest()
        except (OSError, ValueError, SyntaxError) as exc:
            if decision != "exclude":
                raise ValueError(f"Gambar tidak dapat dibaca dan belum dikeluarkan {relative}") from exc
            base["reason"] += f" Pemeriksaan runtime gagal ({type(exc).__name__})."
            cleaning.append(base)
            continue
        if decision == "exclude":
            if review.get("objects"):
                raise ValueError(f"Gambar exclude masih memiliki kotak {relative}")
            cleaning.append(base)
            continue
        negative = decision == "negative" and review.get("verified_negative") is True
        objects = validate_objects(review.get("objects"), width, height, verified_negative=negative)
        if negative and objects:
            raise ValueError(f"Gambar negatif masih memiliki objek {relative}")
        labels = sorted({o["class_id"] for o in objects})
        base["final_class"] = "|".join(CLASS_NAMES[i] for i in labels) if labels else "negative"
        if labels and labels != [CLASS_NAMES.index(row["class_name"])]:
            base["action"] = "relabel"
        if pixel_hash in exact:
            previous = exact[pixel_hash]
            if previous["objects"] != objects:
                raise ValueError(f"Anotasi bertentangan pada duplikat identik {relative} dan {previous['source_filepath']}")
            base.update(action="exclude_exact_duplicate", duplicate_of=previous["source_filepath"],
                        reason="Piksel identik dengan gambar terpilih. Satu salinan dipakai sebelum split.")
            cleaning.append(base)
            continue
        record = {"source_filepath": relative, "source_class": row["class_name"], "source_sha256": digest,
                  "pixel_sha256": pixel_hash, "width": width, "height": height, "objects": objects,
                  "class_ids": labels, "class_name": base["final_class"], "verified_negative": negative,
                  "copy_original": original_mode == "RGB" and orientation in (None, 1) and original_format in {"JPEG", "PNG"},
                  "extension": path.suffix.lower() if original_mode == "RGB" and orientation in (None, 1)
                               and original_format in {"JPEG", "PNG"} else ".png",
                  "human_reviewed": base["human_reviewed"]}
        records.append(record)
        exact[pixel_hash] = record
        cleaning.append(base)
    if not records:
        raise ValueError("Tidak ada gambar yang lolos pembersihan.")
    return records, cleaning


def group_records(records: list[dict], inputs: dict) -> tuple[list[dict], list[dict]]:
    paths = sorted(row["filepath"] for row in inputs["inventory"])
    parent = {path: path for path in paths}

    def find(path):
        while parent[path] != path:
            parent[path] = parent[parent[path]]
            path = parent[path]
        return path

    def union(a, b):
        a, b = find(a), find(b)
        if a != b:
            parent[max(a, b)] = min(a, b)

    pairs_review = []
    source_groups = inputs["groups"]
    for kind, groups in (("eda_visual_review", source_groups.get("eda_groups", [])),
                         ("additional_visual_review", source_groups.get("groups", []))):
        for group in groups:
            if not isinstance(group, list) or len(group) < 2 or len(group) != len(set(group)) or any(p not in parent for p in group):
                raise ValueError(f"Grup sumber tidak valid {group!r}")
            for other in group[1:]:
                union(group[0], other)
                pairs_review.append({"filepath_a": group[0], "filepath_b": other, "origin": kind,
                                     "decision": "group_conservatively", "reason": source_groups["reason"],
                                     "human_reviewed": False})
    buckets = defaultdict(list)
    for path in paths:
        buckets[find(path)].append(path)
    group_ids = {}
    for members in buckets.values():
        group_id = ("grp_" if len(members) > 1 else "src_") + digest_json(sorted(members))[:16]
        for member in members:
            group_ids[member] = group_id
    result = [dict(record, group_id=group_ids[record["source_filepath"]]) for record in records]
    return result, pairs_review


def target_counts(total: int, ratios: tuple[float, ...]) -> list[int]:
    raw = [total * ratio for ratio in ratios]
    counts = [math.floor(x) for x in raw]
    order = sorted(range(len(ratios)), key=lambda i: (-(raw[i] - counts[i]), i))
    for i in order[: total - sum(counts)]:
        counts[i] += 1
    return counts


def assign_splits(records: list[dict], settings: Settings = Settings(), previous: list[dict] | None = None) -> list[dict]:
    """Alokasi deterministik dengan stratifikasi kehadiran kelas dan grup utuh."""
    records = sorted(records, key=lambda r: r["source_filepath"])
    if not records or len({r["source_filepath"] for r in records}) != len(records):
        raise ValueError("Data split kosong atau memuat sumber ganda.")
    if previous is not None:
        lookup = {r["source_filepath"]: r for r in previous}
        if len(lookup) != len(previous) or set(lookup) != {r["source_filepath"] for r in records}:
            raise ValueError("Pilihan data berbeda dari manifest tersimpan. Gunakan rebuild_split=True untuk versi data baru.")
        result = []
        for record in records:
            old = lookup[record["source_filepath"]]
            if old["source_sha256"] != record["source_sha256"] or old["group_id"] != record["group_id"] or old["split"] not in SPLITS:
                raise ValueError("Hash/grup/split berbeda dari manifest tersimpan.")
            result.append(dict(record, split=old["split"]))
        audit_split(result)
        return result
    grouped = defaultdict(list)
    for record in records:
        grouped[record["group_id"]].append(record)
    if len(grouped) < 3:
        raise ValueError("Setidaknya tiga grup sumber diperlukan untuk train/val/test.")
    totals = [len(records)] + [sum(i in r["class_ids"] for r in records) for i in range(3)]
    targets = [target_counts(total, settings.ratios) for total in totals]
    vectors = {g: [len(rows)] + [sum(i in r["class_ids"] for r in rows) for i in range(3)]
               for g, rows in grouped.items()}
    counts = [[0] * 4 for _ in SPLITS]
    rng = random.Random(settings.seed)
    order = sorted(grouped)
    rng.shuffle(order)
    order.sort(key=lambda g: -len(grouped[g]))
    assignment = {}

    def cost_change(split, vector, sign=1):
        return sum(((counts[split][i] + sign * vector[i] - targets[i][split]) ** 2
                    - (counts[split][i] - targets[i][split]) ** 2) / max(targets[i][split], 1)
                   for i in range(4))

    def update(split, vector, sign):
        for i in range(4):
            counts[split][i] += sign * vector[i]

    for group in order:
        vector = vectors[group]
        split = min(range(3), key=lambda s: (cost_change(s, vector), s))
        assignment[group] = split
        update(split, vector, 1)
    # Perbaikan lokal mempertahankan grup, tanpa memakai hasil eksperimen.
    for _ in range(20):
        improved = False
        for group in order:
            old, vector = assignment[group], vectors[group]
            if counts[old][0] <= vector[0]:
                continue
            for new in range(3):
                if new == old:
                    continue
                delta = cost_change(old, vector, -1) + cost_change(new, vector, 1)
                if delta < -1e-12:
                    update(old, vector, -1)
                    update(new, vector, 1)
                    assignment[group] = new
                    improved = True
                    break
        if not improved:
            break
    result = [dict(r, split=SPLITS[assignment[r["group_id"]]]) for r in records]
    audit_split(result)
    return result


def audit_split(records: list[dict]) -> dict:
    paths, groups, pixels, hashes = set(), {}, {}, {}
    counts = Counter()
    for row in records:
        path, group, split = row["source_filepath"], row["group_id"], row.get("split")
        if split not in SPLITS or path in paths or not group:
            raise ValueError("Sumber/split/grup tidak valid atau satu gambar mendapat dua split.")
        paths.add(path)
        counts[split] += 1
        for lookup, key in ((groups, group), (pixels, row.get("pixel_sha256")), (hashes, row.get("source_sha256"))):
            if key and key in lookup and lookup[key] != split:
                raise ValueError(f"Kebocoran antarsplit terdeteksi pada {key}")
            if key:
                lookup[key] = split
    if set(counts) != set(SPLITS):
        raise ValueError("Train/val/test harus semuanya memiliki gambar.")
    return {"images": len(paths), "split_images": {s: counts[s] for s in SPLITS},
            "groups": len(groups), "group_leakage": 0, "source_hash_leakage": 0, "pixel_hash_leakage": 0}


def yolo_text(objects: list[dict], width: int, height: int, verified_negative: bool = False) -> str:
    objects = validate_objects(objects, width, height, verified_negative)
    lines = []
    for obj in objects:
        x1, y1, x2, y2 = obj["xyxy"]
        values = ((x1 + x2) / (2 * width), (y1 + y2) / (2 * height), (x2 - x1) / width, (y2 - y1) / height)
        lines.append(str(obj["class_id"]) + " " + " ".join(f"{v:.10f}" for v in values))
    return "\n".join(lines) + ("\n" if lines else "")


def parse_yolo(text: str, width: int, height: int, verified_negative: bool = False) -> list[dict]:
    objects = []
    for line in text.splitlines():
        if not line.strip():
            continue
        columns = line.split()
        if len(columns) != 5:
            raise ValueError("Setiap baris label YOLO harus lima kolom.")
        if not columns[0].isdigit():
            raise ValueError("class_id YOLO harus integer nonnegatif.")
        label = int(columns[0])
        try:
            x, y, w, h = map(float, columns[1:])
        except ValueError as exc:
            raise ValueError("Koordinat YOLO harus numerik.") from exc
        if not all(math.isfinite(v) for v in (x, y, w, h)) or not (0 <= x <= 1 and 0 <= y <= 1 and 0 < w <= 1 and 0 < h <= 1):
            raise ValueError("Koordinat YOLO harus hingga dan ternormalisasi dengan luas positif.")
        x1, y1, x2, y2 = (x - w / 2) * width, (y - h / 2) * height, (x + w / 2) * width, (y + h / 2) * height
        tolerance = 1e-7 * max(width, height)
        if x1 < -tolerance or y1 < -tolerance or x2 > width + tolerance or y2 > height + tolerance:
            raise ValueError("Tepi kotak YOLO keluar gambar.")
        objects.append({"class_id": label, "xyxy": [max(0.0, x1), max(0.0, y1), min(float(width), x2), min(float(height), y2)]})
    return validate_objects(objects, width, height, verified_negative)


def make_manifest(records: list[dict]) -> list[dict]:
    manifest = []
    for row in records:
        prefix = row["class_name"].replace("|", "_")
        stem = f"{prefix}_{Path(row['source_filepath']).stem}_{row['source_sha256'][:12]}"
        manifest.append({
            "filepath": f"dataset_yolo/images/{row['split']}/{stem}{row['extension']}",
            "label_path": f"dataset_yolo/labels/{row['split']}/{stem}.txt",
            "split": row["split"], "group_id": row["group_id"], "source_filepath": row["source_filepath"],
            "source_class": row["source_class"], "class_name": row["class_name"],
            "source_sha256": row["source_sha256"], "pixel_sha256": row["pixel_sha256"],
            "width": row["width"], "height": row["height"], "n_objects": len(row["objects"]),
            "verified_negative": row["verified_negative"], "human_reviewed": row["human_reviewed"],
        })
    if len({r["filepath"] for r in manifest}) != len(manifest) or len({r["label_path"] for r in manifest}) != len(manifest):
        raise ValueError("Nama gambar/label hasil ekspor bertabrakan.")
    return manifest


def preprocessing_config(records: list[dict], settings: Settings, inputs: dict) -> dict:
    summary = audit_split(records)
    split_classes = {s: {name: sum(r["split"] == s and i in r["class_ids"] for r in records)
                         for i, name in enumerate(CLASS_NAMES)} for s in SPLITS}
    object_counts = {s: dict(Counter(CLASS_NAMES[o["class_id"]] for r in records if r["split"] == s for o in r["objects"])) for s in SPLITS}
    train_args = {
        "imgsz": settings.imgsz, "seed": settings.seed, "deterministic": True,
        "hsv_h": 0.015, "hsv_s": 0.15, "hsv_v": 0.15, "degrees": 5.0, "translate": 0.05,
        "scale": 0.30, "shear": 0.0, "perspective": 0.0, "fliplr": 0.5, "flipud": 0.0,
        "mosaic": 0.5, "close_mosaic": 15, "mixup": 0.0, "cutmix": 0.0, "copy_paste": 0.0, "bgr": 0.0,
    }
    return {
        "schema_version": 1, "owner": OWNER, "seed": settings.seed,
        "split_ratios": dict(zip(SPLITS, settings.ratios)),
        "split_target_images": dict(zip(SPLITS, target_counts(len(records), settings.ratios))),
        "split_actual_images": summary["split_images"],
        "split_actual_ratios": {s: summary["split_images"][s] / len(records) for s in SPLITS},
        "images_per_class_per_split": split_classes, "objects_per_class_per_split": object_counts,
        "split_method": "grouped_stratification_by_image_class_presence_then_local_improvement",
        "split_authority": "data_manifest.csv", "manifest_path_base": "project_root",
        "dataset_path_base": "project_root", "input_hashes": inputs["input_hashes"],
        "input_paths": inputs["input_paths"],
        "input": {"color_mode": "RGB", "imgsz": settings.imgsz, "stored_resolution": "source",
                  "runtime_geometry": "Ultralytics resize/letterbox beserta bounding box",
                  "normalization": "Ultralytics uint8 RGB ke float /255, satu kali"},
        "train_args": train_args, "evaluation_args": {"imgsz": settings.imgsz, "augment": False, "rect": True},
        "augmentation_scope": "train_only_runtime_after_split",
        "modeling_reference": {"architecture": "yolo26n.yaml", "pretrained": False, "training_executed": False},
        "annotations": {"method": inputs["annotations"].get("method"),
                        "human_reviewed": all(r["human_reviewed"] for r in records),
                        "objects": sum(len(r["objects"]) for r in records)},
        "limitations": LIMITATIONS,
    }


def _remove_owned_tree(path: Path, root: Path):
    path, root = path.resolve(), root.resolve()
    marker = path / ".hakim_owner.json"
    if path == root or not path.is_relative_to(root) or not marker.is_file():
        raise ValueError(f"Pembersihan direktori dibatalkan untuk {path}")
    if json.loads(marker.read_text())["owner"] != OWNER:
        raise ValueError("Marker direktori tidak cocok.")
    shutil.rmtree(path)


def export_dataset(root: Path, records: list[dict], manifest: list[dict], fingerprint: str):
    """Bangun di staging, validasi pasangan, baru ganti dataset milik pipeline."""
    root = Path(root).resolve()
    raw_target = root / DATASET_REL
    if raw_target.is_symlink():
        raise ValueError("Target dataset berupa symlink.")
    target = project_path(root, DATASET_REL.as_posix())
    if target.exists():
        marker = target / ".hakim_owner.json"
        if not marker.is_file() or json.loads(marker.read_text()).get("owner") != OWNER:
            raise ValueError("dataset_yolo sudah ada tanpa marker Hakim. Isinya dipertahankan.")
    staging = Path(tempfile.mkdtemp(prefix=".hakim_dataset_", dir=root)).resolve()
    write_json(staging / ".hakim_owner.json", {"owner": OWNER, "fingerprint": fingerprint})
    backup = None
    try:
        for split in SPLITS:
            for kind in ("images", "labels"):
                (staging / kind / split).mkdir(parents=True)
        for record, row in zip(records, manifest, strict=True):
            source = project_path(root, record["source_filepath"])
            destination = staging / Path(row["filepath"]).relative_to(DATASET_REL)
            label_path = staging / Path(row["label_path"]).relative_to(DATASET_REL)
            if record["copy_original"]:
                shutil.copyfile(source, destination)
            else:
                with Image.open(source) as image:
                    ImageOps.exif_transpose(image).convert("RGB").save(destination, format="PNG")
            label_path.write_text(yolo_text(record["objects"], record["width"], record["height"], record["verified_negative"]), encoding="utf-8")
            with Image.open(destination) as image:
                if image.mode != "RGB" or image.size != (record["width"], record["height"]):
                    raise ValueError("Ukuran/RGB berubah secara tidak diharapkan saat ekspor.")
                image.load()
            decoded = parse_yolo(label_path.read_text(), record["width"], record["height"], record["verified_negative"])
            if len(decoded) != len(record["objects"]):
                raise ValueError("Jumlah objek tidak cocok setelah serialisasi.")
            row["image_sha256"] = sha256_file(destination)
            row["label_sha256"] = sha256_file(label_path)
        if target.exists():
            backup = root / (".hakim_previous_" + staging.name.removeprefix(".hakim_dataset_"))
            if not backup.resolve().is_relative_to(root) or backup.exists():
                raise ValueError("Lokasi backup ekspor tidak aman.")
            target.rename(backup)
        try:
            staging.rename(target)
        except BaseException:
            if backup is not None:
                backup.rename(target)
                backup = None
            raise
        if backup is not None:
            _remove_owned_tree(backup, root)
    finally:
        if staging.exists():
            _remove_owned_tree(staging, root)


def build(root: Path, settings: Settings = Settings(), rebuild_split: bool = False,
          annotations_path: Path | None = None, groups_path: Path | None = None) -> dict:
    inputs = load_inputs(root, annotations_path, groups_path)
    root, output = inputs["root"], inputs["root"] / OUTPUT_REL
    records, cleaning = select_records(inputs)
    records, reviewed_pairs = group_records(records, inputs)
    fingerprint = digest_json({"inputs": inputs["input_hashes"], "settings": asdict(settings)})
    previous = None
    manifest_path, config_path = output / "data_manifest.csv", output / "preprocessing_config.json"
    if manifest_path.exists() and not rebuild_split:
        if not config_path.is_file():
            raise ValueError("Manifest lama tidak memiliki konfigurasi. Audit sebelum membangun split baru.")
        old_config = json.loads(config_path.read_text(encoding="utf-8"))
        if old_config.get("dataset_fingerprint") != fingerprint:
            raise ValueError("Input/konfigurasi berubah. Manifest lama dipertahankan. Gunakan rebuild_split=True untuk mengganti versi split.")
        previous = read_csv(manifest_path)
    records = assign_splits(records, settings, previous=previous)
    manifest = make_manifest(records)
    config = preprocessing_config(records, settings, inputs)
    config["dataset_fingerprint"] = fingerprint
    # Status lama dicabut sebelum penulisan agar ekspor gagal tidak tampak siap.
    write_json(output / "audit_report.json", {"ready_for_loading": False, "status": "export_in_progress",
                                              "dataset_fingerprint": fingerprint})
    export_dataset(root, records, manifest, fingerprint)
    write_csv(manifest_path, manifest, list(manifest[0]))
    write_csv(output / "cleaning_log.csv", cleaning, list(cleaning[0]))
    pair_fields = ["filepath_a", "filepath_b", "origin", "decision", "reason", "human_reviewed"]
    write_csv(output / "related_pairs_review.csv", reviewed_pairs, pair_fields)
    write_json(output / "class_mapping.json", {"class_to_id": dict(zip(CLASS_NAMES, range(3))),
                                              "id_to_class": {str(i): n for i, n in enumerate(CLASS_NAMES)}})
    write_json(config_path, config)
    portable_yaml = {"path": "dataset_yolo", "train": "images/train", "val": "images/val",
                     "test": "images/test", "names": dict(enumerate(CLASS_NAMES))}
    atomic_text(output / "data.yaml", yaml.safe_dump(portable_yaml, sort_keys=False, allow_unicode=True))
    write_json(output / "environment.json", environment_versions())
    report = audit_handoff(root, require_ready=False)
    report.update({"ready_for_loading": True, "status": "structural_audit_passed",
                   "dataset_fingerprint": fingerprint, "raw_images": len(inputs["inventory"]),
                   "selected_images": len(records), "excluded_images": len(cleaning) - len(records),
                   "relabelled_images": sum(r["action"] == "relabel" for r in cleaning),
                   "annotations_human_reviewed": config["annotations"]["human_reviewed"],
                   "limitations": LIMITATIONS})
    write_json(output / "audit_report.json", report)
    return {"inputs": inputs, "records": records, "cleaning": cleaning, "manifest": manifest,
            "config": config, "report": report, "related_pairs": reviewed_pairs}


def audit_handoff(root: Path, require_ready: bool = True) -> dict:
    """Muat ulang seluruh artefak dari disk tanpa variabel sesi notebook."""
    root, output = Path(root).resolve(), Path(root).resolve() / OUTPUT_REL
    if require_ready:
        saved_report = json.loads((output / "audit_report.json").read_text(encoding="utf-8"))
        if not saved_report.get("ready_for_loading"):
            raise ValueError("Ekspor belum lulus audit. Jalankan preprocessing sampai selesai.")
    manifest = read_csv(output / "data_manifest.csv")
    config = json.loads((output / "preprocessing_config.json").read_text(encoding="utf-8"))
    for key, relative in config["input_paths"].items():
        if sha256_file(project_path(root, relative)) != config["input_hashes"][key]:
            raise ValueError(f"Input {key} berubah sejak ekspor. Jalankan ulang preprocessing.")
    mapping = json.loads((output / "class_mapping.json").read_text(encoding="utf-8"))
    data = yaml.safe_load((output / "data.yaml").read_text(encoding="utf-8"))
    if not manifest or mapping != {"class_to_id": dict(zip(CLASS_NAMES, range(3))),
                                   "id_to_class": {str(i): n for i, n in enumerate(CLASS_NAMES)}}:
        raise ValueError("Manifest kosong atau pemetaan kelas tidak sesuai kesepakatan.")
    if data != {"path": "dataset_yolo", "train": "images/train", "val": "images/val", "test": "images/test", "names": dict(enumerate(CLASS_NAMES))}:
        raise ValueError("YAML dataset tidak sesuai manifest/mapping portabel.")
    marker = json.loads((root / DATASET_REL / ".hakim_owner.json").read_text(encoding="utf-8"))
    if marker.get("owner") != OWNER or marker.get("fingerprint") != config.get("dataset_fingerprint"):
        raise ValueError("Versi dataset dan konfigurasi berbeda.")
    records, expected_images, expected_labels, objects_per_split = [], set(), set(), {}
    for split in SPLITS:
        objects_per_split[split] = Counter()
    for row in manifest:
        split = row["split"]
        if split not in SPLITS:
            raise ValueError("Split manifest tidak dikenal.")
        image_path, label_path = project_path(root, row["filepath"]), project_path(root, row["label_path"])
        if PurePosixPath(row["filepath"]).parts[:3] != ("dataset_yolo", "images", split) or PurePosixPath(row["label_path"]).parts[:3] != ("dataset_yolo", "labels", split):
            raise ValueError("Path gambar/label tidak berada pada split yang dicatat.")
        if image_path.stem != label_path.stem or label_path.suffix != ".txt":
            raise ValueError("Nama gambar dan label tidak berpasangan.")
        if not image_path.is_file() or not label_path.is_file():
            raise FileNotFoundError("Pasangan gambar/label hilang.")
        if row["filepath"] in expected_images or row["label_path"] in expected_labels:
            raise ValueError("Gambar/label muncul ganda pada manifest.")
        expected_images.add(row["filepath"])
        expected_labels.add(row["label_path"])
        if sha256_file(image_path) != row["image_sha256"] or sha256_file(label_path) != row["label_sha256"]:
            raise ValueError(f"Hash gambar/label hasil ekspor berubah {row['filepath']}")
        source = project_path(root, row["source_filepath"])
        if sha256_file(source) != row["source_sha256"]:
            raise ValueError("Data mentah berubah sejak ekspor.")
        with Image.open(image_path) as image:
            image.load()
            if image.mode != "RGB" or image.size != (int(row["width"]), int(row["height"])):
                raise ValueError("Gambar kerja harus RGB dan mempertahankan resolusi sumber.")
            pixel_hash = hashlib.sha256(f"RGB:{image.width}x{image.height}:".encode() + image.tobytes()).hexdigest()
            negative = row["verified_negative"] == "True"
            objects = parse_yolo(label_path.read_text(encoding="utf-8"), image.width, image.height, negative)
        if pixel_hash != row["pixel_sha256"] or len(objects) != int(row["n_objects"]):
            raise ValueError("Piksel/jumlah objek berbeda dari manifest.")
        objects_per_split[split].update(CLASS_NAMES[obj["class_id"]] for obj in objects)
        records.append(dict(row, class_ids=sorted({o["class_id"] for o in objects}), objects=objects))
    for kind, expected in (("images", expected_images), ("labels", expected_labels)):
        actual = {p.relative_to(root).as_posix() for p in (root / DATASET_REL / kind).rglob("*") if p.is_file()}
        if actual != expected:
            raise ValueError(f"File yatim/tambahan terdeteksi pada dataset_yolo/{kind}.")
    summary = audit_split(records)
    if summary["split_images"] != config["split_actual_images"]:
        raise ValueError("Jumlah split tidak sesuai konfigurasi.")
    for split in SPLITS:
        if set(objects_per_split[split]) != set(CLASS_NAMES):
            raise ValueError(f"Setiap kelas target harus tersedia pada split {split}.")
        if dict(objects_per_split[split]) != config["objects_per_class_per_split"][split]:
            raise ValueError("Distribusi objek berbeda dari konfigurasi.")
    summary["objects"] = sum(sum(c.values()) for c in objects_per_split.values())
    summary["objects_per_split"] = {s: dict(counts) for s, counts in objects_per_split.items()}
    summary["missing_pairs"] = 0
    summary["invalid_boxes"] = 0
    summary["orphan_files"] = 0
    return summary


def load_handoff(root: Path) -> dict:
    """Hasil siap dipakai Deco dengan path runtime absolut tanpa mengganti YAML portabel."""
    root = Path(root).resolve()
    report = audit_handoff(root)
    output = root / OUTPUT_REL
    config = json.loads((output / "preprocessing_config.json").read_text(encoding="utf-8"))
    data = yaml.safe_load((output / "data.yaml").read_text(encoding="utf-8"))
    data["path"] = str(project_path(root, data["path"]))
    runtime_dir = Path(tempfile.gettempdir()) / "comvis_hakim_runtime"
    token = digest_json({"root": str(root), "fingerprint": config["dataset_fingerprint"]})[:20]
    runtime_path = runtime_dir / f"data_{token}.yaml"
    atomic_text(runtime_path, yaml.safe_dump(data, sort_keys=False, allow_unicode=True))
    for split in SPLITS:
        if not (Path(data["path"]) / data[split]).is_dir():
            raise FileNotFoundError(f"Folder runtime {split} tidak tersedia.")
    return {"data": str(runtime_path), "train_args": config["train_args"],
            "evaluation_args": config["evaluation_args"], "report": report, "config": config}
