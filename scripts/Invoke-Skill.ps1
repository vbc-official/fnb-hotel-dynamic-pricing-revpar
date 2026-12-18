<#
.SYNOPSIS
PowerShell runner for standalone skill repository fnb-hotel-dynamic-pricing-revpar.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/fnb-hotel-dynamic-pricing-revpar'
)

$ErrorActionPreference = 'Stop'
$SkillId = '313'
$SkillSlug = 'fnb-hotel-dynamic-pricing-revpar'
$RepoUrl = 'https://github.com/vbc-official/fnb-hotel-dynamic-pricing-revpar.git'

$RequiredInputs = @(
    @{ Field = 'Quỹ phòng & chi phí biến đổi'; Detail = 'Tổng số phòng khả dụng mỗi ngày (Available Rooms) và chi phí biến đổi cho 1 phòng có khách (giặt là, amenities, điện nước, dọn phòng).' },
    @{ Field = 'Dữ liệu lịch sử 12 tháng'; Detail = 'Công suất phòng (Occ%), Giá bình quân (ADR) theo từng tháng, từng thứ trong tuần và các dịp lễ hội địa phương.' },
    @{ Field = 'Bảng giá đối thủ (CompSet)'; Detail = 'Giá phòng tham chiếu của 3-5 đối thủ cạnh tranh trực tiếp cùng phân khúc trong khu vực.' },
    @{ Field = 'Cơ cấu phân khúc khách'; Detail = 'Tỷ lệ khách lẻ (Transient), khách đoàn/lữ hành (Group/TA) và khách công ty (Corporate).' }
)
$Checklist = @(
    'Bảng tính giá sàn CPOR và ma trận 5 bậc giá BAR theo mùa và theo mức công suất.',
    'Lịch mùa vụ 365 ngày (Demand Calendar) đánh dấu các ngày lễ, sự kiện địa phương và quy tắc MinLOS.',
    'Bảng theo dõi Booking Pace và so sánh giá đối thủ (CompSet Rate Shopper) hằng tuần.',
    'Dashboard theo dõi 3 chỉ số cốt lõi hằng ngày: Occupancy %, ADR và RevPAR.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Thiết lập chiến lược giá phòng linh hoạt (Dynamic Pricing) tối ưu RevPAR'
            Category = 'F&B, Nhà hàng, Khách sạn & Du lịch'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
