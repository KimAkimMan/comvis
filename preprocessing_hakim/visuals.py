"""Overlay dan ringkasan preprocessing. Augmentasi train memakai Ultralytics."""

from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .pipeline import CLASS_NAMES, OUTPUT_REL, SPLITS, atomic_text, parse_yolo, project_path, read_csv, write_csv, write_json

COLORS = ("#2db6ff", "#ff9c3b", "#55e492")


def font(size=15):
    for path in ("DejaVuSans.ttf", "arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(path, size=size)
        except OSError:
            pass
    return ImageFont.load_default()


def overlay(image: Image.Image, objects: list[dict], size: int = 280) -> Image.Image:
    width, height = image.size
    canvas = image.convert("RGB").resize((size, size))
    draw = ImageDraw.Draw(canvas)
    for index, obj in enumerate(objects):
        label = obj["class_id"]
        x1, y1, x2, y2 = obj["xyxy"]
        box = [x1 * size / width, y1 * size / height, x2 * size / width, y2 * size / height]
        color = COLORS[label]
        draw.rectangle(box, outline=color, width=2)
        text = f"{CLASS_NAMES[label]} {index + 1}"
        left, top = max(0, min(size - 110, box[0])), max(0, min(size - 20, box[1]))
        draw.rectangle((left, top, left + 110, top + 19), fill="#121820")
        draw.text((left + 3, top + 1), text, fill=color, font=font(13))
    return canvas


def contact_sheets(root: Path, per_page: int = 16) -> list[Path]:
    root = Path(root).resolve()
    if per_page <= 0:
        raise ValueError("Jumlah gambar per halaman harus positif.")
    output = root / OUTPUT_REL / "annotation_overlays"
    output.mkdir(parents=True, exist_ok=True)
    rows = read_csv(root / OUTPUT_REL / "data_manifest.csv")
    sheets, index_rows = [], []
    columns, tile, header = 4, 256, 44
    for split in SPLITS:
        selected = [r for r in rows if r["split"] == split]
        for start in range(0, len(selected), per_page):
            batch = selected[start:start + per_page]
            height = math.ceil(len(batch) / columns) * (tile + header) + 40
            sheet = Image.new("RGB", (columns * tile, height), "#101923")
            draw = ImageDraw.Draw(sheet)
            page = start // per_page + 1
            draw.text((10, 9), f"Hakim | {split} | halaman {page} | anotasi awal asisten", font=font(17), fill="white")
            destination = output / f"{split}_{page:02d}.jpg"
            for i, row in enumerate(batch):
                source = project_path(root, row["filepath"])
                with Image.open(source) as image:
                    objects = parse_yolo(project_path(root, row["label_path"]).read_text(), image.width, image.height,
                                         row["verified_negative"] == "True")
                    tile_image = overlay(image, objects, size=tile)
                x, y = (i % columns) * tile, (i // columns) * (tile + header) + 40
                name = row["source_filepath"].replace("dataset/", "").replace("AFRICAN LEOPARD", "LEOPARD")
                draw.text((x + 5, y + 2), name, fill="white", font=font(13))
                draw.text((x + 5, y + 21), f"{row['class_name']} | {row['n_objects']} objek", fill="#adc2d9", font=font(12))
                sheet.paste(tile_image, (x, y + header))
                index_rows.append({"source_filepath": row["source_filepath"], "split": split,
                                   "overlay_page": destination.relative_to(root).as_posix(), "position": i + 1,
                                   "review_status": "assistant_visual_initial", "human_reviewed": row["human_reviewed"]})
            sheet.save(destination, quality=91)
            sheets.append(destination)
    write_csv(root / OUTPUT_REL / "annotation_overlay_index.csv", index_rows, list(index_rows[0]))
    return sheets


def distribution_chart(root: Path) -> Path:
    root = Path(root).resolve()
    rows = read_csv(root / OUTPUT_REL / "data_manifest.csv")
    config = json.loads((root / OUTPUT_REL / "preprocessing_config.json").read_text())
    canvas = Image.new("RGB", (1120, 680), "#101923")
    draw = ImageDraw.Draw(canvas)
    draw.text((36, 25), "Distribusi dataset hasil preprocessing Hakim", font=font(29), fill="white")
    draw.text((36, 69), "Jumlah gambar per kelas dan split, dengan grup sumber tetap utuh", font=font(17), fill="#adc2d9")
    counts = config["images_per_class_per_split"]
    maximum = max(v for split in counts.values() for v in split.values())
    for j, split in enumerate(SPLITS):
        left = 45 + j * 370
        draw.text((left, 124), f"{split.upper()}   {sum(r['split'] == split for r in rows)} gambar", font=font(23), fill="white")
        for i, name in enumerate(CLASS_NAMES):
            y = 185 + i * 120
            value = counts[split][name]
            draw.text((left, y), name, font=font(19), fill=COLORS[i])
            bar = int(265 * value / maximum)
            draw.rectangle((left, y + 32, left + bar, y + 62), fill=COLORS[i])
            draw.text((left + bar + 8, y + 34), str(value), font=font(17), fill="white")
    raw_count = len(read_csv(root / "outputs/eda/image_inventory.csv"))
    draw.text((36, 596), f"{raw_count} sumber | {len(rows)} dipakai | {raw_count - len(rows)} dikeluarkan | seed {config['seed']}", font=font(20), fill="white")
    draw.text((36, 635), "Anotasi awal oleh asisten. Belum diverifikasi manusia atau ahli taksonomi.", font=font(16), fill="#adc2d9")
    destination = root / OUTPUT_REL / "figures/distribusi_split.png"
    destination.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(destination)
    return destination


def ultralytics_preview(root: Path, count: int = 6) -> dict:
    """Uji dataloader nyata tanpa training, GPU, atau bobot pretrained."""
    import random
    import tempfile

    import numpy as np
    import torch
    from ultralytics.cfg import get_cfg
    from ultralytics.data.dataset import YOLODataset
    from ultralytics.data.utils import check_det_dataset

    from .pipeline import environment_versions, load_handoff

    root = Path(root).resolve()
    handoff = load_handoff(root)
    config = get_cfg(overrides=handoff["train_args"])
    data = check_det_dataset(handoff["data"], autodownload=False)
    # Scan/cache Ultralytics diarahkan ke direktori temporer agar dataset ekspor tetap utuh.
    previews, audit, output = [], {}, root / OUTPUT_REL / "figures"
    output.mkdir(parents=True, exist_ok=True)
    python_state, numpy_state, torch_state = random.getstate(), np.random.get_state(), torch.random.get_rng_state()
    try:
        random.seed(handoff["config"]["seed"])
        np.random.seed(handoff["config"]["seed"])
        torch.manual_seed(handoff["config"]["seed"])
        with tempfile.TemporaryDirectory(prefix="hakim_loader_") as temporary:
            temporary = Path(temporary)
            datasets = {}
            import shutil

            for split in SPLITS:
                local = temporary / split
                shutil.copytree(root / "dataset_yolo/images" / split, local / "images")
                shutil.copytree(root / "dataset_yolo/labels" / split, local / "labels")
                datasets[split] = YOLODataset(img_path=str(local / "images"), imgsz=config.imgsz,
                                             batch_size=4, augment=split == "train", hyp=config,
                                             rect=False, cache=False, data=data, task="detect", stride=32)
            for split, dataset in datasets.items():
                sample = dataset[0]
                # Selaras dengan preprocessing batch DetectionTrainer, setelah Format RGB uint8.
                normalized = sample["img"].float() / 255.0
                boxes = sample["bboxes"]
                if sample["img"].shape[0] != 3 or not torch.isfinite(normalized).all() or not (0 <= float(normalized.min()) <= float(normalized.max()) <= 1):
                    raise ValueError("Batch RGB/normalisasi Ultralytics tidak valid.")
                if boxes.numel() and (not torch.isfinite(boxes).all() or not ((boxes >= 0) & (boxes <= 1)).all()):
                    raise ValueError("Kotak hasil transformasi di luar rentang normalisasi.")
                deterministic = None
                if split != "train":
                    again = dataset[0]
                    deterministic = torch.equal(sample["img"], again["img"]) and torch.equal(boxes, again["bboxes"])
                    if not deterministic:
                        raise ValueError("Transformasi validation/test berubah saat diulang.")
                audit[split] = {"images": len(dataset), "augment": dataset.augment,
                                "shape": list(sample["img"].shape), "dtype": str(sample["img"].dtype),
                                "normalized_min": float(normalized.min()), "normalized_max": float(normalized.max()),
                                "repeat_equal": deterministic}
            dataset = datasets["train"]
            indices = np.linspace(0, len(dataset) - 1, min(count, len(dataset)), dtype=int)
            canvas = Image.new("RGB", (3 * 320, math.ceil(len(indices) / 3) * 355 + 40), "#101923")
            draw = ImageDraw.Draw(canvas)
            draw.text((10, 9), "Contoh augmentasi train Ultralytics beserta kotak", font=font(18), fill="white")
            for i, index in enumerate(indices):
                item = dataset[int(index)]
                array = item["img"].permute(1, 2, 0).numpy()
                h, w = array.shape[:2]
                objects = []
                for cls, box in zip(item["cls"], item["bboxes"], strict=True):
                    x, y, bw, bh = map(float, box)
                    objects.append({"class_id": int(cls.item()), "xyxy": [(x - bw / 2) * w, (y - bh / 2) * h,
                                                                                  (x + bw / 2) * w, (y + bh / 2) * h]})
                x, y = (i % 3) * 320, (i // 3) * 355 + 40
                name = Path(item["im_file"]).name
                draw.text((x + 5, y + 7), name[:38], font=font(12), fill="white")
                canvas.paste(overlay(Image.fromarray(array), objects, 320), (x, y + 35))
            destination = output / "augmentasi_train_ultralytics.jpg"
            canvas.save(destination, quality=92)
            previews.append(destination.relative_to(root).as_posix())
    finally:
        random.setstate(python_state)
        np.random.set_state(numpy_state)
        torch.random.set_rng_state(torch_state)
    result = {"status": "passed", "training_executed": False, "gpu_required": False,
              "loader_checks": audit, "previews": previews, "environment": environment_versions()}
    write_json(root / OUTPUT_REL / "ultralytics_loader_audit.json", result)
    return result


def save_summary(root: Path) -> Path:
    root = Path(root).resolve()
    output = root / OUTPUT_REL
    report = json.loads((output / "audit_report.json").read_text(encoding="utf-8"))
    config = json.loads((output / "preprocessing_config.json").read_text(encoding="utf-8"))
    cleaning = read_csv(output / "cleaning_log.csv")
    lines = ["# Hasil preprocessing Hakim", "",
             "Berkas ini dihasilkan dari audit data aktual. Notebook Dika dan Deco serta dataset mentah dipertahankan.", "",
             f"Dari {report['raw_images']} gambar sumber, {report['selected_images']} dipakai dan {report['excluded_images']} dikeluarkan dari daftar kerja.",
             f"Terdapat {report['objects']} kotak objek dan {report['relabelled_images']} koreksi kelas gambar.", "",
             "| Split | Gambar | Leopard | Jaguar | Cheetah |", "| --- | --- | --- | --- | --- |"]
    for split in SPLITS:
        counts = config["objects_per_class_per_split"][split]
        lines.append(f"| {split} | {config['split_actual_images'][split]} | {counts['leopard']} | {counts['jaguar']} | {counts['cheetah']} |")
    lines += ["", "Kolom spesies pada tabel menunjukkan jumlah objek. Seed 42 dan target split 70/15/15 digunakan sebelum augmentasi.", "",
              "## Keputusan pembersihan", "", "| Gambar | Keputusan | Alasan |", "| --- | --- | --- |"]
    for row in cleaning:
        if row["action"] != "keep":
            lines.append(f"| {row['filepath']} | {row['action']} | {row['reason'].replace('|', '/')} |")
    lines += ["", "Catatan untuk watermark/teks kecil yang masih dipertahankan tersedia pada cleaning_log.csv. Gambar sumber tidak dihapus atau ditimpa.", "",
              "## Audit", "",
              f"Seluruh pasangan gambar-label diperiksa ulang. Jumlah file hilang {report['missing_pairs']}, kotak invalid {report['invalid_boxes']}, file yatim {report['orphan_files']}, dan kebocoran grup {report['group_leakage']}.",
              "Manifest merupakan acuan split tetap. data.yaml menyimpan path portabel dengan root proyek sebagai dasar.", "",
              "## Pemakaian oleh Deco", "",
              "Jalankan pemuat berikut dari root proyek. Pemuat memeriksa artefak dan membuat YAML runtime absolut pada folder temporer.", "",
              chr(96) * 3 + "python", "from pathlib import Path", "from preprocessing_hakim import load_handoff", "handoff = load_handoff(Path.cwd())",
              "# model.train(data=handoff['data'], **handoff['train_args'], ...)",
              "# model.val(data=handoff['data'], split='test', **handoff['evaluation_args'])", chr(96) * 3, "",
              "Baris training di atas hanya petunjuk integrasi. Modeling tetap menjadi pekerjaan Deco.",
              "Resize/letterbox, normalisasi /255, dan augmentasi beserta kotak dilakukan Ultralytics saat runtime. Augmentasi acak hanya aktif pada train.", "",
              "## Batas hasil", ""]
    lines += [f"- {item}" for item in config["limitations"]]
    lines += ["", "Lulus audit struktur berarti artefak dapat dimuat. Status ini tidak menyatakan anotasi telah diverifikasi manusia atau ahli taksonomi.", ""]
    destination = output / "ringkasan_preprocessing.md"
    atomic_text(destination, chr(10).join(lines))
    return destination
