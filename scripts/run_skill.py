#!/usr/bin/env python3
"""Python runner and input validator for fnb-hotel-dynamic-pricing-revpar."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "313",
  "slug": "fnb-hotel-dynamic-pricing-revpar",
  "title": "Thiết lập chiến lược giá phòng linh hoạt (Dynamic Pricing) tối ưu RevPAR",
  "description": "Xây dựng hệ thống định giá phòng linh hoạt theo mùa, ngày trong tuần, công suất phòng (Occupancy) và thời gian đặt trước (Lead Time) nhằm tối đa hóa chỉ số RevPAR (Doanh thu trên mỗi phòng khả dụng) thay vì chỉ chạy theo tỷ lệ lấp đầy hoặc giá phòng cao.",
  "category": "F&B, Nhà hàng, Khách sạn & Du lịch",
  "language": "vi",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Quỹ phòng & chi phí biến đổi",
      "detail": "Tổng số phòng khả dụng mỗi ngày (Available Rooms) và chi phí biến đổi cho 1 phòng có khách (giặt là, amenities, điện nước, dọn phòng)."
    },
    {
      "field": "Dữ liệu lịch sử 12 tháng",
      "detail": "Công suất phòng (Occ%), Giá bình quân (ADR) theo từng tháng, từng thứ trong tuần và các dịp lễ hội địa phương."
    },
    {
      "field": "Bảng giá đối thủ (CompSet)",
      "detail": "Giá phòng tham chiếu của 3-5 đối thủ cạnh tranh trực tiếp cùng phân khúc trong khu vực."
    },
    {
      "field": "Cơ cấu phân khúc khách",
      "detail": "Tỷ lệ khách lẻ (Transient), khách đoàn/lữ hành (Group/TA) và khách công ty (Corporate)."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Tính toán giá sàn (Floor Price) và thiết lập ma trận mùa vụ (Seasonality)",
      "actions": [
        "Xác định chi phí biến đổi trên 1 đêm phòng có khách (CPOR - Cost Per Occupied Room) để làm giá sàn tuyệt đối, không bao giờ bán dưới mức này.",
        "Phân chia 365 ngày trong năm thành 4 cấp mùa: Thấp điểm (Low), Trung bình (Shoulder), Cao điểm (High) và Đỉnh điểm Lễ/Tết (Peak)."
      ]
    },
    {
      "stepTitle": "Xây dựng bậc thang giá BAR (Best Available Rate Tiers) theo công suất",
      "actions": [
        "Thiết lập 4-5 bậc giá (Tier 1 đến Tier 5) cho mỗi hạng phòng; khi công suất đặt trước đạt các mốc 30%, 50%, 70%, 85% thì tự động nhảy lên bậc giá cao hơn.",
        "Tạo khoảng cách giá hợp lý giữa các hạng phòng (ví dụ: Deluxe cao hơn Standard 20-25%, Suite cao hơn Deluxe 40-50%) để kích thích khách tự nâng hạng."
      ]
    },
    {
      "stepTitle": "Áp dụng các quy tắc hạn chế lưu trú (Length of Stay Controls) vào ngày Peak",
      "actions": [
        "Áp dụng quy định Số đêm tối thiểu (MinLOS - ví dụ tối thiểu 2-3 đêm) vào các dịp lễ dài ngày để tránh tình trạng khách chỉ đặt 1 đêm thứ 7 làm gãy đêm thứ 6 và Chủ nhật.",
        "Áp dụng quy tắc Đóng nhận khách đến (CTA - Closed to Arrival) nếu cần giữ quỹ phòng cho đoàn đặt dài ngày có giá trị cao hơn."
      ]
    },
    {
      "stepTitle": "Theo dõi tốc độ lấp đầy (Booking Pace) và điều chỉnh giá hằng tuần",
      "actions": [
        "So sánh lượng phòng đã đặt trước cho 7 ngày, 30 ngày và 60 ngày tới so với cùng kỳ hoặc mục tiêu; nếu tốc độ đặt chậm hơn dự kiến thì mở khuyến mãi đặt sớm (Early Bird) hoặc Last-Minute.",
        "Theo dõi giá bán của nhóm đối thủ (CompSet) hằng tuần để điều chỉnh vị thế giá kịp thời."
      ]
    },
    {
      "stepTitle": "Đánh giá hiệu quả qua RevPAR và GOPPAR thay vì chỉ nhìn Occupancy",
      "actions": [
        "So sánh 2 kịch bản: Bán 90% phòng với giá 800k (RevPAR = 720k) vs Bán 75% phòng với giá 1.050k (RevPAR = 787.5k, lại tiết kiệm chi phí dọn phòng và khấu hao).",
        "Đánh giá chỉ số GOPPAR (Lợi nhuận gộp vận hành trên mỗi phòng khả dụng) để tối ưu lợi nhuận thực tế."
      ]
    }
  ],
  "rules": [
    "Tỷ lệ lấp đầy (Occupancy %) = (Số phòng đã bán / Tổng số phòng khả dụng) x 100%.",
    "Giá phòng bình quân (ADR) = Tổng doanh thu phòng / Số phòng đã bán.",
    "Doanh thu trên mỗi phòng khả dụng (RevPAR) = Tổng doanh thu phòng / Tổng số phòng khả dụng = ADR x Occupancy %.",
    "Giá sàn (Floor Price) >= Chi phí biến đổi 1 phòng có khách (CPOR - giặt ủi, đồ dùng 1 lần, điện nước, hoa hồng)."
  ],
  "pitfalls": [
    "Chạy theo công suất 100% bằng cách hạ giá quá sâu, dẫn đến đông khách nhưng mệt nhân viên, nhanh xuống cấp nội thất và lợi nhuận ròng lại thấp hơn bán 75% giá cao.",
    "Bán hết phòng giá rẻ cho các đoàn khách hoặc khách đặt trước 6 tháng vào đúng dịp lễ Tết mà không khóa quỹ phòng hoặc nâng giá Peak.",
    "Để khách chỉ đặt 1 đêm duy nhất vào đêm Thứ 7 trong kỳ nghỉ lễ 4 ngày, làm trống toàn bộ các đêm còn lại."
  ],
  "checklist": [
    "Bảng tính giá sàn CPOR và ma trận 5 bậc giá BAR theo mùa và theo mức công suất.",
    "Lịch mùa vụ 365 ngày (Demand Calendar) đánh dấu các ngày lễ, sự kiện địa phương và quy tắc MinLOS.",
    "Bảng theo dõi Booking Pace và so sánh giá đối thủ (CompSet Rate Shopper) hằng tuần.",
    "Dashboard theo dõi 3 chỉ số cốt lõi hằng ngày: Occupancy %, ADR và RevPAR."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
