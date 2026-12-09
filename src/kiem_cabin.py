"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics
from collections import Counter, defaultdict

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Chỉ bắt dạng Ho_Ten và chữ GPS."""
    bt = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+|GPS|gps")
    for r in L["manifest"]:
        if bt.search(r["file"] + " " + r["ghi_chu"]):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh", "cao", "Ô 2", "DANH TINH")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    fields = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for r in L["manifest"]:
        if r["source"] != "real":
            continue
        file, cid = r["file"], r["consent_id"].strip()
        if not cid:
            flag("hoso", file, "consent_id", "thieu_phieu", "cao", "Ô 2", "Clip thật chưa có phiếu")
            continue
        p = L["phieu"].get(cid)
        if p is None:
            flag("hoso", file, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2", f"Không tìm thấy {cid}")
            continue
        if p["person_id"] != r["person_id"]:
            flag("hoso", file, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"Phiếu {cid}: {p['person_id']} khác {r['person_id']}")
        reasons = [f"chưa tick {k}" for k in fields if p.get(k) != "1"]
        if p.get("nguoi_tick") != "nguoi_tham_gia":
            reasons.append("người tick không phải người tham gia")
        if p.get("trang_thai") == "da_rut":
            reasons.append("phiếu đã rút")
        if reasons:
            flag("hoso", file, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2", f"{cid}: " + "; ".join(reasons))

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    splits = defaultdict(set)
    counts = Counter()
    for r in L["manifest"]:
        file, pid = r["file"], r["person_id"]
        split = L["chia_tap"].get(file)
        if (r["source"].strip().lower() in ("synth", "synthetic") and split == "test"):
            flag("hoso", file, "split", "synth_trong_test", "cao", "Ô 3", "Synthetic nằm trong test")
        if pid and split in ("train", "test"):
            splits[pid].add(split)
        if r["source"] == "real" and pid in L["nguoi"]:
            counts[(L["nguoi"][pid]["phu_kien"], r["light"])] += 1
    for pid, ss in sorted(splits.items()):
        if {"train", "test"} <= ss:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3", "Cùng người trong train và test")
    target = L["muc_tieu"]
    minimum = int(target["muc_tieu_moi_o"])
    for accessory in target["hang"]:
        for light in target["cot"]:
            n = counts[accessory, light]
            if n < minimum:
                flag("hoso", "ma_tran", f"{accessory}|{light}", "o_thieu", "tb", "Ô 1", f"{n}/{minimum} clip thật")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
       ít nhất một nửa số frame mouth=yawn / gaze=phone;
    b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
    Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
    Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.
    """
    mapping = {"eyes_closed": ("eye", "closed"), "yawn": ("mouth", "yawn"), "phone": ("gaze", "phone")}
    for clip in sorted(set(L["frames"]) | set(L["events"])):
        frames = {int(r["frame"]): r for r in L["frames"].get(clip, [])}
        events = defaultdict(list)
        for e in L["events"].get(clip, []):
            start, end, name = int(e["start"]), int(e["end"]), e["event"]
            if end < start:
                continue  # checker cơ bản xử lý
            if name not in SU_KIEN:
                flag("dms", clip, f"{start}-{end}", "gia_tri_khong_hop_le", "cao", "DMS", f"event={name}")
                continue
            events[name].append((start, end))
            key, value = mapping[name]
            inside = [r for f, r in frames.items() if start <= f <= end]
            if name == "eyes_closed":
                bad = any(r.get("eye") == "open" for r in inside)
            else:
                matches = sum(r.get(key) == value for r in inside)
                bad = 2 * matches < end - start + 1
            if bad:
                flag("dms", clip, f"{start}-{end}", "su_kien_vs_frame", "cao", "DMS", f"{name} không khớp {key}={value}")
        for name, (key, value) in mapping.items():
            intervals = sorted(events[name])
            for start, end in gop_frame(f for f, r in frames.items() if r.get(key) == value):
                length = end - start + 1
                if length < SO_FRAME_TOI_THIEU[name]:
                    continue
                covered = any(2 * max(0, min(end, b) - max(start, a) + 1) >= length
                              for a, b in intervals)
                if not covered:
                    flag("dms", clip, f"{start}-{end}", "frame_thieu_su_kien", "cao", "DMS", f"Thiếu event {name}")
            for i, (a, b) in enumerate(intervals):
                for c, d in intervals[i+1:]:
                    if c > b:
                        break
                    flag("dms", clip, f"{c}-{min(b,d)}", "chong_lan", "cao", "DMS", f"{name}: {a}-{b} và {c}-{d}")
        for key, allowed in GIA_TRI.items():
            for a, b in gop_frame(f for f, r in frames.items() if r.get(key) not in allowed):
                flag("dms", clip, f"{a}-{b}", "gia_tri_khong_hop_le", "cao", "DMS", f"Giá trị {key} ngoài quy chuẩn")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    for clip, rows in L["frames"].items():
        for eye in ("mattrai", "matphai"):
            values = {}
            for r in rows:
                if r["eye"] != "open":
                    continue
                f = int(r["frame"])
                value = ear_mat(diem_dung_duoc(L, clip, f), eye)
                if value is not None and math.isfinite(value):
                    values[f] = value
            if not values:
                continue
            median = statistics.median(values.values())
            threshold = 0.45 * median
            for a, b in gop_frame(f for f, value in values.items() if value < threshold):
                if b - a + 1 >= 5:
                    flag("dms", clip, f"{a}-{b}", "ear_vs_nhan", "tb", "Bài 3",
                         f"{eye}: EAR thấp hơn {threshold:.4f} (45% x trung vị {median:.4f}) khi eye=open")

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    # Tạo cả các nhóm frame không có bất kỳ dòng landmark nào.
    keys = set(L["diem"]) | {(c, int(r["frame"])) for c, rows in L["frames"].items() for r in rows}
    errors = defaultdict(list)
    for clip, f in sorted(keys):
        rows = L["diem"].get((clip, f), [])
        ids = Counter(int(r["point_id"]) for r in rows)
        if any(n > 1 for n in ids.values()):
            errors[clip, "trung_point_id"].append(f)
        if any(not set(points).intersection(ids) for points in SKELETON.values()):
            errors[clip, "thieu_skeleton"].append(f)
        if any(r["occluded"] == "1" and r["outside"] == "1" for r in rows):
            errors[clip, "occ_va_out"].append(f)
        coords = diem_dung_duoc(L, clip, f)
        for left, right in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
            lx = [coords[i][0] for i in SKELETON[left] if i in coords]
            rx = [coords[i][0] for i in SKELETON[right] if i in coords]
            if lx and rx and statistics.mean(lx) >= statistics.mean(rx):
                errors[clip, "dao_trai_phai"].append(f)
    descriptions = {"trung_point_id": "Point ID lặp", "thieu_skeleton": "Thiếu toàn bộ ít nhất một skeleton",
                    "occ_va_out": "Điểm vừa Occluded vừa Outside", "dao_trai_phai": "Nghi đảo trái/phải mắt hoặc lông mày"}
    for (clip, rule), frames in sorted(errors.items()):
        for a, b in gop_frame(frames):
            flag("dms", clip, f"{a}-{b}", rule, "cao", "Bài 3", descriptions[rule])

