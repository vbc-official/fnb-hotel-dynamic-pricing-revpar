#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="313"
SKILL_SLUG="fnb-hotel-dynamic-pricing-revpar"
REPO_URL="https://github.com/vbc-official/fnb-hotel-dynamic-pricing-revpar.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Quỹ phòng & chi phí biến đổi" "Tổng số phòng khả dụng mỗi ngày (Available Rooms) và chi phí biến đổi cho 1 phòng có khách (giặt là, amenities, điện nước, dọn phòng)."
  printf '  - %s: %s\n' "Dữ liệu lịch sử 12 tháng" "Công suất phòng (Occ%), Giá bình quân (ADR) theo từng tháng, từng thứ trong tuần và các dịp lễ hội địa phương."
  printf '  - %s: %s\n' "Bảng giá đối thủ (CompSet)" "Giá phòng tham chiếu của 3-5 đối thủ cạnh tranh trực tiếp cùng phân khúc trong khu vực."
  printf '  - %s: %s\n' "Cơ cấu phân khúc khách" "Tỷ lệ khách lẻ (Transient), khách đoàn/lữ hành (Group/TA) và khách công ty (Corporate)."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Bảng tính giá sàn CPOR và ma trận 5 bậc giá BAR theo mùa và theo mức công suất."
  printf '%s\n' "2. [ ] Lịch mùa vụ 365 ngày (Demand Calendar) đánh dấu các ngày lễ, sự kiện địa phương và quy tắc MinLOS."
  printf '%s\n' "3. [ ] Bảng theo dõi Booking Pace và so sánh giá đối thủ (CompSet Rate Shopper) hằng tuần."
  printf '%s\n' "4. [ ] Dashboard theo dõi 3 chỉ số cốt lõi hằng ngày: Occupancy %, ADR và RevPAR."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
