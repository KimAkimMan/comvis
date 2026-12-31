"""Uji preprocessing menggunakan gambar sintetis, tanpa GPU dan training."""

from __future__ import annotations

import copy
import csv
import json
import random
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from .pipeline import (
    CLASS_NAMES, FOLDERS, Settings, assign_splits, audit_handoff, audit_split, build,
    load_handoff, load_inputs, parse_yolo, project_path, read_csv, select_records,
    sha256_file, target_counts, validate_objects, write_csv, write_json, yolo_text,
)


class GeometryTests(unittest.TestCase):
    def test_round_trip_multi_object(self):
        boxes = [{"class_id": 0, "xyxy": [0, 0, 224, 224]},
                 {"class_id": 2, "xyxy": [21, 14, 189, 213]}]
        actual = parse_yolo(yolo_text(boxes, 224, 224), 224, 224)
        for original, decoded in zip(boxes, actual):
            self.assertEqual(original["class_id"], decoded["class_id"])
            for a, b in zip(original["xyxy"], decoded["xyxy"]):
                self.assertAlmostEqual(a, b, places=6)

    def test_empty_is_not_negative_implicitly(self):
        with self.assertRaises(ValueError):
            parse_yolo("", 224, 224)
        self.assertEqual(parse_yolo("", 224, 224, verified_negative=True), [])

    def test_invalid_yolo(self):
        invalid = ["3 .5 .5 .2 .2", "-1 .5 .5 .2 .2", "0.0 .5 .5 .2 .2", "0 .5 .5 0 .2",
                   "0 .5 .5 -.1 .2", "0 .9 .5 .5 .2", "0 .5 .5 .2", "0 nan .5 .2 .2",
                   "0 .5 inf .2 .2", "0 .5 .5 1.1 .2", "0 .5 .5 .2 .2 extra",
                   "0 .5 .5 .2 .2\n0 .5 .5 .2 .2"]
        for text in invalid:
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse_yolo(text, 224, 224)

    def test_invalid_pixel_boxes(self):
        for label, box in [(True, [0, 0, 10, 10]), (0, [-1, 0, 10, 10]), (0, [10, 0, 10, 10]),
                           (0, [0, 0, 300, 10]), (0, [0, 0, float("nan"), 10]), (0, [0, 0, 10])]:
            with self.subTest(label=label, box=box), self.assertRaises(ValueError):
                validate_objects([{"class_id": label, "xyxy": box}], 224, 224)

    def test_path_traversal(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for path in ["../secret", "/absolute", "C:/data", "dataset\\file.jpg", ".", ""]:
                with self.subTest(path=path), self.assertRaises(ValueError):
                    project_path(root, path)
            self.assertEqual(project_path(root, "dataset/x.jpg"), (root / "dataset/x.jpg").resolve())

    def test_settings_and_rounding(self):
        self.assertEqual(target_counts(693, (.7, .15, .15)), [485, 104, 104])
        for arguments in [{"ratios": (.7, .2, .2)}, {"ratios": (1., 0., 0.)},
                          {"imgsz": 639}, {"seed": True}, {"ratios": (float("nan"), .2, .2)}]:
            with self.subTest(arguments=arguments), self.assertRaises(ValueError):
                Settings(**arguments)


def fake_records():
    return [{"source_filepath": f"image_{i:03d}.jpg", "source_sha256": f"hash{i}",
             "pixel_sha256": f"pixel{i}", "group_id": f"group_{i // 2}",
             "class_ids": [i % 3]} for i in range(90)]


class SplitTests(unittest.TestCase):
    def test_deterministic_and_order_independent(self):
        records = fake_records()
        expected = assign_splits(records)
        random.Random(11).shuffle(records)
        self.assertEqual(expected, assign_splits(records))
        self.assertEqual(audit_split(expected)["group_leakage"], 0)

    def test_seed_changes_split(self):
        self.assertNotEqual(assign_splits(fake_records()), assign_splits(fake_records(), Settings(seed=99)))

    def test_related_group_intact(self):
        rows = assign_splits(fake_records())
        for group in {r["group_id"] for r in rows}:
            self.assertEqual(len({r["split"] for r in rows if r["group_id"] == group}), 1)

    def test_previous_manifest_authoritative(self):
        assigned = assign_splits(fake_records())
        repeated = assign_splits(fake_records(), Settings(seed=99), previous=assigned)
        self.assertEqual(assigned, repeated)

    def test_changed_selection_rejected(self):
        with self.assertRaises(ValueError):
            assign_splits(fake_records()[:-1], previous=assign_splits(fake_records()))

    def test_leakage_detected(self):
        assigned = assign_splits(fake_records())
        broken = copy.deepcopy(assigned)
        broken[0]["split"] = "test" if broken[1]["split"] != "test" else "train"
        with self.assertRaises(ValueError):
            audit_split(broken)

    def test_hash_leakage_detected(self):
        assigned = assign_splits(fake_records())
        a = assigned[0]
        b = next(r for r in assigned if r["split"] != a["split"])
        b["source_sha256"] = a["source_sha256"]
        with self.assertRaises(ValueError):
            audit_split(assigned)

    def test_too_few_groups_rejected(self):
        with self.assertRaises(ValueError):
            assign_splits(fake_records()[:2])


class IntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="hakim_test_")
        self.root = Path(self.temporary.name)
        self.addCleanup(self.temporary.cleanup)
        inventory, annotations = [], {}
        for folder, name in FOLDERS.items():
            class_id = CLASS_NAMES.index(name)
            for i in range(9):
                relative = f"dataset/{folder}/{i:03d}.jpg"
                destination = self.root / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                image = Image.new("RGB", (64, 48), (20 + i * 18, 35 + class_id * 75, 11 + i * 9))
                image.save(destination)
                digest = sha256_file(destination)
                inventory.append({"filepath": relative, "class_name": name, "sha256": digest, "readable": True})
                annotations[relative] = {"source_sha256": digest, "source_class": name, "decision": "keep",
                                         "reason": "Data sintetis untuk uji fungsi.",
                                         "objects": [{"class_id": class_id, "xyxy": [3, 4, 60, 44]}]}
        write_csv(self.root / "outputs/eda/image_inventory.csv", inventory, list(inventory[0]))
        write_csv(self.root / "outputs/eda/temuan_eda.csv", [], ["filepath", "issue_type", "description", "recommendation"])
        write_csv(self.root / "outputs/eda/duplicate_pairs.csv", [], ["filepath_a", "filepath_b"])
        write_json(self.root / "preprocessing_hakim/annotations.json", {"schema_version": 1, "method": "test_fixture",
                                                                     "human_reviewed": False, "images": annotations})
        write_json(self.root / "preprocessing_hakim/related_groups.json", {"schema_version": 1, "groups": [],
                                                                         "eda_groups": [], "reason": "fixture"})

    def test_end_to_end_and_repeat(self):
        source = self.root / "dataset/AFRICAN LEOPARD/000.jpg"
        before = sha256_file(source)
        result = build(self.root)
        self.assertEqual(result["report"]["images"], 27)
        manifest = (self.root / "outputs/preprocessing/data_manifest.csv").read_bytes()
        result_again = build(self.root)
        self.assertEqual(manifest, (self.root / "outputs/preprocessing/data_manifest.csv").read_bytes())
        self.assertEqual(result["report"], result_again["report"])
        self.assertEqual(before, sha256_file(source))
        self.assertEqual(audit_handoff(self.root)["invalid_boxes"], 0)
        handoff = load_handoff(self.root)
        self.assertTrue(Path(handoff["data"]).is_file())

    def test_changed_raw_hash_rejected(self):
        path = self.root / "dataset/AFRICAN LEOPARD/000.jpg"
        path.write_bytes(path.read_bytes() + b"changed")
        with self.assertRaisesRegex(ValueError, "Hash sumber berubah"):
            build(self.root)

    def test_missing_annotation_rejected(self):
        path = self.root / "preprocessing_hakim/annotations.json"
        value = json.loads(path.read_text())
        value["images"].pop(next(iter(value["images"])))
        write_json(path, value)
        with self.assertRaisesRegex(ValueError, "Cakupan anotasi"):
            build(self.root)

    def test_changed_input_rejected_on_reload(self):
        build(self.root)
        path = self.root / "preprocessing_hakim/annotations.json"
        path.write_text(path.read_text() + " ")
        with self.assertRaisesRegex(ValueError, "berubah sejak ekspor"):
            audit_handoff(self.root)

    def test_orphan_label_detected(self):
        build(self.root)
        (self.root / "dataset_yolo/labels/train/orphan.txt").write_text("")
        with self.assertRaisesRegex(ValueError, "yatim"):
            audit_handoff(self.root)

    def test_tampered_label_detected(self):
        result = build(self.root)
        path = self.root / result["manifest"][0]["label_path"]
        path.write_text("0 .5 .5 .1 .1\n")
        with self.assertRaisesRegex(ValueError, "Hash gambar/label"):
            audit_handoff(self.root)

    def test_unowned_dataset_preserved(self):
        path = self.root / "dataset_yolo/keep.txt"
        path.parent.mkdir()
        path.write_text("user file")
        with self.assertRaisesRegex(ValueError, "tanpa marker"):
            build(self.root)
        self.assertEqual(path.read_text(), "user file")

    def test_rgb_conversion_and_exif_orientation(self):
        path = self.root / "dataset/AFRICAN LEOPARD/000.jpg"
        exif = Image.Exif()
        exif[274] = 6
        Image.new("L", (48, 64), 100).save(path, exif=exif)
        digest = sha256_file(path)
        inventory = read_csv(self.root / "outputs/eda/image_inventory.csv")
        for row in inventory:
            if row["filepath"] == "dataset/AFRICAN LEOPARD/000.jpg":
                row["sha256"] = digest
        write_csv(self.root / "outputs/eda/image_inventory.csv", inventory, list(inventory[0]))
        annotations = self.root / "preprocessing_hakim/annotations.json"
        value = json.loads(annotations.read_text())
        value["images"]["dataset/AFRICAN LEOPARD/000.jpg"]["source_sha256"] = digest
        write_json(annotations, value)
        result = build(self.root)
        row = next(r for r in result["manifest"] if r["source_filepath"] == "dataset/AFRICAN LEOPARD/000.jpg")
        self.assertTrue(row["filepath"].endswith(".png"))
        with Image.open(self.root / row["filepath"]) as image:
            self.assertEqual(image.mode, "RGB")
            self.assertEqual(image.size, (64, 48))


if __name__ == "__main__":
    unittest.main()