def _pose_has_coord(r):
    return r.get("outside") == "0" and r.get("x") not in (None, "") and r.get("y") not in (None, "")


def _pose_visible(r):
    return _pose_has_coord(r) and r.get("occluded") == "0"


def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    import numpy as np
    from PIL import Image, ImageDraw

    images = {im["id"]: im for im in L["coco"]["images"]}
    for img, anns in L["anh"].items():
        width, height = int(images[img]["width"]), int(images[img]["height"])
        people = [a for a in anns if L["ten_lop"][a["category_id"]] == "person"]
        masks = []
        for a in anns:
            if L["ten_lop"][a["category_id"]] != "seatbelt":
                continue
            bitmap = Image.new("1", (width, height), 0)
            draw = ImageDraw.Draw(bitmap)
            for polygon in a.get("segmentation", []):
                if len(polygon) >= 6 and len(polygon) % 2 == 0:
                    draw.polygon(list(zip(polygon[::2], polygon[1::2])), fill=1)
            arr = np.asarray(bitmap, dtype=bool)
            area = int(np.count_nonzero(arr))
            masks.append((a, arr, area))
        diagonal = [(a, m) for a, m, area in masks if area and a.get("attributes", {}).get("part") == "diagonal"]
        for p in people:
            at = p.get("attributes", {})
            seat = at.get("seat")
            if at.get("belt") == "fastened" and not any(seat and a.get("attributes", {}).get("seat") == seat for a, _ in diagonal):
                flag("oms", img, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2", f"Ghế {seat} thiếu mask diagonal")
            for a, mask in diagonal:
                wrists = []
                for point in (10, 11):
                    r = L["pose"].get(p["id"], {}).get(point)
                    if not r or not _pose_visible(r):
                        continue
                    x, y = float(r["x"]), float(r["y"])
                    if 0 <= x < width and 0 <= y < height and mask[int(y), int(x)]:
                        wrists.append(str(point))
                if wrists:
                    flag("oms", img, f"ann={a['id']};{p['id']}", "mat_na_phu_tay", "tb", "Bài 2", "Mask phủ cổ tay " + ",".join(wrists))
        for i, (a, ma, area_a) in enumerate(masks):
            for b, mb, area_b in masks[i+1:]:
                smaller = min(area_a, area_b)
                if not smaller:
                    continue
                intersection = int(np.count_nonzero(ma & mb))
                if 10 * intersection > 3 * smaller:
                    flag("oms", img, f"ann={a['id']};{b['id']}", "mat_na_trung", "cao", "Bài 2", f"Overlap={intersection/smaller:.1%}")

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    for img, anns in L["anh"].items():
        for p in anns:
            if L["ten_lop"][p["category_id"]] != "person":
                continue
            points = L["pose"].get(p["id"], {})
            loc = f"ann={p['id']}"
            if not points:
                flag("oms", img, loc, "thieu_pose", "cao", "Bài 4", "Person không có pose")
                continue
            conflicts = [str(i) for i, r in points.items() if r["occluded"] == "1" and r["outside"] == "1"]
            if conflicts:
                flag("oms", img, loc, "pose_occ_out", "cao", "Bài 4", "Occ + Outside: " + ",".join(conflicts))
            visible = sum(_pose_visible(r) for r in points.values())
            head = any(i in points and _pose_has_coord(points[i]) for i in MOC_DAU)
            scope = any(r.get("scope") == "UNCERTAIN_SCOPE" for r in points.values())
            if visible < NGUONG_POSE_VISIBLE and head and not scope:
                flag("oms", img, loc, "pose_thieu_scope", "cao", "Bài 4", f"Chỉ {visible} điểm Visible, thiếu UNCERTAIN_SCOPE")
            swapped = []
            for right, left in ((6, 7), (12, 13)):
                if right in points and left in points and _pose_has_coord(points[right]) and _pose_has_coord(points[left]):
                    if float(points[left]["x"]) >= float(points[right]["x"]):
                        swapped.append(f"{left}/{right}")
            if swapped:
                flag("oms", img, loc, "pose_dao_lr", "tb", "Bài 4", "Nghi đảo trái/phải: " + ",".join(swapped))


# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================

def tuychon_danh_tinh_nang_cao(L):
    """Kiểm tra tên thật, tọa độ GPS và biển số xe."""
    import unicodedata

    def bo_dau(s):
        s = s.replace("đ", "d").replace("Đ", "D")
        return "".join(
            c for c in unicodedata.normalize("NFD", s)
            if unicodedata.category(c) != "Mn"
        )

    # Họ phổ biến của người Việt
    ho = (
        r"nguyen|tran|le|pham|hoang|huynh|phan|vu|vo|"
        r"dang|bui|do|ho|ngo|duong|ly|truong|"
        r"dinh|mai|luu|dao|cao|lam|trinh|luong"
    )

    # Tên viết thường, có dấu hoặc phân cách bằng dấu chấm,
    # dấu gạch dưới, dấu gạch ngang hoặc khoảng trắng.
    mau_ten = re.compile(
        rf"\b(?:{ho})(?:[._\s-]+[a-z]{{2,}}){{2,}}",
        re.IGNORECASE
    )

    mau_ten_co_ban = re.compile(
        r"[A-Z][a-z]+_[A-Z][a-z]+"
    )

    # Tọa độ thập phân, không bắt buộc có chữ GPS
    mau_gps = re.compile(
        r"(?<![\d.])([+-]?\d{1,3}\.\d{3,})"
        r"\s*[,;/\s]\s*"
        r"([+-]?\d{1,3}\.\d{3,})(?![\d.])"
    )

    # Biển số xe Việt Nam
    mau_bien_so = re.compile(
        r"(?<!\w)\d{2}[A-Z]{1,2}\d?"
        r"[-\s]?\d{3}[.\s]?\d{2}(?!\d)",
        re.IGNORECASE
    )

    for r in L["manifest"]:
        file = r["file"]

        for cot in ("file", "ghi_chu"):
            text = str(r.get(cot) or "")
            text_khong_dau = bo_dau(text)

            # 1. Phát hiện tên thật
            if (
                mau_ten.search(text_khong_dau)
                or mau_ten_co_ban.search(text_khong_dau)
            ):
                flag(
                    "hoso", file, cot,
                    "danh_tinh_ten_nang_cao",
                    "cao", "Ô 2",
                    "Nghi vấn thông tin họ tên thật"
                )

            # 2. Phát hiện tọa độ GPS hợp lệ
            for m in mau_gps.finditer(text):
                lat = float(m.group(1))
                lon = float(m.group(2))

                if -90 <= lat <= 90 and -180 <= lon <= 180:
                    flag(
                        "hoso", file, cot,
                        "danh_tinh_gps_nang_cao",
                        "cao", "Ô 2",
                        "Phát hiện cặp tọa độ địa lý"
                    )
                    break

            # 3. Phát hiện biển số
            if mau_bien_so.search(text):
                flag(
                    "hoso", file, cot,
                    "danh_tinh_bien_so",
                    "cao", "Ô 2",
                    "Nghi vấn lộ biển số xe"
                )


def tuychon_dms_mar_kich_ban(L):
    """Đối chiếu MAR với nhãn mouth và số event theo kịch bản."""

    MAR_THRESHOLD = 0.5
    MIN_FRAMES = 10

    # Ánh xạ tên clip sang scenario
    clip_scenario = {
        os.path.splitext(os.path.basename(r["file"]))[0]:
        r["scenario"]
        for r in L["manifest"]
    }

    for clip, frames in L["frames"].items():

        # -------------------------------------------------
        # 1. MAR cao nhưng không có nhãn mouth=yawn
        # -------------------------------------------------

        suspect_frames = []

        for r in frames:
            frame = int(r["frame"])

            if r.get("mouth") in ("yawn", "occluded"):
                continue

            diem = diem_dung_duoc(L, clip, frame)
            mar_value = mar(diem)

            if (
                mar_value is not None
                and mar_value >= MAR_THRESHOLD
            ):
                suspect_frames.append(frame)

        # Chỉ báo đoạn liên tục >= 10 frame
        for s, t in gop_frame(suspect_frames):
            if t - s + 1 >= MIN_FRAMES:
                flag(
                    "dms", clip, f"{s}-{t}",
                    "mar_vs_nhan",
                    "tb", "DMS",
                    f"MAR cao trong {t-s+1} frame "
                    "nhưng mouth không phải yawn"
                )

        # -------------------------------------------------
        # 2. So sánh số event với kịch bản
        # -------------------------------------------------

        scenario = clip_scenario.get(clip)

        if scenario not in L["kich_ban"]:
            continue

        expected_text = (
            L["kich_ban"][scenario]
            .get("su_kien_ky_vong", "")
            .strip()
        )

        expected = Counter()

        # Ví dụ: eyes_closed=1;yawn=1
        for event, count in re.findall(
            r"(\w+)\s*=\s*(\d+)", expected_text
        ):
            expected[event] = int(count)

        actual = Counter(
            e["event"]
            for e in L["events"].get(clip, [])
            if int(e["end"]) >= int(e["start"])
        )

        different = []

        for event in sorted(set(expected) | set(actual)):
            if expected[event] != actual[event]:
                different.append(
                    f"{event}: ky_vong={expected[event]}, "
                    f"thuc_te={actual[event]}"
                )

        if different:
            flag(
                "dms", clip, "",
                "lech_kich_ban",
                "tb", "DMS",
                f"{scenario}: " + "; ".join(different)
            )


def tuychon_oms_nang_cao(L):
    """Kiểm tra seat theo hông, dây an toàn và ghế trẻ em."""

    ten = L["ten_lop"]

    def visible(p):
        return (
            p is not None
            and p.get("outside") == "0"
            and p.get("occluded") == "0"
            and p.get("x") not in ("", None)
            and p.get("y") not in ("", None)
        )

    def point_in_bbox(x, y, bbox):
        bx, by, bw, bh = bbox
        return (
            bx <= x <= bx + bw
            and by <= y <= by + bh
        )

    def bbox_center(bbox):
        x, y, w, h = bbox
        return x + w / 2, y + h / 2

    for img, anns in L["anh"].items():

        persons = [
            a for a in anns
            if ten[a["category_id"]] == "person"
        ]

        child_seats = [
            a for a in anns
            if ten[a["category_id"]] == "child_seat"
        ]

        diagonal_masks = [
            a for a in anns
            if ten[a["category_id"]] == "seatbelt"
            and a.get("attributes", {}).get("part")
            == "diagonal"
            and a.get("segmentation")
        ]

        for person in persons:

            pid = person["id"]
            at = person.get("attributes", {})
            seat = at.get("seat")
            pose = L["pose"].get(pid, {})

            # ---------------------------------------------
            # 1. Kiểm tra ghế dựa trên trung điểm hai hông
            # ---------------------------------------------

            p12 = pose.get(12)
            p13 = pose.get(13)

            if visible(p12) and visible(p13):

                x = (
                    float(p12["x"]) + float(p13["x"])
                ) / 2

                y = (
                    float(p12["y"]) + float(p13["y"])
                ) / 2

                possible_seats = []

                for s, region in L["vung_ghe"].items():

                    x1, y1, x2, y2 = region

                    if x1 <= x <= x2 and y1 <= y <= y2:
                        possible_seats.append(s)

                # Chỉ báo khi xác định được duy nhất một ghế
                if (
                    seat
                    and len(possible_seats) == 1
                    and seat != possible_seats[0]
                ):
                    flag(
                        "oms", img, f"ann={pid}",
                        "seat_theo_hong",
                        "tb", "Bài 4",
                        f"Nhan seat={seat}, "
                        f"hong nam tai {possible_seats[0]}"
                    )

            # ---------------------------------------------
            # 2. Belt fastened nhưng thiếu căn cứ quan sát
            # ---------------------------------------------

            if at.get("belt") == "fastened" and pose:

                shoulder6 = visible(pose.get(6))
                shoulder7 = visible(pose.get(7))

                # Kiểm tra căn cứ bổ sung từ mask dây chéo
                has_diagonal = any(
                    a.get("attributes", {}).get("seat")
                    == seat
                    for a in diagonal_masks
                )

                if (
                    not shoulder6
                    and not shoulder7
                    and not has_diagonal
                ):
                    flag(
                        "oms", img, f"ann={pid}",
                        "belt_khong_can_cu",
                        "tb", "Bài 2",
                        "Belt=fastened nhưng cả hai vai "
                        "không Visible và thiếu mask dây chéo"
                    )

        # ---------------------------------------------
        # 3. Kiểm tra person bên trong child_seat
        # ---------------------------------------------

        for cs in child_seats:

            csid = cs["id"]
            cs_seat = cs.get("attributes", {}).get("seat")
            cs_bbox = cs["bbox"]

            children_inside = []

            for person in persons:

                pid = person["id"]
                at = person.get("attributes", {})

                px, py = bbox_center(person["bbox"])

                if not point_in_bbox(px, py, cs_bbox):
                    continue

                # Có người nằm trong ghế trẻ em
                # nhưng seat không trùng nhau
                if (
                    cs_seat
                    and at.get("seat")
                    and at.get("seat") != cs_seat
                ):
                    flag(
                        "oms", img,
                        f"ann={csid};{pid}",
                        "ghe_tre_lech",
                        "tb", "Bài 1",
                        f"Child seat={cs_seat}, "
                        f"person seat={at.get('seat')}"
                    )

                if at.get("age") == "child":
                    children_inside.append(pid)

            # -----------------------------------------
            # 4. Ghế trẻ em không có trẻ
            # -----------------------------------------

            if not children_inside:
                flag(
                    "oms", img, f"ann={csid}",
                    "ghe_tre_khong_tre",
                    "thap", "Bài 1",
                    "Ghế trẻ em không có trẻ được gán nhãn. "
                    "Cần kiểm tra ghế trống hay thiếu person."
                )


def tuychon_bai3_vi_tri(L):
    """Kiểm tra hình học và tính ổn định Facial Landmark 50."""

    JUMP_THRESHOLD = 0.10

    for clip, frames in L["frames"].items():

        errors = defaultdict(list)

        previous_points = {}
        previous_frame = None

        for r in frames:

            frame = int(r["frame"])

            x1 = float(r["face_x1"])
            y1 = float(r["face_y1"])
            x2 = float(r["face_x2"])
            y2 = float(r["face_y2"])

            face_width = x2 - x1

            # Lấy các điểm không Outside
            points = diem_dung_duoc(L, clip, frame)

            # ---------------------------------------------
            # 1. Landmark nằm ngoài bounding box khuôn mặt
            # ---------------------------------------------

            outside_points = []

            for pid, (x, y) in points.items():

                if not (x1 <= x <= x2 and y1 <= y <= y2):
                    outside_points.append(pid)

            if outside_points:
                errors["diem_ngoai_hop"].append(frame)

            # ---------------------------------------------
            # 2. Skeleton nhảy giữa hai frame liên tiếp
            # ---------------------------------------------

            if (
                previous_frame is not None
                and frame == previous_frame + 1
                and face_width > 0
            ):

                for skeleton, ids in SKELETON.items():

                    common = [
                        p for p in ids
                        if p in points and p in previous_points
                    ]

                    if len(common) < 2:
                        continue

                    # Trung vị khoảng dịch chuyển các điểm
                    distances = [
                        math.hypot(
                            points[p][0] - previous_points[p][0],
                            points[p][1] - previous_points[p][1]
                        )
                        for p in common
                    ]

                    displacement = statistics.median(distances)

                    if displacement > JUMP_THRESHOLD * face_width:
                        errors["nhay_diem"].append(frame)
                        break

            # ---------------------------------------------
            # 3. Thứ tự dọc: mắt < mũi < miệng
            # ---------------------------------------------

            def mean_y(ids):

                ys = [
                    points[p][1]
                    for p in ids
                    if p in points
                ]

                return statistics.mean(ys) if ys else None

            eye_y = mean_y(
                SKELETON["mattrai"]
                + SKELETON["matphai"]
            )

            nose_y = mean_y(SKELETON["songmui"])
            mouth_y = mean_y(SKELETON["moingoai"])

            if None not in (eye_y, nose_y, mouth_y):

                if not (eye_y < nose_y < mouth_y):
                    errors["thu_tu_doc"].append(frame)

            previous_points = points
            previous_frame = frame

        # ---------------------------------------------
        # 4. Gộp các frame lỗi liên tiếp
        # ---------------------------------------------

        descriptions = {
            "diem_ngoai_hop": (
                "tb",
                "Landmark nằm ngoài bounding box khuôn mặt"
            ),

            "nhay_diem": (
                "tb",
                "Skeleton dịch chuyển trên 10% chiều rộng mặt "
                "giữa hai frame liên tiếp"
            ),

            "thu_tu_doc": (
                "thap",
                "Thứ tự dọc mắt-mũi-miệng bất thường. "
                "Có thể hợp lệ khi tài xế ngẩng đầu."
            )
        }

        for rule, bad_frames in errors.items():

            muc, detail = descriptions[rule]

            for s, t in gop_frame(bad_frames):

                flag(
                    "dms", clip, f"{s}-{t}",
                    rule, muc, "Bài 3", detail
                )


# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    FLAGS.clear()
    for fn in (dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
